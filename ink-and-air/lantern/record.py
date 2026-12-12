"""A pair of independent keyboard recordings and two ways to meet."""
from pathlib import Path
from music import *
import quill
from scipy import signal
import xml.etree.ElementTree as ET
import subprocess as sp
import shutil
out=HERE/'edition'
out.mkdir(exist_ok=True)
info='Piano based on Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0. Quill model by OpenAI Codex.'
def save(y,name,label,ext='mp3'):
    assert np.isfinite(y).all()
    tag=['-metadata','album=The Well-Tempered clAIvier · The Clock and the Moth','-metadata','artist=OpenAI Codex for Sam',
        '-metadata','title='+label,'-metadata','genre=Classical','-metadata','comment='+info]
    opts={'flac':['-c:a','flac','-sample_fmt','s32'],'mp3':['-b:a','256k'],'wav':['-c:a','pcm_s24le']}[ext]
    sp.run(['ffmpeg','-y','-v','error','-nostdin','-f','f32le','-ar','44100','-ac','2','-i','-',*tag,*opts,
            out/(name+'.'+ext)],check=True,input=y.astype('<f4',copy=False).tobytes())
def rms(y):
    z=signal.sosfilt(signal.butter(2,93,fs=R,btype='highpass',output='sos'),y,axis=0)
    m=np.mean(z[:len(z)//8820*8820].reshape(-1,8820,2)**2,axis=(1,2))
    return np.sqrt(np.mean(m[m>m.mean()*.07]))
def scale(y,v):
    y*=v/rms(y)
    y[-R:]*=np.linspace(1,0,R,dtype=np.float32)[:,None]
    return y
def prepare_moth(a):
    moth=extract(a,[0,1])
    # Use shallow changes on open landings. The ticking notes stay dry.
    moth['pedal']=[]
    for j in (5,7,10,12,14,16,17,19,21,24,35,40,42,45,46,49,53,54,58,60,62,66,67,69,70,71,72,73,78,80):
        q=3*(j-1)
        moth['pedal'].append([q+.04,q+(2.98 if j==80 else 1.36),.72 if j<65 else .84])
    moth['ring']=[195+1,216,237]
    return moth

def mix(a):
    piano=instrument()
    moth=prepare_moth(a);tick=extract(a,[2,3])
    m=scale(piano.render(moth),.077)
    del piano
    p=scale(instrument().render(tick),.056)
    c=quill.render(tick['notes'],a['seconds'])
    # Join the room of the grand. Tame only the very top of the pluck spectrum.
    f=signal.butter(1,5700,fs=R,output='sos')
    c[:]=.87*signal.sosfilt(f,c,axis=0)+.13*c
    import grand
    grand.engine().space(c.ctypes.data,len(c),2.42,.209)
    scale(c,.0375)
    for sound,amount in ((c,.94),(p,.99)):
        # More foreground in the opening and final appearances of the mechanism.
        pts=[(0,1.42),(3.8,1.42),(4.4,.95),(8,.91),(16,.91),(22,.96),(24,1.14),
             (27,1.06),(32,1.36),(33.8,1.33),(36,.88),(39,.92),(43,1.10),(46,.93),
             (48,.65),(52,.66),(57,.91),(60,.92),(64,.96),(67,.92),(70,.88),(73,1.15),
             (76,.96),(79,.82),(79.7,.86)]
        starts=[a['clock'][round(j*6)]*R for j,v in pts]
        sound*=np.interp(np.arange(len(sound)),starts,[v*amount for j,v in pts]).astype('f')[:,None]
    m*=[.93,1.06];p*=[1.06,.93];c*=[1.10,.89]
    # One gain for all, so interactive combinations and continuous takes agree.
    factor=min(1.05,.903/max(abs(m+p).max(),abs(m+c).max(),abs(m).max(),abs(c).max(),abs(p).max()))
    for sound,name,title in [(c,'quill','The Clock · Double manual'),(p,'clock','The Clock · Grand'),(m,'moth','The Moth · Grand')]:
        sound*=factor
        print(name,rms(sound),abs(sound).max(),flush=True)
        save(sound,name,title)
    for sound,name,title in [(m+c,'The-Clock-and-the-Moth','The Clock and the Moth'),(m+p,'Two-Grands','The Clock and the Moth · Two grands')]:
        print(name,rms(sound),abs(sound).max(),flush=True)
        save(sound,name,title)
        if name!='Two-Grands':
            save(sound,name,title,'wav')
            save(sound,name,title,'flac')
def parts(score,a):
    xml=out/'Lantern.musicxml'
    notation.engrave(score,xml,a)
    doc=ET.parse(xml)
    notation.mark_score(doc,a,False)
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    notation.write_midi(out/'Lantern.mid',a,sig)
    notation.verify_midi(out/'Lantern.mid',a)
    for f,r in (('song',score),('timing',a)):
        (out/(f+'.json')).write_text(json.dumps(r,separators=(',',':'),ensure_ascii=False))
    shutil.copyfile(HERE.parent/'cantabile/code/CREDITS.txt',out/'CREDITS.txt')
if __name__=='__main__':
    s,bars=manuscript()
    a=play(s,bars)
    parts(s,a)
    if '--scores' not in sys.argv:mix(a)
