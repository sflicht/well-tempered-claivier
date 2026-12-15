"""Near perspectives on each line for the Voices panel.
Keep all the other players in the room at a distance. At a unison the
rehearsal version retains the selected hand's full attack and duration.
"""
import subprocess as sp, tempfile
import numpy as np
from scipy import signal
from record import out, prepare_moth, scale, R, extract, quill, instrument, HERE, json, Path
import grand, consort

def near(y,name):
    y=scale(y,.087)
    mono=y.mean(axis=1).astype('<f4')
    mono*=min(.82/np.max(np.abs(mono)),1.)
    assert np.isfinite(mono).all()
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ac','1','-ar',str(R),
         '-i','-','-c:a','libmp3lame','-b:a','96k',out/('near-'+name+'.mp3')],input=mono.tobytes(),check=True)
    print(name,round(np.max(abs(mono)),3),flush=True)

def record():
    a,b=(json.loads((out/(k+'.json')).read_text()) for k in ('timing','hour'))
    piano=instrument()
    for i in range(4):
        near(piano.render(extract(prepare_moth(a) if i<2 else a,[i])),'p'+str(i))
        near(piano.render(extract(b,[i])),'h'+str(i))
    del piano
    for i in [2,3]:
        y=quill.render(extract(a,[2,3])['notes'],a['seconds'],only=i)
        y[:]=.87*signal.sosfilt(signal.butter(1,5700,fs=R,output='sos'),y,axis=0)+.13*y
        grand.engine().space(y.ctypes.data,len(y),2.42,.209)
        near(y,'q'+str(i))
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'bow'
        sp.run(['g++','-std=c++17','-O3','-ffast-math',HERE.parent/'cantabile/code/bow.cpp','-o',exe],check=True)
        for i in range(4):
            near(consort.render(b,exe,only=[i],wet=.39,rt=2.96,veil=.94),'v'+str(i))

if __name__=='__main__':record()
