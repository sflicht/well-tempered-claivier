"""Quill, a model of two unison harpsichord registers for the Clock.

The bridge receives two independent plucks and damper contacts per key.
The soundboard and the air in the case are shared. The output contains
the direct radiated sound. The recording room is added by the mixer.
"""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import signal

RATE=44100

# Quill voicing at the bench. The register tilt and individual hot
# notes were checked with chromatic half-second strokes, 350 ms down.
# Apply about two thirds of the correction, retaining local colour.
_TRIM=10**(np.array([
    -1.4,-0.2,-1.4,-0.7,-1.2,-0.7,-2.2,-0.8,
     0.1, 1.4, 0.2,-2.5,-1.3,-1.4,-1.5,-0.1,
    -0.2, 0.8,-0.2,-0.2,-0.2,-0.5,-1.0,-0.1,
    -0.1,-0.4,-0.2, 1.0, 1.8, 1.4, 1.6, 0.1,
     0.5, 0.0, 0.4, 1.9, 2.1, 1.9, 0.8, 1.0,
     1.7, 0.8,-0.1, 0.8, 1.4,-0.1, 1.4, 1.0,
     1.0, 2.8, 1.0, 1.5, 2.8, 2.1, 2.1, 1.7
])/20)


@lru_cache(None)
def _engine():
    with tempfile.TemporaryDirectory() as folder:
        target=Path(folder)/'quill.so'
        subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',
                        Path(__file__).with_suffix('.cpp'),'-o',target],check=True)
        engine=ct.CDLL(str(target))
    i,f=ct.c_int,ct.c_double
    engine.excite.argtypes=[ct.c_void_p,i,i,i,i,f,f,i,f]
    engine.excite.restype=None
    return engine

@lru_cache(None)
def _board():
    """Modal impulse responses at two nearby points on the lid side."""
    rng=np.random.default_rng(1566)
    t=np.arange(int(.42*RATE))/RATE
    ir=np.zeros((len(t),2))
    # The rose, air cavity and the widest spans of the soundboard.
    modes=[(94,12,1.1),(131,10,.8),(169,16,1.1),(206,19,.85),
           (238,21,.49),(267,19,.67),(311,23,.52),(358,24,.47),
           (394,26,.47),(423,19,.45),(475,31,.57),(529,30,.55)]
    f=535
    while f<12000:
        f+=rng.uniform(16,56)
        modes.append((f,rng.uniform(22,51),
                      rng.uniform(.21,.78)/(1+(f/2200)**1.2)**.5))
    for f,q,strength in modes:
        a=np.pi*f/q
        k=min(len(t),int(9*RATE/a))
        # Local phase at the microphones, with short delays from the lid.
        phase=rng.uniform(-1.6,1.6)
        spread=rng.uniform(-1,1)*min(1.1,.0011*f)
        gain=2*a/RATE*strength
        w=2*np.pi*f*t[:k]+phase
        amp=gain*np.exp(-a*t[:k])
        ir[:k,0]+=amp*np.cos(w-spread)
        ir[:k,1]+=amp*np.cos(w+spread)
    ir[0]+=.455
    ir[23]+=[.17,.12]
    ir[47]+=[-.08,-.09]
    ir[86]+=[.07,.12]
    # Diffuse returns from the cheek, spine and lid.
    for j in range(165):
        direction=rng.uniform(-1,1)
        pos=int(25+abs(rng.normal())*180)
        level=.063*rng.normal()*np.exp(-pos/310)
        ir[pos,0]+=level
        ir[pos+int(direction*15),1]+=level
    for j in range(3200):
        pos=rng.integers(128,2500)
        ir[pos]+=rng.normal(size=2)*.021*np.exp(-pos/1015)
    # Short sympathetic tails in the damped strings.
    for key in range(30,86):
        freq=440*2**((key-69)/12)
        for h in range(1,4):
            mode=h*freq
            a=28+mode*.019
            size=int(8*RATE/a)
            tail=t[:size,None]
            ph=rng.uniform(-np.pi,np.pi,2)
            ir[:size]+=np.exp(-a*tail)*np.cos(2*np.pi*mode*tail+ph)*.000135
    ir=signal.sosfilt(signal.butter(2,90,'highpass',fs=RATE,output='sos'),ir,axis=0)
    # Balance the resonant regions of the wood.
    for f,q,db in [(171,.69,3.1),(485,1.,-3.2),(1450,1,-3.1),(5310,.75,3.6)]:
        a=10**(db/40)
        w=2*np.pi*f/RATE
        b=np.sin(w)/(2*q)
        ir=signal.lfilter([1+a*b,-2*np.cos(w),1-a*b],
                          [1+b/a,-2*np.cos(w),1-b/a],ir,axis=0)
    return ir.astype('f')

def render(notes,seconds,only=None):
    """Render [start_sec, stop_sec, MIDI pitch, velocity] to float32 stereo."""
    engine=_engine()
    out=np.zeros((round(seconds*RATE),2),dtype='f')
    for j,event in enumerate(notes):
        if only is not None and event[9]!=only:continue
        start,stop,pitch,velocity=event[:4]
        a=max(0,round(start*RATE))
        b=min(len(out),round(stop*RATE))
        if b<=a:
            continue
        hz=440*2**((float(pitch)-69)/12)
        trim=_TRIM[max(0,min(len(_TRIM)-1,round(pitch)-30))]
        engine.excite(out.ctypes.data,len(out),a,b,round(pitch),hz,velocity,j,trim)
    ir=_board()
    for i in range(2):
        out[:,i]=signal.oaconvolve(out[:,i],ir[:,i])[:len(out)]
    return out
