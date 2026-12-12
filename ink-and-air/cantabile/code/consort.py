"""A small consort of bowed gut strings. Render an Ink & Air event file."""
import argparse,math,json,subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.io import wavfile
from scipy import signal

R=44100
HERE=Path(__file__).resolve().parent
def bound(v,lo=0.,hi=1.): return min(hi,max(lo,v))
def fir(x,h):
    return signal.oaconvolve(x.astype('f'),h.astype('f'))[:len(x)]
def wood(low,seed):
    """A travelling bridge impulse and partially opposing plate modes."""
    rng=np.random.default_rng(seed)
    t=np.arange(6144)/R
    f=np.fft.rfftfreq(len(t),1/R)
    scale=.94*2**(low*.053-3.43)*rng.uniform(.972,1.033)
    scale=bound(scale,.322,1)
    # The air mode, main top/back resonances, the first five bending modes,
    # then a crowded upper band up to the bridge ridge.
    response=np.zeros_like(t)
    details=[(276,.85,14),(367,.31,18),(423,.92,24),(505,1.3,19),
             (571,1.11,23),(675,.55,28),(774,.76,23),(838,.80,27),(975,.72,23)]
    for fr,amp,Q in details:
        hz=fr*scale*rng.uniform(.964,1.036)
        phase=rng.normal(.12,.19)
        g=rng.uniform(.9,1.1)*amp*(1 if rng.random()>.22 else -1)
        response+=g*np.sin(2*np.pi*hz*t+phase)*np.exp(-np.pi*hz/Q*t)*(hz/Q)
    for fr in np.geomspace(880*scale,11700,164):
        hz=fr*rng.uniform(.991,1.009)
        Q=rng.uniform(18,57)
        g=rng.normal()*np.interp(hz,[880*scale,1320*scale,2470*scale**.43,4300,8500,11900],
                                      [.22,.23,.41,.19,.074,.02])
        response+=g*np.sin(2*np.pi*hz*t+rng.normal()*.74)*np.exp(-np.pi*hz*t/Q)*(hz/Q)
    response*=2*np.pi/R
    # Bound sharp modes by the body scale while retaining phase and delay.
    spec=np.fft.rfft(response)
    tilt=np.interp(f,[0,100*scale,185*scale,274*scale,493*scale,890*scale,1460*scale**.79,
                        2410*scale**.47,3700*scale**.31,4980,6800,11400,22050],
                    [0,.42,.72,.83,.97,.94,.84,.98,.79,.40,.22,.094,.023])
    spec=tilt*((.39+.93*spec)/(1+.62*np.abs(spec)))
    impulse=np.roll(np.fft.irfft(spec),160)
    impulse[:160]*=np.sin(np.linspace(0,np.pi/2,160))**2
    impulse[-500:]*=np.sin(np.linspace(np.pi/2,0,500))**2
    return impulse,np.abs(np.fft.rfft(impulse,n=R))

def dissonance(e,nxt,notes):
    """Find a harmony change passing under a note that resolves by step."""
    t,end,key=e[:3]
    interval=abs(key-nxt[2])
    if end-t<.49 or interval not in (1,2) or nxt[0]-end>.12:return 0.,0.
    best,when=0.,0.
    for other in notes:
        on,off,p=other[:3]
        if on>=end-.068:break
        if on<=t+.14 or other[9]==e[9] or off-on<.12:continue
        before=(key-p)%12;after=(nxt[2]-p)%12
        if before in (0,3,4,7,8,9):continue
        weight=(1. if before in (1,11) else .79 if before in (2,10,6) else .49)
        if off<end-.13:weight*=.47
        if after in (1,2,6,10,11):weight*=.57
        if weight>best:best,when=weight,on-t
    return best,when

