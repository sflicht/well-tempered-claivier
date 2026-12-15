"""Render a performance on Alexander Holm's recorded Yamaha C5 (Salamander Grand Piano V3,
CC BY 3.0; see CREDITS.txt).  By Astra (OpenAI Codex) for Cantabile on branch ink-and-air.

    python3 grand.py path/to/bank in.json out.wav

The performance format is made by perform.py; tools/render_grand.py and
tools/render_spatial.py --grand are the front ends.  Changes from Cantabile: the bank
defaults to tools/grand/bank (or $GRAND_BANK), and render() can leave out the grand's own
room, take the damper pedal from outside and leave out the pedal's own sounds, so that
render_spatial.py can play each voice dry on its own instrument under the whole piece's pedal;
and each sampled zone is retuned onto the piano's smooth stretch (ZONE_CENTS, tuning.py).
"""
from pathlib import Path
import ctypes as ct,math,os,json,sys,subprocess as sp,bisect
from functools import lru_cache
import numpy as np
R=44100
HERE=Path(__file__).resolve().parent
BANK=Path(os.environ.get('GRAND_BANK',HERE/'bank'))
# Cents added to each sampled key's zone (the key and its two neighbours) so that the piano's own
# tuning follows a smooth stretch: measured by tuning.py on grand.py's own output.  Most zones lie
# within 4 c of the stretch, C3 10 c flat of it; uncorrected, those errors would be as large as
# the differences between the temperaments the cycle compares.  Not in Cantabile.
ZONE_CENTS={30:-1.2,33:-1.9,36:2.3,39:3.3,42:-1.4,45:-0.1,48:10.4,51:-2.5,54:3.3,57:-3.7,60:-1.1,63:-3.0,
            66:2.5,69:-0.3,72:-0.7,75:-0.7,78:0.0,81:-1.3,84:0.2,87:3.7,90:-0.2,93:5.0,96:-4.0,99:2.8,102:-2.4}
def engine():
    so=HERE/'strings.so'
    src=HERE/'strings.cpp'
    if not so.exists() or so.stat().st_mtime<src.stat().st_mtime:
        tmp=so.with_suffix('.'+str(os.getpid())+'.so')
        sp.run(['g++','-O3','-std=c++17','-shared','-fPIC',src,'-o',tmp],check=True)
        tmp.replace(so)
    dsp=ct.CDLL(str(so))
    P,I,F,D=ct.c_void_p,ct.c_int,ct.c_float,ct.c_double
    dsp.key.argtypes=[P,I,P,I,I,I,I,D,F,F,F,I,I,F,F,F];dsp.key.restype=None
    dsp.space.argtypes=[P,I,F,F];dsp.space.restype=None
    return dsp

def clamp(v,a=0,b=1):return max(a,min(b,v))
def db(x):return 10**(x/20)
def frames(t):return int(round(R*t))
def seconds(q,s):
    i=int(q*2);c=s['clock']
    if i>=len(c)-1:return c[-1]
    return c[i]+(q*2-i)*(c[i+1]-c[i])
def dampers(s,plain):
    if plain:return []
    if 'pedal' in s:
        return [(seconds(a,s),seconds(b,s),z)for a,b,z in s['pedal']]
    # Pedal changes only at a gait suited to the piece. Keep running
    # figures clear. A wash of resonance follows the bass in slow music.
    code=s['p'];bar=s['meter'];end=s['end']
    song=code in ('03p','04f','05f','06p','06f','08p','08f','10p','12p','12f','13p','15p','16p','17p','17f','18p','18f','21p','21f','22p','22f','24p','24f','25f','29f','31f','viii')
    ordinary=code in ('01p','02p','04p','05p','07p','09p','09f','10f','11p','13f','14p','15f','16f','19p','20p','20f','23p','23f')
    if not (song or ordinary):
        return [(max(0,s['scoreTime']-1.1),s['scoreTime']+.24,.94)]
    strikes={}
    for n in s['notes']:
        q=n[10];strikes.setdefault(q,[]).append(n)
    leg=[];pres=[q for q,a in strikes.items()if any(n[2]<52 and n[12]>=.5 for n in a)]
    for q,seq in sorted(strikes.items()):
        if q%1 and q not in pres:continue
        if len(seq)==1 and q%bar!=0 and q not in pres and seq[0][12]<1:continue
        if code=='08f' and 98<=q<106:continue
        stop=min(end,q+(1.5 if bar in (3,6) and q%bar==0 else 1))
        if song and q in pres:stop=min(end,q+2)
        if code=='01p':stop=min(end,q+1)
        t=seconds(q,s);z=seconds(stop,s)
        if leg and t<leg[-1][1]-.01:leg[-1][1]=t-.013
        if z-t<.22:continue
        deep=(.895 if song else .72)+(.04 if q in pres else -.015)
        leg.append([t+.024,z-.032,deep])
    if leg:leg[-1][1]=s['scoreTime']+.24;leg[-1][2]=.974
    return leg
