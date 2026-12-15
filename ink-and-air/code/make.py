"""Render the requested pieces as stereo floating point. Each performance also has an editable JSON file."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import json,subprocess as sp,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import signal
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
R=44100
def one(task):
    ed,p,stored=task
    out=ROOT/ed; out.mkdir(exist_ok=True)
    score=out/(p+'.json')
    if stored:s=json.loads(score.read_text())
    else:
        if p=='31f':
            import windows
            s=windows.performance(windows.score())
        else:
            from performance import compile_score
            s=compile_score(p,ed)
        score.write_text(json.dumps(s,ensure_ascii=False,separators=(',',':')))
    first=' '.join(map(str,[s['seconds'],*s['room']]))
    rows=[first]+[' '.join(map(str,e[:10])) for e in s['notes']]
    raw=out/(p+'.raw')
    with raw.open('wb') as z:sp.run([str(HERE/'engine')],input=('\n'.join(rows)+'\n').encode(),stdout=z,check=True)
    a=np.memmap(raw,'<f4','r').reshape(-1,2)
    assert len(a)==math.ceil(s['seconds']*R) and np.isfinite(a).all()
    # Gated stereo level with a low-cut for comparison between instruments.
    B=R//5; K=len(a)//B
    b=signal.sosfilt(signal.butter(2,85,fs=R,btype='highpass',output='sos').astype('f4'),a[:B*K],axis=0)
    rms=np.mean((b.reshape(K,-1))**2,axis=1)
    level=float(np.sqrt(np.mean(rms[rms>np.mean(rms)*.092])))
    assert level>1e-6
    peak=float(np.abs(a).max())
    metrics=dict(peak=peak,level=level,duration=len(a)/R,voiceCount=len(s['voices']),events=len(s['notes']))
    (out/(p+'.level')).write_text(json.dumps(metrics))
    print(ed,p,round(len(a)/R,2),len(s['notes']),round(20*math.log10(peak/level),1),flush=True)
if __name__=='__main__':
    ed=sys.argv[1];ids=[p for p in sys.argv[2:] if p!='--stored'] or [f'{i:02}{j}' for i in range(1,29) for j in ('pf' if i<=24 else 'f')]
    with ProcessPoolExecutor(int(os.getenv('JOBS',4))) as pool:list(pool.map(one,[(ed,p,'--stored' in sys.argv) for p in ids]))
