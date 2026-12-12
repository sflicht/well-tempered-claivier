"""Render the concert and the individual voices for the listening room."""
from play import *
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
import subprocess as sp, os
import organ, grand, quill

R=44100
AUDIO=OUT/'audio'
AUDIO.mkdir(exist_ok=True)
works={'mirror':['grand','quill'],'prelude':['pipes','grand','fixed'],'fugue':['pipes','grand'],'after':['grand','pipes']}
tags=['-metadata','album=The Well-Tempered clAIvier · Vespers','-metadata','artist=OpenAI Codex for Sam',
      '-metadata','genre=Classical','-metadata','comment=Grand piano based on Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0.']
def save(dest,y,quality,title):
    chan=1 if y.ndim==1 else 2
    args=['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(R),'-ac',str(chan),'-i','-']
    opt=['-b:a',str(quality)+'k'] if quality else ['-c:a','flac','-sample_fmt','s32']
    sp.run([*args,*tags,'-metadata','title='+title,*opt,dest],input=y.astype('<f4',copy=False).tobytes(),check=True)
def calibrated(a,piano):
    rows=copy.deepcopy(a['notes'])
    for n in rows:
        p=n[2];root=3*round(p/3)
        if a['p']=='prelude':
            # Subtract the measured tuning of the recording, including
            # the octave partial of the reference bell.
            cent=np.median([piano.meta[str(root)+'v'+str(i)]['cents']for i in [2,5,8,11,14]])
            n[4]-=float(cent if p!=40 else -6.32)
            if n[9]==4:n[6]=1.30
    return dict(a,notes=rows)
def registering(take,instrument):
    a=copy.deepcopy(take)
    m=a['p'];d=a['seconds']
    if instrument in ('pipes','fixed'):
        rows=[]
        for on,off,p,v,c,_,_,_,_,i,q,_,span in a['notes']:
            if instrument=='fixed':
                c=TEMP[p%12]
                # In the ordinary keyboard reading the missing interval
                # has to be played with a finger. Never glide the pipe.
                if q==130.5 and i==0:
                    z=a['clock'][276]
                    rows.append((i,on,z-.035,p,c,v,1+q/6))
                    p-=1;c=TEMP[3];on=z;q=138
            if m=='prelude' and i==0 and q>=130.5:
                off=a['scoreTime']+.95
            rows.append((i,on,off,p,c,v,1+q/a['meter']))
        stems=organ.render(rows,d,m)
        return sum(stems),stems
    if instrument=='quill':
        a['notes']=list({(r[10],r[2]):r for r in a['notes']}.values())
        for r in a['notes']:r[2]+=r[4]/100
        y=quill.render(a['notes'],d)
        grand.engine().space(y.ctypes.data,len(y),2.15,.19)
        return y,[]
    piano=grand.Grand(os.environ.get('BANK',ROOT/'bank'))
    a=calibrated(a,piano)
    if m=='prelude':
        # The fixed bell and the moving bass sometimes strike the same
        # written E. Give the bell its own strings so both tunings speak.
        y=piano.render(dict(a,notes=[n for n in a['notes'] if n[9]!=4]))
        y+=piano.render(dict(a,notes=[n for n in a['notes'] if n[9]==4],pedal=[]))
    else:
        y=piano.render(a)
    # A close microphone for a single line avoids multiplying pedal noises
    # and double-striking the common E flat in the full performance.
    stems=[]
    if works[m][0]=='grand':
        for i in range(len(a['voices'])):
            part=dict(a,notes=[n for n in a['notes'] if n[9]==i],pedal=[])
            stems.append(piano.render(part))
    return y,stems
def rms(y):
    z=signal.sosfilt(signal.butter(2,83,fs=R,btype='highpass',output='sos'),y,axis=0)
    p=(z[:len(z)//8820*8820].reshape(-1,8820,2)**2).mean(axis=(1,2))
    return np.sqrt(p[p>p.mean()*.07].mean())
def record(name,ins):
    a=json.loads((OUT/(name+'-take.json')).read_text())
    y,parts=registering(a,ins)
    target={'mirror':.079,'prelude':.072,'fugue':.078,'after':.061}[name]
    gain=min(target/rms(y),.948/np.max(np.abs(y)))
    y*=gain
    y[-R:]*=np.linspace(1,0,R,dtype='f')[:,None]
    assert np.isfinite(y).all()
    print(name,ins,'RMS',round(20*np.log10(rms(y)),1),'peak',round(abs(y).max(),3),flush=True)
    save(AUDIO/(name+'-'+ins+'.mp3'),y,192,a['title']+' · '+ins)
    if ins==works[name][0]:
        wavfile.write(OUT/(name+'.wav'),R,y)
        for i,part in enumerate(parts):
            # Keep an exposed fragment's own dynamics. Lift the quiet
            # entries for study without changing the ensemble master.
            v=min(.846/abs(part).max(),.084/rms(part))
            save(AUDIO/(name+'-'+str(i)+'.mp3'),v*part.mean(axis=1),80,a['title']+' · '+a['voices'][i])
def concert(piano=False):
    # Leave the prelude's last E sounding *over* the initial B of the fugue.
    q=round(.38*R)
    cues=[]
    chunks=[]
    for name in works:
        title=json.loads((OUT/(name+'-take.json')).read_text())['title']
        if piano and works[name][0]!='grand':
            a=json.loads((OUT/(name+'-take.json')).read_text())
            y=registering(a,'grand')[0]
            y*=min((.072 if name=='prelude' else .078)/rms(y),.948/np.max(np.abs(y)))
        else:
            y=wavfile.read(OUT/(name+'.wav'),mmap=True)[1]
        chunks.append((q,y));cues.append((q,title))
        q+=len(y)+round(R*dict(mirror=.5,prelude=-3.5,fugue=.36,after=0)[name])
    y=np.zeros((q,2),'f')
    for pos,x in chunks:y[pos:pos+len(x)]+=x
    assert np.max(np.abs(y))<=1
    dest='Vespers' if not piano else 'Vespers-Grand'
    if not piano:save(OUT/'Vespers.flac',y,None,'Vespers')
    ff=';FFMETADATA1\n'
    for i,(x,title) in enumerate(cues):
        end=cues[i+1][0] if i<3 else q
        ff+=f'[CHAPTER]\nTIMEBASE=1/{R}\nSTART={x}\nEND={end}\ntitle={title}\n'
        print(f'{x/R:.3f}',title)
    (OUT/'chapters.txt').write_text(ff)
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-i',OUT/'chapters.txt',
            '-map_chapters','1',*tags,'-metadata','title='+dest,'-b:a','256k',OUT/(dest+'.mp3')],input=y.tobytes(),check=True)
if __name__=='__main__':
    for m in sys.argv[1:] or [*works,'concert']:
        if m=='concert':
            concert();concert(True)
        else:
            for ins in works[m]:record(m,ins)