class Grand:
    def __init__(self,bank=None):
        self.dsp=engine();self.bank=Path(bank or BANK)
        self.meta=json.loads((self.bank/'measurements.json').read_text())
    @lru_cache(None)
    def sample(self,key):
        a=np.memmap(self.bank/'cache'/(key+'.f32'),'<f4','r').reshape(-1,2)
        m=self.meta.get(key)
        if not m:return a,64,0,0
        p=int(key.split('v')[0])
        trim=max(60,frames(m['first_ms']/1000-.005))
        # Small relative microphone delays can extinguish C5 in mono.
        # Find a local positive correlation and retain some stereo width.
        lag=0
        if m['stereo']<.12:
            ll=a[80:10080,0];rr=a[:10200,1]
            scores=np.correlate(rr,ll,'valid')
            lags=np.arange(len(scores))-80
            lag=int(lags[np.argmax(scores-.12*max(scores)*np.abs(lags)/48)])
        # Tame adjacent sampling zone jumps while retaining the instrument's
        # register and the natural weight of the bass.
        mid=np.interp(p,[21,35,48,60,72,78,84,96,108],[-19,-19.45,-20,-20.9,-22.6,-23.4,-25,-29,-33])
        return a,trim,lag,mid-m['rms']
    def duplex(self,y,p,t,span,weight,index,speed):
        """Sustain a few exposed treble suspensions. Estimate string modes
        in the actual key recording, after the hammer noise, and let a small
        undamped component of each keep ringing. No retrigger or loop."""
        root=3*round(p/3)
        a,trim,lag,corr=self.sample(str(root)+'v'+str(2+3*index))
        seg=a[trim+frames(.12):trim+frames(.61)].astype('d')
        mid=seg.mean(axis=1)
        size=65536
        spec=abs(np.fft.rfft(mid*np.hanning(len(mid)),size))
        start=frames(t)
        out=y[start:start+frames(span+.68)]
        tm=np.arange(len(out))/R
        release=np.exp(-15*np.maximum(0,tm-span))
        env=(1-np.exp(-2.7*tm))**2 * release
        f=440*2**((root-69)/12)
        # The hammer recordings have their own stretch and inharmonicity.
        for k in range(1,5):
            lo,hi=[round(f*k*size*z/R) for z in (.983,1.031)]
            b=lo+spec[lo:hi].argmax()
            x,z,w=np.log(spec[b-1:b+2]+1e-11)
            hz=(b+.5*(x-w)/(x-2*z+w))*R/size
            energy=np.sqrt(2)*spec[b]/len(mid)*4
            mode=weight*db(.80*corr)*energy*.28*env*np.exp(-tm*(.265+.113*(k-1)))
            phase=2*math.pi*(hz*speed*tm+.035*np.sin(2*math.pi*tm*.38))
            out[:,0]+=mode*(.73*np.sin(phase)+.27*np.sin(phase-1.8*tm+.2))
            out[:,1]+=mode*(.68*np.sin(phase+.3)+.32*np.sin(phase+2.2*tm-.18))
    def render(self,s,plain=False,room=True,pedal=None,mechanics=True):
        """Stereo float32 at R, unnormalised, frame 0 = performance time 0.
        room=False: no dsp.space (the caller adds its own room).  pedal: the damper
        timeline [(down_s, up_s, depth)] to use instead of dampers(s, plain).
        mechanics=False: no pedal thumps."""
        y=np.zeros((frames(s['seconds']),2),np.float32);dsp=self.dsp
        def play(key,t,hold,lift,depth,strength,speed,tau,width,cut,pan=0,tame=False):
            a,trim,lag,correction=self.sample(key)
            if tame:strength*=db(correction*.80)
            dsp.key(y.ctypes.data,len(y),a.ctypes.data,len(a),frames(t-.005),trim,lag,speed,
                strength*math.sqrt(1-pan),strength*math.sqrt(1+pan),width,
                frames(hold),frames(lift),depth,tau,cut)
        if pedal is None:pedal=dampers(s,plain)
        downs=[e[0] for e in pedal]
        prev={};notes=[]
        for row in sorted(s['notes']):
            n=list(row);p=n[2];t=n[0]
            if p in prev and (t-prev[p][0]<.028 or prev[p][10]==n[10]):
                first=prev[p]
                first[1]=max(n[1],first[1])
                if n[3]*n[6]>first[3]*first[6]:first[3:7]=n[3:7]
            else:
                if p in prev:prev[p][1]=min(prev[p][1],t-.015)
                prev[p]=n;notes.append(n)
        last={}
        for j,n in enumerate(notes):
            t,z,p,v,ct,_,amp,_,shade,i,q,sub,d=n
            touch=clamp(v+4*shade,20,100)
            a=bisect.bisect_right(downs,z)-1
            depth=0;lift=z
            if a>=0 and z<pedal[a][1]:
                _,lift,depth=pedal[a]
            root=3*round(p/3)
            root=clamp(root,21,105)
            speed=2**((p-root+(ct+ZONE_CENTS.get(root,0))/100)/12)
            span=max(.027,z-t)
            tail=np.interp(p,[21,36,60,72,82,90],[.123,.094,.055,.05,.10,1.6])
            if p>=89:tail=1.85
            # Overlapping fingers were lifted before repeated blows above.
            # An exposed line has both colour and level under finger control.
            frac=clamp((touch-32)/14,0,4)
            k=min(3,int(frac));rho=frac-k
            theta=clamp((rho-.24)/.52)
            theta=theta*theta*(3-2*theta)
            weight=clamp(amp,.001,2.4)*db(.316*(v-65)+.0014*min(0,v-63)*abs(v-63))
            if v>86:weight*=db(-.192*(v-86))
            if p in last and t-last[p]<.54 and .04<theta<.96:
                theta=clamp(theta+.105*(-1 if j%2 else 1))
            last[p]=t
            pan=clamp(.0038*(p-59),-.15,.15)
            for index,gain in [(k,math.cos(theta*1.5707963)),(k+1,math.sin(theta*1.5707963))]:
                if gain<.001:continue
                key=str(root)+'v'+str(2+3*index)
                m=self.meta[key]
                adj=db(([-10,-4,0,3,6][index])*(-.2))
                play(key,t,span,lift-t,depth,weight*gain*adj,speed,tail,.81,clamp(2400+touch*123+shade*1350,3000,17000),pan,True)
            if not plain and i==0 and q in s.get('ring',[]):
                self.duplex(y,p,t,span,weight,k+int(theta>.5),speed)
            if not plain:
                release='rel'+str(root)
                play(release,z-.012,.24,.24,0,.0035*weight**.49,speed,.045,.65,2400)
                if p<=87:
                    play('harm'+str(root),t,min(1.3,span+.24),lift-t,depth,
                       (.17+depth*.94)*weight,speed,.17,.95,4200)
        for j,(a,b,x) in enumerate(pedal):
            if not mechanics or b-a<.7 or x<.91:continue
            for action,key in ((a,'pedalD'),(b,'pedalU')):
                play(key+str(1+j%2),action,.31,.31,0,.009,1,.096,.87,1800)
        decay=1.13 if plain else clamp(1.55+.26*s['room'][1],1.6,2.75)
        wet=.087 if plain else clamp(.096+.30*s['room'][0],.127,.23)
        if room:dsp.space(y.ctypes.data,len(y),decay,wet)
        return y
def wav(path,y):
    assert np.isfinite(y).all()
    gain=.856/np.max(np.abs(y))
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','pcm_s24le',path],input=(y*gain).astype('<f4').tobytes(),check=True)
if __name__=='__main__':
    bank,score,dest=sys.argv[1:4]
    a=json.loads(Path(score).read_text())
    wav(dest,Grand(bank).render(a,'--plain' in sys.argv))