def planned(rows,idx,profile,notes,veil):
    """Plan bow groups from pitch distances and gate gaps inside one part."""
    rng=np.random.default_rng(56870+idx*5173)
    hz0=440*2**((np.median([e[2] for e in rows])-69)/12)
    heading=1
    motion=0
    speed0=5.5+.24*math.log2(hz0/300)+rng.uniform(-.42,.41)
    phase=rng.uniform(-1,1)
    centres=[0.]
    for x,y in zip(rows,rows[1:]):
        a,b,c=x[:3];s,_,p=y[:3]
        gap=s-b
        step=abs(c-p)
        pct=gap/(b-a)
        smooth=(1-bound((max(0,gap)-.012)/.08))*(1-bound((pct-.087)/.29))
        smooth*=0 if step==0 else .38 if step>=6 else .78 if step>=4 else 1
        smooth*=.55 if y[10]%4==0 and y[3]>x[3]+2 else 1
        centres.append(smooth)
    centres.append(0.)
    for j,e in enumerate(rows):
        t,end,key,vel,cent,_,amp,_,edge,_,beat,leader,length=e[:13]
        f=440*2**((key-69+cent/100)/12)
        d=end-t
        prev=rows[max(0,j-1)];nxt=rows[min(len(rows)-1,j+1)]
        step=key-prev[2]
        slur=centres[j];into=centres[j+1]
        if slur<.52 or motion>2.07:
            heading=-heading; motion=0
        motion+=d
        force=bound((vel-36)/92+.034*leader)
        opening=j==0 or t-prev[1]>.13
        closing=j==len(rows)-1 or nxt[0]-end>.11
        susp=key-nxt[2] in (1,2) and d>.62
        span=(12.5+18.7*force+5.1*susp+3.7*leader)*(.52+.48*bound(d/.69))
        span*=rng.uniform(.65,1.24)*(1-.21*veil)
        vigour=speed0+rng.uniform(-.37,.32)
        bow=heading*bound(motion/1.55)
        lift=.08*bound((nxt[3]-vel)/11,-1,1)*into
        pitch=rng.uniform(-1.45,1.45)+bound(step,-5,5)*.11
        reach=bound((nxt[2]-key)*2.0,-8,8)*into
        tension,swell=dissonance(e,nxt,notes)
        startBend=bound(-step*7.5,-33,33)*slur
        if closing:lift-=.085
        if opening:lift+=.071
        if susp:lift+=.037
        if into>.41:
            end=min(nxt[0]+.014,end+into*(nxt[0]-end+.008))
        if j and slur>.55:t=max(0,t-min(.013,d*.065))
        # Gentle compensation for the large resonances at body notes. Don't
        # remove their colour. Basic curve tapers the very high notes.
        h=np.arange(1,min(94,1+int(10900/f)))
        rad=np.linalg.norm(profile[np.minimum(R//2,np.rint(h*f).astype(int))]/np.power(h,.82) * np.clip(h*.87,.87,1.))
        calibrated=bound((.86/max(.11,rad))**.76,.67,2.5)
        # Keep a low string from blanket-masking the inner voices.
        gain=calibrated*amp*(vel/70)**1.73*(300/f)**.042
        gain*=.82+.18*bound((key-43)/26)
        gain*=1+.039*leader+.059*math.sin(phase+t*1.03)+.059*susp
        # Breathe through a succession of small unaccented passing notes.
        unaccented=bound((.41-d)/.27)*(1-.77*leader)
        gain*=1-.114*unaccented
        light=veil*bound(1.08-.67*leader-.33*force,.38,1)
        gain*=1-.22*light*bound((72-key)/32)
        phrasing=bound(d/1.32)*(.6+.35*opening)+rng.uniform(-.24,.31)
        yield [t,end,f,force,tension,slur,into,startBend,swell,reach,unaccented,edge,span,vigour,pitch,bow,gain,
               int(closing),bound(math.log2(440/f)*.48),lift,phrasing,light,int(rng.integers(1,2**31-1))]
def impulse(channel,rt):
    """Room tail behind the direct sound and individually placed reflections."""
    rng=np.random.default_rng(90722+956*channel)
    t=np.arange(int(R*rt))/R
    x=rng.standard_normal(len(t))
    fade=np.clip((t-.024)/.062,0,1)**1.3
    lo=signal.sosfilt(signal.butter(1,2870,fs=R,output='sos'),x)
    z=(lo*np.exp(-6.91*t/rt)+.31*(x-lo)*np.exp(-12.94*t/rt))*fade
    z=signal.sosfilt(signal.butter(1,415,btype="highpass",fs=R,output="sos"),z)
    return z/np.linalg.norm(z)

def seat(mono,pan,idx,wet):
    if isinstance(pan,float): seatpos=pan
    else:seatpos=pan[:,None]
    amps=np.sqrt(np.clip((1+seatpos*np.array([-1,1],'f'))*.5,0,1))
    y=mono[:,None]*amps
    if wet<=0:return y
    early=signal.sosfilt(signal.butter(1,6600,fs=R,output='sos'),mono).astype('f')
    x=float(np.median(pan))
    for ch in range(2):
        taps=[(6.7,.45),(11.1,-.39),(16.1,.29),(20.3,.22),(24.9,-.32),(38.3,.205),(51.1,.176)]
        for n,(ms,amp) in enumerate(taps):
            side=(-1 if ch==0 else 1)
            pos=math.sin(idx*1.74+n*1.24+ch*3.93)
            lag=round(R*.001*(ms+side*(2.81*x+1.7*pos)))
            y[lag:,ch]+=early[:-lag]*wet*amp*(1-.3*side*x+.21*pos)
    return y

def render(a,exe,wet=.315,rt=1.97,only=None,ending=None,start=0,veil=0):
    duration=min(a['seconds'],ending if ending is not None else a['seconds'])
    if not 0<=start<duration or duration-start<.01:
        raise ValueError('Choose a valid, nonempty performance span.')
    if not .15<rt<=15 or not 0<=wet<=2 or not 0<=veil<=1:
        raise ValueError('Use a positive room time under 15 s, wet 0–2, veil 0–1.')
    for e in a['notes']:
        if (len(e)<13 or not all(math.isfinite(x) for x in e[:13]) or
            not 0<=e[0]<e[1] or not 0<=e[2]<=127 or not 0<=e[3]<=127 or
            abs(e[4])>4800 or e[6]<0 or not -1<=e[7]<=1 or
            not (e[9] in range(len(a['voices'])))):
            raise ValueError(f'Invalid note row {e}')
    n=round(R*duration); y=np.zeros((n,2),'f')
    notes=sorted(a['notes'],key=lambda e:e[0])
    autopan=not any(e[7] for e in notes)
    for i,_ in enumerate(a['voices']):
        if only is not None and i not in only:continue
        rows=[e for e in notes if e[9]==i]
        if not rows:continue
        low=np.percentile([e[2]for e in rows],.3)
        h,spec=wood(low,i+2543)
        code=str(n)+'\n'+'\n'.join(' '.join(map(str,e))for e in planned(rows,i,spec,notes,veil) if e[0]<duration)+'\n'
        dry=np.frombuffer(sp.check_output([exe],input=code.encode()),'<f4')
        mono=fir(dry,h)
        if veil:
            centre=signal.sosfilt(signal.butter(1,[285,1010],fs=R,btype='bandpass',output='sos'),mono)
            mono-=(.39*veil)*centre
        pan=float(np.mean([e[7]for e in rows]))
        if autopan:pan=[-.4,.28,-.21,.4,-.04][i%5]
        if max(e[7]for e in rows)-min(e[7]for e in rows)>.02:
            pan=np.interp(np.arange(n)/R,[e[0] for e in rows],[e[7]for e in rows]).astype('f')
        y+=seat(mono,pan,i,wet)
    if wet>0:
        send=y.sum(axis=1)
        for ch in range(2):y[:,ch]+=wet*(.59+.11*veil)*fir(send,impulse(ch,rt))
    y=signal.sosfilt(signal.butter(2,[35,11600],btype='bandpass',fs=R,output='sos'),y,axis=0).astype('f')
    y=y[int(start*R):]
    l=min(int(.59*R),len(y)//3)
    y[-l:]*=np.cos(np.linspace(0,np.pi/2,l)[:,None])**2
    y[:min(l,2000)]*=np.sin(np.linspace(0,np.pi/2,min(l,2000))[:,None])**2
    return y

def main():
    p=argparse.ArgumentParser()
    p.add_argument('score',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--wet',default=.315,type=float);p.add_argument('--rt',default=1.97,type=float)
    p.add_argument('--solo',type=int,nargs='+')
    p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float)
    p.add_argument('--gain',type=float)
    p.add_argument('--veil',type=float,default=0,help='bow toward the fingerboard, 0–1')
    args=p.parse_args()
    a=json.loads(args.score.read_text())
    with TemporaryDirectory() as d:
        exe=Path(d)/'bow'
        sp.run(['g++','-std=c++17','-O3','-ffast-math',HERE/'bow.cpp','-o',exe],check=True)
        y=render(a,exe,args.wet,args.rt,args.solo,args.end,args.start,args.veil)
    if not np.isfinite(y).all():raise ValueError('Non-finite output.')
    peak=float(np.max(np.abs(y)))
    if peak==0:raise ValueError('The requested span contains no notes.')
    gain=args.gain if args.gain is not None else .88/peak
    if not math.isfinite(gain) or gain<=0:raise ValueError('Gain must be positive.')
    y*=gain
    print(f'{len(y)/R:.2f} sec | peak {peak*gain:.3f} | rms {np.mean(y*y)**.5:.4f} | gain {gain:.6f}')
    wavfile.write(args.out,R,y)
if __name__=='__main__':main()
