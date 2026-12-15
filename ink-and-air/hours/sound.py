"""Two readings of every leaf. Register at phrase boundaries, never on held keys."""
from house import *
import ctypes as C, subprocess as sp, tempfile, functools, math, copy, time
import numpy as np
from scipy import signal
import organ, grand, consort, quill
R=44100
A=OUT/'audio'
G=(.82,.09,.0,.0,.0)
F=(.9,.02,.26,0,0)
P=(.26,.85,.06,0,0)
M=(.37,.88,0,.27,0)
T=(.35,.89,0,.42,.13)
L=(.73,.49,.04,0,0)
S=(.70,.24,.31,.09,0)
def stops(k,i,q,p):
    # 8-foot stopped and principal, 4-foot chimney and octave, 2-foot.
    if k=='03p':return S if i==0 and not 48<=q<96 else G
    if k=='04p':return P if i==1 and q>=48 else G
    if k=='04f':return (M if i>1 else P) if 108<=q<132 else (L if q<105 else F)
    if k=='06f':return P if i==3 or 120<=q<168 else G
    if k=='07p':return M if i==1 and q>=16 else F if i==0 else L
    if k=='07f':
        if 152<=q<197:return T if i==2 else M if q>=178 else P
        return G if 44<=q<76 else S if i<2 else P
    if k=='10p':return F if i==0 and q<68 else P if q>=68 else G
    if k=='10f':
        if 234<=q<252:return G
        if i==0:return (.76,.67,.16,0,0) if 42<=q<66 or 108<=q<132 or q>=252 else P
        return G if i==1 else L
    if k=='12p':return S if i==1 and q>=48 else L if i==2 else G
    if k=='12f':
        if q>=246:return G
        if i==4:return M
        return T if q>=225 and i<2 else L if q>=196 else P if 102<=q<164 else F
    if k=='14f':return M if 244<=q<300 else S if i==0 else L
    if k=='15p':return F if (i==0)==(q>=72) and i!=2 else G
    if k=='15f':return (S if q<192 else M) if q>=168 else G if i in (1,2) else P
    if k=='16p':return M if i==3 else S if q>=48 else P
    if k=='16f':
        if i>=3:return (L,M)[i-3] if q<224 else T
        return M if 224<=q<260 else F if q<116 else P
    if k=='18p':return P if i==1 else G
    if k=='18f':return S if i==4 else G if q<150 else P if q<228 else M if q<270 else F
    if k=='21f':
        # At the stack each pipe is itself a partial. Remove octave ranks.
        return (.59,.03,0,0,0) if q>=216 else S if i in (6,10,14,18,20) else L
    if k=='22p':return F if i==1 else G
    if k=='22f':return (.86,.53,.06,0,0) if i==5 else P if 128<=q<208 else G
    if k=='23f':return S if i==2 else G if 272<=q<296 else P
    if k=='24p':return L if i==2 else F
    if k=='24f':
        if q>=249:return F if i==7 else G
        if 240<=q<249:return M if i<15 else P
        return (P,F,L,S,G)[min(4,i//5)]
    if k=='26f':return (F,G,P,M)[i]
    if k=='panes':return (P,F,G,L,S)[i//5]
    return F if i==0 else G

@functools.lru_cache(None)
def engine():
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'wind.so'
        sp.run(['g++','-shared','-std=c++17','-O3','-fPIC',HERE/'wind.cpp','-o',lib],check=True)
        play=C.CDLL(str(lib)).play_ranks
    play.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p]
    play.restype=None
    return play

def pipes(k,a):
    n=min(5,len(a['voices']))
    frames=round(a['seconds']*R)
    rows=[];plan=[]
    for t,z,p,v,c,_,amp,_,_,i,q,subject,d in a['notes']:
        side=i//5 if k=='panes' else i%5
        r=stops(k,i,q,p)
        weight=1.0
        if k=='24f' and i==24:weight=1.26
        if k=='21f' and q>=216:weight=(2/(22-i))**.42
        if k=='panes' and i%5:weight=.74
        if k=='12f' and i==4:weight=1.31
        if k=='16f' and i==3:weight=1.08
        if k=='22f' and i==5:weight=1.17
        weight*=max(.66,min(1.28,(v/60)**.52))
        rows.append([i,t,z,p,c,v,1+q/a['meter']])
        plan.append([side,*(weight*coef for coef in r)])
    rows=np.asarray(rows,'d');plan=np.asarray(plan,'d')
    beds=np.zeros((n,frames),'f')
    pointers=np.array([b.ctypes.data for b in beds],np.uintp)
    engine()(rows.ctypes.data,plan.ctypes.data,len(rows),frames,pointers.ctypes.data)
    y=np.zeros((frames,2),'f')
    for j,bed in enumerate(beds):
        pan=[-.64,.49,-.27,.77,.03][j]
        if k in ('07f','10f'):pan=([-.69,-.38,.64,.36] if k=='07f' else [0,-.74,.74])[j]
        y+=organ._room(bed,pan,j if j!=4 else 5)
    return y

@functools.lru_cache(None)
def piano():
    return grand.Grand(BANK)

def grand_take(k,a):
    p=piano()
    if k in ['09p','21f','23f','24f']:
        for n in a['notes']:
            root=max(21,min(105,3*round(n[2]/3)))
            cent=np.median([p.meta[str(root)+'v'+str(i)]['cents'] for i in [2,5,8,11,14]])
            n[4]-=float(cent if k!='09p' or n[2]!=40 else -6.32)
    if k=='09p':
        for n in a['notes']:
            if n[9]==4:n[6]=1.30
        return p.render(dict(a,notes=[e for e in a['notes'] if e[9]!=4]))+p.render(dict(a,notes=[e for e in a['notes'] if e[9]==4],pedal=[]))
    if k=='21f':
        # A retuned partial and its diatonic neighbour can be written
        # on the same key. Give each independently tuned key a string.
        bykey={}
        for row in a['notes']:
            spots=bykey.setdefault(row[2],{})
            spots.setdefault(round(row[4],2),len(spots))
        layers={}
        for n in a['notes']:
            layers.setdefault(bykey[n[2]][round(n[4],2)],[]).append(n)
        return sum(p.render(dict(a,notes=notes,pedal=[])) for notes in layers.values())
    return p.render(a)

def pluck(a):
    merged={}
    for n in a['notes']:
        n[2]+=n[4]*.01
        key=n[10],n[2]
        if key in merged:
            old=merged[key];old[1]=max(old[1],n[1]);old[3]=max(old[3],n[3])
        else:merged[key]=n
    y=quill.render(list(merged.values()),a['seconds'])
    grand.engine().space(y.ctypes.data,len(y),2.11,.177)
    return y

def strings(k,a):
    if k=='20f':
        for e in a['notes']:
            i=e[9];e[7]=-.13 if i==0 else -.73+1.46*((i*7)%20)/20
            e[6]*=.86 if i>0 else 1.15
    if k=='20p':
        for e in a['notes']:e[7]=-.13
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'bow'
        sp.run(['g++','-std=c++17','-O3','-ffast-math',AIR/'cantabile/code/bow.cpp','-o',path],check=True)
        return consort.render(a,path,wet=.31 if k!='hour' else .39,rt=2.55 if k!='hour' else 2.96,veil=.80 if k!='hour' else .94)

def sound(k,a,m):
    if m=='P':return grand_take(k,a)
    if m=='V':return strings(k,a)
    if m=='Q':return pluck(a)
    if m=='L':
        import record as lantern
        moth=piano().render(lantern.prepare_moth(a))
        key=pluck(lantern.extract(a,[2,3]))
        # A sharply audible ticking through the four-bar solo, then retreat.
        x=[0,12,15,63,72,78,94,97,109,131,144,188,213,219,231,239]
        y=[1.4,1.4,.90,.86,1.17,.95,1.28,1.33,.96,.89,.63,.92,.87,1.14,.87,.81]
        key*=np.interp(np.arange(len(key))/R,[a['clock'][2*q] for q in x],y)[:,None]
        return moth*(.078/level(moth))+key*(.041/level(key))
    if k in ('09p','09f'):
        rows=[]
        for t,z,p,v,c,_,amp,_,_,i,q,subject,d in a['notes']:
            if m=='F':
                from render_music import temperament_offsets
                temper=temperament_offsets('bach-lehman')
                c=temper[p%12]
                if i==0 and q==130.5:
                    change=a['clock'][276]
                    rows.append((i,t,change-.035,p,c,v,q/6+1))
                    t=change;p-=1;c=temper[p%12]
            if k=='09p' and i==0 and q==130.5:z=a['scoreTime']+.95
            rows.append((i,t,z,p,c,v,1+q/a['meter']))
        return sum(organ.render(rows,a['seconds'],'prelude' if k=='09p' else 'fugue'))
    return pipes(k,a)

def level(y):
    filt=signal.butter(2,81,fs=R,btype='highpass',output='sos')
    power=[]
    for i in range(0,len(y),R*4):
        z=signal.sosfilt(filt,y[i:i+R*4],axis=0)
        power.extend(np.mean(z[:len(z)//8820*8820].reshape(-1,8820,2)**2,axis=(1,2)))
    power=np.array(power)
    return np.sqrt(power[power>power.mean()*.077].mean())

def make(k,m,*,performance=None,folder=A):
    a=data('performances',k) if performance is None else performance
    start=time.monotonic()
    y=np.asarray(sound(k,a,m),dtype='<f4')
    assert y.shape==(round(R*a['seconds']),2) and np.isfinite(y).all()
    target={'08p':.069,'eight':.071,'09p':.072,'12p':.066,'13p':.071,'17p':.063,'17f':.071,
        '18p':.064,'20p':.068,'22p':.066,'22f':.072,'24f':.083,'after':.061,'hour':.063,'return':.061}.get(k,.076)
    if m=='O':target*=.953
    y*=min(target/level(y),1.17/max(abs(y.max()),abs(y.min())))
    tail=min(R,round((a['seconds']-a['scoreTime'])*R*.63))
    if tail>0:y[-tail:]*=np.linspace(1.,0.,tail,dtype='f')[:,None]
    for sign in (1,-1):
        cut=y*sign>.66
        y[cut]=sign*(.66+.222*np.tanh((sign*y[cut]-.66)/.222))
    out=folder/(k+'-'+m+'.flac')
    folder.mkdir(parents=True,exist_ok=True)
    meta=['-metadata','title='+a['title']+' · '+TYPES[m],'-metadata','artist=OpenAI Codex for Sam',
          '-metadata','album=The Book of Hours · The Well-Tempered clAIvier','-metadata',
          'comment=Grand after Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0. Retuned, voiced and mixed.']
    tmp=out.with_suffix('.tmp.flac')
    sp.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','f32le','-ar',str(R),'-ac','2','-i','-',
            *meta,'-sample_fmt','s16','-compression_level','4',tmp],input=y.tobytes(),check=True)
    with tmp.open('rb') as stream:
        frames=int.from_bytes(stream.read(26)[18:26],'big') & ((1<<36)-1)
    assert frames==len(y),(k,m,frames,len(y))
    tmp.replace(out)
    print(k,m,round(time.monotonic()-start,1),'s',round(level(y),4),round(max(abs(y.max()),-y.min()),3),flush=True)

if __name__=='__main__':
    import concurrent.futures
    work=[]
    for k in sys.argv[1:] or ALL:
        if ':' in k:k,m=k.split(':');modes=[m]
        else:modes=takes(k)
        for m in modes:
            f=A/(k+'-'+m+'.flac')
            if not f.exists() or f.stat().st_mtime < max(Path(__file__).stat().st_mtime,(OUT/'performances'/(k+'.json')).stat().st_mtime):
                work.append((k,m))
    with concurrent.futures.ProcessPoolExecutor(int(os.environ.get('JOBS',2))) as ex:
        fs=[ex.submit(make,*args) for args in work]
        for f in concurrent.futures.as_completed(fs):f.result()
