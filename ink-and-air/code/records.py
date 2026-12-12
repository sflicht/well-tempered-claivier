"""Master complete pairs, with score-timed joins that preserve overlapping decays."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,json,subprocess as sp,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;R=44100
from catalogue import roman,names,gaps,gainsP,gainsF
def track(task):
 ed,num=task;i=num-1;d=ROOT/ed;base=f'{num:02d}';fn=d/(base+'.mp3')
 read=lambda x: json.loads((d/x).read_text())
 def piece(part,db):
    id=base+part;a=read(id+'.json');m=read(id+'.level')
    # Allow a crest factor up to 22 dB with a very soft peak ceiling above it.
    gain=min(.091*10**(db/20)/m['level'],1.22/m['peak'])
    return a,(np.memmap(d/(id+'.raw'),'<f4','r').reshape(-1,2)*gain)
 f,y=piece('f',gainsF[i]);offset=0
 if num<=24:
    p,x=piece('p',gainsP[i])
    offset=round((p['scoreTime']+gaps[i])*R)
    z=np.zeros((offset+len(y),2),'f4')
    z[:len(x)]+=x;z[offset:]+=y
 else:z=y
 lim=np.abs(z)>.68
 z[lim]=np.sign(z[lim])*(.68+.223*np.tanh((np.abs(z[lim])-.68)/.223))
 seconds=len(z)/R;peak=float(np.max(np.abs(z)))
 meta={'album':'Ink & Air — '+('I · Ink' if ed=='ink' else 'II · Air'),'track':str(num),'title':roman[i]+'  ·  '+names[i], 'artist':'The Well-Tempered clAIvier','composer':f['composer'],'genre':'Classical','comment':'Fugue at %.3f seconds'%(offset/R) if num<=24 else f['title']}
 cmd=['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','160k','-id3v2_version','3']
 for k,v in meta.items():cmd+=['-metadata',k+'='+v]
 sp.run(cmd+[str(fn)],input=z.tobytes(),check=True)
 info=dict(key=names[i],roman=roman[i],cut=round(offset/R,6),seconds=round(seconds,6),peak=peak,limited=round(float(lim.mean()),8))
 (d/(base+'.info')).write_text(json.dumps(info,ensure_ascii=False))
 print(ed,base,round(offset/R,3),round(seconds,1),round(peak,2),info['limited'],flush=True)
if __name__=='__main__':
 args=[(ed,i) for ed in ['ink','air'] for i in range(1,29+(ed=='air'))]
 args.append(('air',31))
 if len(sys.argv)>1:args=[(ed,i)for ed,i in args if ed+'%02d'%i in sys.argv[1:]]
 with ProcessPoolExecutor(4) as pool:list(pool.map(track,args))
