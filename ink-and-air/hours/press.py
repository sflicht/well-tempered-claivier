"""Produce the three recital masters and the portable two-registration edition."""
from house import *
import numpy as np
import subprocess as sp
import concurrent.futures as cf
import tempfile

R=44100
RECITAL='25f 26f 27f 28f mirror garden011 lantern hour 08f stay panes after 29f return'.split()
BROWSING=PAIRS+RECITAL
TITLES={'The-Book-of-Hours':PAIRS,'The-Cabinet':RECITAL,'At-the-Grand':PAIRS}
BREATH=[.08,.81,.67,.44,.14,0,.57,.08,0,.52,.34,.69,.94,.24,.59,.36,.13,.84,.31,0,.42,1.38,.24,.4]
def span(k,a):
    if k in PAIRS:
        i=PAIRS.index(k)
        if i%2==0:return a['scoreTime']+BREATH[i//2]
        return max(a['seconds'],a['scoreTime']+(5.2 if i%12==11 else 3.65))
    if k=='lantern':return a['seconds']
    return max(a['seconds'],a['scoreTime']+4)
def source(k,m):
    return OUT/'audio'/f'{k}-{m}.flac'
def portable(x):
    k,m=x
    f=source(k,m)
    path=OUT/'web'/'audio'/f'{k}-{m}.mp3'
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.stat().st_mtime>f.stat().st_mtime:return
    dest=path.with_suffix('.tmp.mp3')
    sp.run(['ffmpeg','-loglevel','error','-nostdin','-y','-i',f,'-c:a','libmp3lame','-b:a','112k','-joint_stereo','1',dest],check=True)
    dest.replace(path)
    print(k,m,flush=True)

def album(name):
    keys=TITLES[name]
    cols=[(k,'P' if name=='At-the-Grand' else takes(k)[0]) for k in keys]
    src=[source(*x) for x in cols]
    dest=OUT/(name+'.mp3')
    if dest.exists() and dest.stat().st_mtime>max(p.stat().st_mtime for p in src+[Path(__file__)]):return
    title=name.replace('-',' ')
    meta=[';FFMETADATA1','title='+title,'album=The Well-Tempered clAIvier','artist=OpenAI Codex for Sam',
        'comment=Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0, retuned and voiced.']
    pos=0;dur=[]
    for j,(k,m) in enumerate(cols):
        a=data('performances',k)
        n=round(R*(span(k,a) if j<len(cols)-1 else a['seconds']+.6))
        dur.append(n)
        meta+=['[CHAPTER]','TIMEBASE=1/44100','START='+str(pos),'END='+str(pos+n),'title='+a['title']+' · '+TYPES[m]]
        pos+=n
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'recital.txt'
        f.write_text('\n'.join(meta)+'\n')
        out=dest.with_suffix('.tmp.mp3')
        proc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-f','ffmetadata','-i',f,'-map_metadata','1','-map_chapters','1','-c:a','libmp3lame','-b:a','224k','-id3v2_version','3',out],stdin=sp.PIPE)
        tail=None
        for x,n in zip(src,dur):
            z=sp.check_output(['ffmpeg','-loglevel','error','-nostdin','-i',x,'-f','f32le','-ac','2','-ar',str(R),'-'])
            y=np.frombuffer(z,dtype='<f4').reshape(-1,2)
            if len(y)<n:y=np.pad(y,((0,n-len(y)),(0,0)))
            if tail is not None:
                y=y.copy()
                y[:len(tail)]+=tail
            tail=y[n:].copy()
            for h in range(0,n,R*5):
                part=y[h:min(h+R*5,n)]*.972
                if abs(part).max()>.95:
                    mask=np.abs(part)>.89
                    part[mask]=np.sign(part[mask])*(.89+.075*np.tanh((abs(part[mask])-.89)/.075))
                proc.stdin.write(part.tobytes())
            del y,z
        proc.stdin.close()
        assert proc.wait()==0
        out.replace(dest)
    print(name,round(pos/R,2),flush=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','4'))) as ex:
        tasks=[]
        if 'portable' not in sys.argv:
            tasks.extend(ex.submit(album,n) for n in TITLES)
        if 'albums' not in sys.argv:
            tasks.extend(ex.submit(portable,(k,m)) for k in ALL for m in takes(k))
        for f in cf.as_completed(tasks):f.result()
