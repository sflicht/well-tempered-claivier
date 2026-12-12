"""Check all four playbacks of each blind comparison, without writing any files.

Run after blind.py cut with the same HOURS and HALL environment variables.
Requires FFmpeg, NumPy and the libebur128 shared library (independent meter).
Use --site DIR and/or --offline FILE to also verify the packaged recordings.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes as c
from ctypes.util import find_library
import json
import math
import os
from pathlib import Path
import subprocess as sp

import numpy as np
from blind import CODES, CUTS, R, WEB, scores


def check(ok,*where):
    if not ok:
        raise ValueError(' '.join(map(str,where)))


# Standalone libebur128 measures the stereo samples after playback gain and
# envelopes. It has its own K weighting, gating and true-peak interpolation.
def meter():
    path=find_library('ebur128')
    check(path,'libebur128 is required for the independent audio check')
    lib=c.CDLL(path)
    ptr=c.c_void_p
    lib.ebur128_init.argtypes=[c.c_uint,c.c_ulong,c.c_int]
    lib.ebur128_init.restype=ptr
    lib.ebur128_add_frames_float.argtypes=[ptr,ptr,c.c_size_t]
    lib.ebur128_loudness_global.argtypes=[ptr,c.POINTER(c.c_double)]
    lib.ebur128_true_peak.argtypes=[ptr,c.c_uint,c.POINTER(c.c_double)]
    lib.ebur128_destroy.argtypes=[c.POINTER(ptr)]
    lib.ebur128_destroy.restype=None
    return lib


def measure(lib,a):
    # M | I | SAMPLE_PEAK | TRUE_PEAK
    state=c.c_void_p(lib.ebur128_init(2,R,1|4|16|32))
    check(state,'Cannot initialize meter')
    try:
        reading=c.c_double()
        check(lib.ebur128_add_frames_float(state,a.ctypes.data,len(a))==0,'Meter input')
        check(lib.ebur128_loudness_global(state,c.byref(reading))==0,'Loudness')
        loud=reading.value
        peak=0
        for channel in range(2):
            check(lib.ebur128_true_peak(state,channel,c.byref(reading))==0,'Peak')
            peak=max(peak,reading.value)
        return loud,20*math.log10(peak)
    finally:
        lib.ebur128_destroy(c.byref(state))


def decode(path,take,whole=False):
    n=round(take['duration']*R)
    start=round(take['offset']*R)
    trim=['-af',f'atrim=start_sample={start}:end_sample={start+n}'] if whole else []
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',path,
                         *trim,'-f','f32le','-'])
    a=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
    # At a frame boundary LAME can leave up to 47 samples of tail padding.
    check(len(a)==n if whole else 0<=len(a)-n<48,path,'frames',len(a),'expected',n)
    check(np.isfinite(a).all(),path,'non-finite audio')
    return a[:n]


def playback(samples,take):
    # Mirror blind-audio.js, including the additional ramp for a playback start.
    a=samples.copy()
    for view,seconds in ((a,take['fi']),(a[::-1],take['fo']),(a,.022)):
        ramp=np.arange(seconds*R)/(seconds*R)
        view[:len(ramp)]*=ramp[:,None]
    a*=take['gain']
    check(not a[[0,-1]].any(),'Unfaded edge')
    return a


def audit(lib,source,host,site):
    code=source['code']
    check(host['code']==code and source['bars']==host['bars'],code,'identity')
    loud=[]
    peak=-math.inf
    similarity=1
    duration=0
    for i,(p,h) in enumerate(zip(source['takes'],host['takes'],strict=True)):
        check(all(p[key]==h[key] for key in ('duration','clock','fi','fo')),code,'timing')
        check(p['offset']==0 and (i or h['offset']==0),code,'cut offset')
        cut=CUTS/f'{code}-{i}.mp3'
        original=WEB/h['src'] if i else cut
        if site:
            check((site/h['src']).read_bytes()==original.read_bytes(),code,'site audio',i)
        clip=decode(cut,p)
        a=playback(clip,p)
        b=playback(decode(original,h,True) if i else clip,h)
        corr=float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b)))
        check(corr>.998,code,'offline vs hosted waveform',corr)
        similarity=min(similarity,corr)
        duration+=p['duration']
        pair=[measure(lib,x) for x in (a,b)]
        peak=max(peak,*(tp for _,tp in pair))
        loud.append([level for level,_ in pair])
    levels=np.array(loud)
    balance=np.abs(levels[0]-levels[1])
    delivery=max(abs(levels[:,0]-levels[:,1]))
    check(peak<=-1.5 and levels.max()<-18.9,code,'headroom',peak,levels)
    check(max(balance)<.1 and delivery<.1,code,'level matching',levels)
    return duration,peak,*balance,delivery,similarity


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',type=Path)
    parser.add_argument('--offline',type=Path)
    args=parser.parse_args()
    lib=meter()
    portable,hosted=scores(True),scores(False)
    if args.offline:
        check(portable in args.offline.read_text(),args.offline,'embedded recordings')
    if args.site:
        check(hosted in (args.site/'trials.js').read_text(),args.site,'playlist')
    offline,web=[json.loads(js.removeprefix('window.Trials=').removesuffix(';'))
                 for js in (portable,hosted)]
    check([t['code'] for t in offline]==CODES,'incomplete selection')
    with ThreadPoolExecutor(int(os.environ.get('JOBS','4'))) as pool:
        rows=list(pool.map(lambda pair:audit(lib,*pair,args.site),zip(offline,web,strict=True)))
    duration,peak,clip,live,delivery,similarity=zip(*rows)
    print(f'{len(rows)} pairs, {sum(duration):.3f} seconds for all {2*len(rows)} excerpts.')
    print(f'Highest true peak {max(peak):.3f} dBTP. Largest loudness gaps in LU')
    print(f'Offline pair {max(clip):.4f}, hosted pair {max(live):.4f}, between versions {max(delivery):.4f}.')
    print(f'Minimum correlation across versions {min(similarity):.6f}.')


if __name__=='__main__':
    main()
