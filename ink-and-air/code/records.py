"""Master complete pairs, with score-timed joins that preserve overlapping decays."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,json,subprocess as sp,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;R=44100
roman='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split()+['A','B','C','∞','Ω']
keys='C C C♯ C♯ D D E♭ E♭ E E F F F♯ F♯ G G A♭ G♯ A A B♭ B♭ B B'.split()
names=[k+(' major' if i%2==0 else ' minor') for i,k in enumerate(keys)]+['Table canon','Four clocks','Permutations','Möbius','La porta stretta']
# Gap measured from the end of the last scored note, not the audio file.
gaps=[.08,.81,.67,.44,.14,0,.57,0,1,.52,.34,.69,.94,.24,.59,.36,.13,.84,.31,0,.42,1.38,.24,.4]
gainsP=[-1.65,.29,-2.12,.6,.18,.1,-1.14,-1.96,-1.83,-.52,-.32,-2.22,-2.35,-1.52,-1.59,.05,-2.5,-2.74,-.74,-.18,-2.1,-2.4,-1,-.45]
gainsF=[.15,.2,.36,-.8,.1,-.92,.25,-.27,-1.26,-.31,.34,-.26,-.42,-.84,-.28,.45,-.62,-.52,.4,.24,-.51,-1.2,.18,.55,-1.3,-.9,-.48,-.77,-1.25]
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
 if len(sys.argv)>1:args=[(ed,i)for ed,i in args if ed+'%02d'%i in sys.argv[1:]]
 with ProcessPoolExecutor(4) as pool:list(pool.map(track,args))
