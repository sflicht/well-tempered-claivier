"""Make study mixes on the same clock as the full performance.

The selected line comes out of the instrument a little more directly.
The rest of the piece is left just behind it so suspensions have a context.
"""
import json, sys, subprocess as sp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from grand import Grand,R
def mix(args):
    name,part,bank,dest=args
    s=json.loads((dest/'performances'/(name+'.json')).read_text())
    for row in s['notes']:
        row[6]=1 if row[9]==part else .215
    y=Grand(bank).render(s)
    peak=np.max(np.abs(y))
    y*=min(.855/peak,.059/np.sqrt((y*y).mean()))
    y[-R:]*=np.linspace(1,0,R,dtype='f')[:,None]
    path=dest/'focus'/f'{name}-{part}.mp3'
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','f32le','-ac','2','-ar',str(R),
            '-i','-','-metadata','title='+s['title']+' · '+s['voices'][part],
            '-metadata','album=Cantabile · Study recordings',
            '-metadata','comment=Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0',
            '-b:a','160k',path],input=y.tobytes(),check=True)
    print(path,flush=True)
def build(bank,dest,jobs=3):
    (dest/'focus').mkdir(exist_ok=True)
    args=[]
    for name in ['stay','eight']:
        s=json.loads((dest/'performances'/(name+'.json')).read_text())
        args.extend((name,i,bank,dest)for i in range(len(s['voices'])))
    with ProcessPoolExecutor(jobs) as pool:list(pool.map(mix,args))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
