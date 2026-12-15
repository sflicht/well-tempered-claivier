"""Stereo masters for Cantabile. One gain per work, no phrase compressor."""
import json,sys,subprocess as sp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import signal
from scipy.io import wavfile
from grand import Grand, R
cycle=[f'{n:02}{k}' for n in range(1,25) for k in 'pf']+[f'{n}f'for n in range(25,30)]
order=['stay','eight']+cycle+['stay-viols','eight-viols']
romans='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split()
titles=dict(zip(order[:2],['Five Windows','Fugue VIII']))
titles.update(zip(cycle[:48],[t+' '+n for n in romans for t in ['Prelude','Fugue']]))
titles.update(zip(cycle[48:],['Table canon','Four clocks, one hour','Permutations','Möbius','La porta stretta']))

def finish(y,code,folder,lossless=False):
    assert y.ndim==2 and y.shape[1]==2 and np.isfinite(y).all()
    filt=signal.butter(2,65,btype='highpass',fs=R,output='sos')
    state=np.zeros((len(filt),2,2))
    means=[]
    for i in range(0,len(y),2*R):
        block,z=signal.sosfilt(filt,y[i:i+2*R],axis=0,zi=state)
        state=z
        n=len(block)//8820
        if n:means.extend((block[:n*8820].reshape(n,-1)**2).mean(axis=1))
    means=np.array(means)
    rms=np.sqrt(np.mean(means[means>np.mean(means)*.08]))
    peak=np.max(np.abs(y))
    gain=min(.078/rms,1.17/peak)
    y*=gain
    y[-R:]*=np.linspace(1,0,R,dtype='f')[:,None]
    for k in (-1,1):
        sel=k*y>.70
        y[sel]=k*(.70+.225*np.tanh((k*y[sel]-.70)/.225))
    viols=code.endswith('-viols')
    title=titles[code.split('-')[0]]+(' · Viols' if viols else ' · Grand' if code in ('stay','eight')else '')
    comment='Bowed-string model' if viols else 'Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0'
    tags=['-metadata','title='+title,'-metadata','artist=The Well-Tempered clAIvier','-metadata','album=Cantabile','-metadata','comment='+comment,'-metadata',f'track={order.index(code)+1}/{len(order)}','-metadata','genre=Classical']
    ff=['ffmpeg','-v','error','-nostdin','-y','-f','f32le','-ac','2','-ar',str(R),'-i','-']
    ff+=tags+['-b:a','224k',folder/'audio'/(code+'.mp3')]
    if lossless:
        (folder/'lossless').mkdir(exist_ok=True)
        ff+=tags+['-c:a','flac','-sample_fmt','s32',folder/'lossless'/(code+'.flac')]
    sp.run(ff,input=y.astype('<f4',copy=False).tobytes(),check=True)
    print(code,'%.2f sec, active RMS %.1f dB, peak %.1f dB'%(len(y)/R,20*np.log10(gain*rms),20*np.log10(np.max(np.abs(y)))),flush=True)

def one(args):
    name,bank,folder=args
    s=json.loads((folder/'performances'/(name+'.json')).read_text())
    finish(Grand(bank).render(s),name,folder,name in ['stay','eight'])

def piano(names,bank,folder,jobs=3):
    (folder/'audio').mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as pool:
        list(pool.map(one,[(name,bank,folder) for name in names]))

def bowed(source,name,folder):
    rate,y=wavfile.read(source)
    assert rate==R
    if y.dtype.kind=='i':y=y.astype('f')/float(2**(y.itemsize*8-1))
    finish(y,name+'-viols',folder)
if __name__=='__main__':
    piano(sys.argv[3:] or cycle,Path(sys.argv[1]),Path(sys.argv[2]))
