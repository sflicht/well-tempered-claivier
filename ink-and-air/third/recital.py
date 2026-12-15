"""Render The Last Watch. The clock is integrated in written eighth notes."""
import os,sys,json,math,shutil,subprocess as sp,xml.etree.ElementTree as ET
from pathlib import Path
from importlib import import_module
HERE=Path(__file__).resolve().parent
OUT=Path(os.getenv("WATCH",HERE/'edition')).resolve()
os.environ['HOURS']=str(OUT)
sys.path.insert(0,str(HERE.parent/'hours'))
from house import KEYS,ROMAN,put,data,BANK
import numpy as np
from scipy.interpolate import PchipInterpolator
from render_music import temperament_offsets
import grand,sound,notation,folios
sys.path.insert(0,str(HERE))
import proof
PARTS='xvii xviii xix xx xxi xxii xxiii xxiv'.split()
CODES=[f'{n}{form}' for n in range(17,25) for form in 'pf']
WEB=OUT/'web'
def new(k):
    index=int(k[:2])-17
    w=import_module(PARTS[index]).build()[int(k.endswith('f'))]
    return w

def perform(k,w):
    proof.scan(w)
    n,d=w['meter'];bar=n*4/d
    num=int(k[:2])-1
    voices=w['voices'];count=len(voices)
    end=round(max(q+l for v in voices for q,l,p in v)*2)/2
    key,mode=KEYS[num].split()
    key=key.replace('♯','#').replace('♭','b')
    label=('Prelude ' if k[-1]=='p' else 'Fugue ')+ROMAN[num]
    style=w.get('style','singing')
    bpm=w['bpm']
    entries=sorted((float(q),int(i),s) for q,i,s in w['entries'])
    marked={i:[q for q,j,_ in entries if j==i] for i in range(count)}
    names={1:['Canto'],2:['Canto','Basso'],3:['Canto','Alto','Basso'],4:['Canto','Alto','Tenore','Basso']}[count]
    # Form the long arcs first. Use limited cubic interpolation at direction
    # changes, so that a caesura never drops below its specified pulse.
    shape=w.get('curves') or [(0,bpm,56),(end*.34,bpm*1.042,63),(end*.6,bpm*.993,53),
        (end*.83,bpm*1.03,61),(end,bpm*.89,48)]
    q,b,v=np.array(shape,dtype=float).T
    pulse=PchipInterpolator(q,b);weight=PchipInterpolator(q,v)
    beat=1.5 if d==8 and n%3==0 else 1
    clock=[0.]
    for j in range(round(2*end)):
        x=j/2+.25
        m=min(q[-1],max(q[0],x))
        speed=float(pulse(m))
        breath=1-.019*math.cos(math.tau*(x+.15)/bar)
        if x>=end-bar*.63:breath-=.095*(1-(end-x)/(.63*bar))
        clock.append(clock[-1]+30/(speed*breath))
    def time(q):
        i=math.floor(q*2)
        return clock[i]+(clock[i+1]-clock[i])*(q*2-i) if i<len(clock)-1 else clock[-1]
    score_time=clock[-1];tail=3.95 if k=='24f' else 2.6
    a=dict(p=k,voices=names,scoreTime=score_time,seconds=score_time+tail,clock=clock,
           room=[.232 if style in ('singing','grave') else .155,1.52],end=end,meter=bar,
           pedal=[],ring=[],notes=[],title=label+' · '+w['title'],cues=[[t,s] for t,i,s in entries])
    if len(a['cues'])>1 and a['cues'][-1][0]>=end:a['cues'].pop()
    tint={'G#':{7:'fisis',0:'bis',5:'eis'},'B':{5:'eis',0:'bis'},
        'Bb':{1:'des' if mode=='minor' else 'cis',4:'e',11:'ces' if mode=='minor' else 'b',
              9:'a',6:'ges' if mode=='minor' else 'fis'},'Ab':{11:'b',2:'d'},'A':{3:'dis',10:'bes',5:'f'}}
    tempo_word={'singing':'Cantabile','grave':'Sostenuto','dance':'Con moto','running':'Allegro'}[style]
    s=dict(metadata=dict(title='The Well-Tempered clAIvier',subtitle=a['title'],meter=[n,d],bpm=bpm,
        composer='OpenAI Codex for Sam',key=key,mode=mode,tempo_text=tempo_word,markers=[],
        pitch_spellings={str(pc):z for pc,z in tint.get(key,{}).items()}),voices=[],
        subject_entries=[dict(voice=i,t=t,label=z)for t,i,z in entries])
    tuning=temperament_offsets('bach-lehman')
    for i,line in enumerate(voices):
        part=dict(name=names[i],abbr=names[i][0]+'.',clef='bass' if np.median([p for _,_,p in line])<59 else 'treble',events=[])
        s['voices'].append(part)
        for j,(t,l,p) in enumerate(line):
            t,l,p=float(t),float(l),int(p)
            prev=line[j-1] if j else (-10,0,p)
            nxt=line[j+1] if j+1<len(line) else (end+1,1,p)
            entry=max((x for x in marked[i] if x<=t),default=-100)
            voice=max(0,1-(t-entry)/(bar*1.65))
            on=abs(t%beat)<.0001
            agogic=(2.8 if t%bar==0 else 1 if on else -1.45)
            crest=(p>prev[2] and p>=nxt[2])
            # Weight belongs to the moving voice. Preserve a light, audible
            # bass without making every low A twice a treble note.
            pressure=float(weight(min(q[-1],max(q[0],t))))
            vel=pressure+agogic+4.7*voice+1.6*crest+(1.4 if l>=beat else -1 if l<=.26 else 0)
            vel+=1.3 if i==0 else -.6 if i==count-1 else -1.4
            if p<45:vel-=2
            if nxt[0]>t+l+.125:vel-=2
            if t+l>=end:vel-=1
            vel=max(33,min(82,round(vel)))
            lag=(.0032*(count-i-1) if t>0 else .0016*(count-i-1)) + .004*crest-.0025*voice
            start=max(0,time(t)+lag)
            step=abs(nxt[2]-p)
            gap=nxt[0]-t-l
            gate={'dance':.84,'running':.87,'grave':.954,'singing':.94}[style]
            if 0<step<=2 and gap==0:gate+=.052
            if step>4 and l<=beat:gate-=.065
            if l>=1.5:gate=max(.97,gate)
            if step==0 and gap==0:gate=min(.80,gate)
            if t+l>=end:gate=1
            finish=start+(time(t+l)-time(t))*gate
            if gap==0 and nxt[2]==p:finish=min(finish,time(nxt[0])-.026)
            a['notes'].append([start,finish,p,vel,tuning[p%12],0,1,0,.04*voice,i,t,int(voice>0),l])
            part['events'].append(dict(t=t,d=l,p=p,v=vel))
    a['notes'].sort()
    # Touch the damper pedal only at the last harmony.
    final=max(r[10] for r in a['notes'])
    if final+.15<end:a['pedal']=[[final+.05,end,.85]]
    cat=dict(code=k,label=label,key=KEYS[num],title=w['title'],note=w['note'],entries=entries,
             names=names,meter=bar,clock=[round(x,6) for x in clock],end=end,seconds=a['seconds'],
             sourceMeter=[n,d],style=style)
    if 'spell' in w:
        w['spell'](k,s)
    else:
        from spelling import refine
        refine(k,s)
    return s,a,cat

def save(k,force=False,*,piece=None,edition='The Last Watch'):
    s,a,c=perform(k,new(k) if piece is None else piece)
    file=OUT/'performances'/(k+'.json')
    flac=OUT/'audio'/(k+'-P.flac')
    update=not file.exists() or data('performances',k)!=json.loads(json.dumps(a)) or not flac.exists()
    for folder,item in zip(['scores','performances','catalogue'],[s,a,c]):put(OUT/folder/(k+'.json'),item)
    path=OUT/'parts';path.mkdir(exist_ok=True)
    xml=path/(k+'.musicxml')
    notation.engrave(s,xml,a)
    doc=ET.parse(xml);notation.mark_score(doc,a,False)
    doc.find('work/work-title').text=edition+' · The Well-Tempered clAIvier'
    doc.find('movement-title').text=a['title']
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    mid=path/(k+'.mid');notation.write_midi(mid,a,sig);notation.verify_midi(mid,a)
    import mido
    smf=mido.MidiFile(mid,charset="utf8")
    smf.tracks[0].name=a["title"]+" · "+edition
    smf.save(mid)
    notation.verify_midi(mid,a)
    if update or force:sound.make(k,'P',performance=a,folder=flac.parent)
    WEB.mkdir(exist_ok=True,parents=True)
    mp3=WEB/(k+'.mp3')
    if update or not mp3.exists() or mp3.stat().st_mtime<flac.stat().st_mtime:
        sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',flac,'-map_metadata','-1','-metadata','title='+a['title'],
         '-metadata','artist=OpenAI Codex for Sam','-metadata','album='+edition,'-c:a','libmp3lame','-b:a','192k',mp3],check=True)
    plates=OUT/'engraving';plates.mkdir(exist_ok=True)
    # Use the open-score engraver without movement-specific legacy markings.
    for folder in ('scores','performances'):
        shutil.copyfile(OUT/folder/(k+'.json'),OUT/folder/('W'+k+'.json'))
    folios.compile_one(OUT,plates,'W'+k)
if __name__=='__main__':
    for k in sys.argv[1:] or CODES:save(k)
