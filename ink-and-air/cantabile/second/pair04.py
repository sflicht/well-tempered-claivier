"""IV, C-sharp minor. An open cadence.

The two scores use the same shorthand. Lower-case letters mean the
diatonic notes of C-sharp minor. B, E, A and F sharpen B, E, A and F-sharp,
respectively. D is D-natural. / counts eighths. A tie starts with ~.
The opening twelve bars of the Prelude and six of the Fugue are taken
directly from Sam and Claude's scores. Both works borrow the cross
subject of Bach's first book, BWV 849.
"""
from pathlib import Path
from math import pi, sin
import json
from performance import src
from render_music import seconds_at,tempo_points

# The Prelude. A third line is gradually heard in the rolling left hand.
# The wide bow in the treble is held still while the low music climbs.
prelude="""
# 13. A sequence beginning in E. The little turn goes under the tune.
g5/3 f5 e5/2 | - | e3 b3/0.5 c4/0.5 b3 a3 g3 f3
f5/3 e5 d5/2 | - | b2 f3/0.5 g3/0.5 f3 a3 f3 b2
e5 c5/0.5 d5/0.5 e5 a5/2 g5 | - | c3 e3 a3 e3 c3 b2
f5/2 d5 B4/0.5 c5/0.5 d5 f5 | - | d3/2 f3/2 B2/2
# 17. Crux in the middle. Keep the moving voice soft underneath.
e5/2 c5 b4 a4/2 | c4/6 | c3 g3/0.5 a3/0.5 g3 e3 a2 e3
g4/2 f4 g4/2 c5 | B3/3 e4/3 | g2 d3 f3 c3 g3/0.5 f3/0.5 e3
b4/3 a4 g4/0.5 a4/0.5 b4 | d4/6 | g2 b2/0.5 c3/0.5 d3/2 g3 f3
a4/2 g4 f4 e4/2 | c4/6 | f3 a3 f3 d3 c3 b2
# 21. The falling fourth becomes a question in the bass.
-/3 f5 d5/0.5 e5/0.5 f5 | e4/3 d4 a3/2 | g3 e3/0.5 d3/0.5 b2 f3/3
a5/2 f5 d5 B4 c5 | c4/2 a3 d4/3 | f2 c3/0.5 b2/0.5 a2 g2/3
e5/0.5 d5/0.5 c5/0.5 b4/0.5 a4/0.5 g4/0.5 f4/0.5 e4/0.5 d4 e4/0.5 f4/0.5 | -/2 c4/2 B3/2 | c3/2 f2/2 B2/2
g4/2 B4 d5 f5/1.5 a5/0.5 | - | g2/0.5 B2/0.5 d3/0.5 f3/0.5 g3/0.5 f3/0.5 d3/0.5 B2/0.5 g2/2
# 25. The beginning, in the other hand.
g5/0.5 e5/0.5 c5/0.5 e5/0.5 g5/0.5 e5/0.5 c5/0.5 e5/0.5 f5/0.5 d5/0.5 B4/0.5 d5/0.5 | - | e3 c3/0.5 d3/0.5 e3 g3/1.5 f3/0.5 e3/0.5 d3/0.5
e5/0.5 c5/0.5 g4/0.5 c5/0.5 a4/0.5 f4/0.5 c5/0.5 a4/0.5 d5/2 | - | c3/3 f3 B2/2
e5 c5/0.5 d5/0.5 e5 g5/1.5 f5/0.5 e5/0.5 d5/0.5 | - | c3/0.5 g3/0.5 e4/0.5 g3/0.5 a2/0.5 e3/0.5 c4/0.5 e3/0.5 b2/0.5 f3/0.5 b3/0.5 f3/0.5
c5/2 e5 a5/1.5 g5/0.5 f5/0.5 e5/0.5 | - | a2/0.5 e3/0.5 c4/0.5 e3/0.5 g2/0.5 e3/0.5 b3/0.5 e3/0.5 f2/0.5 c3/0.5 a3/0.5 c3/0.5
# 29. From the little D natural, push up for six bars.
D5/2 a4 f4 D5 f5 | - | f2/0.5 a2/0.5 D3/0.5 f3/0.5 a3/0.5 f3/0.5 D3/0.5 a2/0.5 f2 D3
E5/2 c5 E5 g5 b5 | - | c3/0.5 E3/0.5 g3/0.5 b3/0.5 c4/0.5 b3/0.5 g3/0.5 E3/0.5 c3 g3
a5/3 g5 f5/2 | c5/4 d5/2 | f2 c3/0.5 d3/0.5 c3 e3 b2 a2
g5/3 f5 e5/2 | b4/4 c5/2 | e3 b3/0.5 c4/0.5 b3 g3 a3 g3
f5 d5/0.5 e5/0.5 f5 a5/1.5 g5/0.5 f5/0.5 e5/0.5 | a4/3 c5/3 | d3/2 f3/2 d3/2
d5/2 f5 g5 a5 B5 | B4/2 d5/2 f5/2 | g2/0.5 B2/0.5 d3/0.5 f3/0.5 d3/0.5 B2/0.5 g2/0.5 B2/0.5 d3/0.5 f3/0.5 g3/0.5 f3/0.5
# 35. The apex holds. The quick pulses drain away into an open cadence.
c6/6 | e5/2 c5/2 a4/2 | a2/2 e3/2 f3/2
B5/3 e6/3 | g4/2 f4 e4/2 g4 | d3/2 g2 c3 g3 e3
d6/6 | f4/2 a4/2 g4/2 | f2 a2 c3 d3 g2/2
c6/2 -/4 | e4/2 -/4 | a2/2 -/4
c5/3 B4/3 | e4/2 d4/4 | g2/6
e5/3 d5/3 | c4/2 e4 B3/3 | c3/3 g2/3
~/2 -/4 | g4/4 -/2 | ~/4 -/2
"""

fugue="""
# 7. The fourth entrance is heard through the tenor rather than far below.
d5/2 f5/2 e5/2 | b4/2 a4/2 g4/2 | f4/3 e4/0.5 d4/0.5 e4/0.5 d4/0.5 e4/0.5 f4/0.5 | d4 b3/0.5 A3/0.5 f3 c4/3 | -
e5/3 f5 d5/2 | c5/3 d5 A4 b4 | g4/2 e4 d4/3 | e4/2 c4 A3 F3 g3 | -
b4/2 a4 g4 f4/2 | g4/2 f4 e4 d4/2 | d4/2 c4/2 b3/2 | g3/2 a3/2 b2/2 | -
g4/2 b4 d5 c5/2 | e4/2 f4/4 | b3/3 -/3 | -/3 a3/0.5 g3/0.5 a3/2 | g3 e3/0.5 d3/0.5 b2 f3/3
a4/2 c5 B4 g4/2 | f4/2 a4 f4 d4 e4 | c4/3 a3 g3/2 | -/4 f3 e3 | a3/2 f3 d3 B2 c3
g4 b4/0.5 c5/0.5 e5 c5 b4 f5 | e4 g4 a4/2 d4/2 | c4/2 -/2 a3/2 | g3/2 c3/2 f3/2 | c3/2 a2/2 b2/2
# 13. E major. The first three voices begin to turn back.
g5/3 f5/0.5 e5/0.5 d5/0.5 c5/0.5 b4/0.5 c5/0.5 | b4 g4/0.5 f4/0.5 d4 a4/3 | g3/2 -/2 f3/2 | - | e3/2 b2/2 c3/2
e5/3 d5 f5 g5 | c5/2 a4 f4 d4 e4 | c4/3 a3/2 g3 | - | a2/2 f2/2 b2 e3
g5 e5/0.5 d5/0.5 b4 e5/3 | g4/3 c5 a4/0.5 g4/0.5 e4 | b3/0.5 g3/0.5 a3/0.5 b3/0.5 c4/0.5 d4/0.5 e4 c4/2 | - | e3/3 a2/3
f5 d5/0.5 c5/0.5 a4 f5/3 | a4/2 f4 d5 B4/0.5 A4/0.5 g4 | f3/0.5 e3/0.5 f3/0.5 a3/0.5 B3/0.5 c4/0.5 d4/3 | - | d3/3 g2/3
# 17. The inner C-sharp enters. The moving voice takes the long way down.
e5/4 c5/0.5 b4/0.5 a4/0.5 b4/0.5 | - | c4/6 | - | e3/2 c3/2 a2/2
f5/3 e5/0.5 d5/0.5 c5 g4 | - | B3/3 e4/3 | - | g2/2 d3 c3/3
a4/2 c5 B4 g4 B4 | - | d4/6 | - | f2/3 g2/3
c5/3 b4 a4 g4 | e4/2 c4 d4 e4/2 | c4/2 a3 f3 e3/2 | - | a2/3 b2 c3/2
# 21. The two inner voices sing a bar apart. Bass holds back the fourth.
b4/2 d5/3 c5 | g4/6 | d4/2 b3/2 d4/2 | g3/2 f3/2 g3/2 | -
A4/2 c5 d5/2 g5 | F4/3 b4/3 | d4/2 A3 b3/2 d4 | - | d3/3 g2/3
f5/3 e5 d5 c5 | A4/6 | d4/3 c4 F4/2 | - | d3/2 c3/2 d3/2
b4/3 c5 d5 b4 | g4/2 f4/4 | d4/2 c4/2 b3/2 | - | g2/2 a2/2 b2/2
g4/2 -/4 | e4/2 c4/2 d4 e4 | b3/2 a3/3 g3 | - | e3/2 a2/2 f2 e2
# 26. F-sharp minor, with the cross diminished in the ground.
-/3 b4 e5/2 | a4/2 g4/3 f4 | c4 a3/0.5 g3/0.5 e3 b3/3 | - | f2/2 e2/4
D5/3 c5 b4 a4 | f4/3 E4/2 - | D4/2 b3 g3 E3 f3 | - | b2/2 g2/2 c3 f2
c5 f5/0.5 E5/0.5 c5 f5 e5 b4 | a4/2 g4 f4 g4/2 | f3/2 c4/2 b3/2 | - | f2/2 E2 a2 g2/2
d5 g5/0.5 F5/0.5 d5 g5 f5 c5 | b4/2 A4 g4 A4/2 | g3/2 d4/2 c4/2 | - | g2/2 F2 b2 A2/2
b4/2 c5/2 e5/2 | -/4 A4 f4/0.5 e4/0.5 | d4/2 A3/2 g3/2 | d3 b2/0.5 A2/0.5 f2 c3/3 | -
e5/2 g5/2 d5/2 | c4 g4/3 b4/2 | ~/3 c4 d4/2 | e3/2 c3 A2 F2 g2 | -
# 32. The Prelude engulfs the voices, then falls away mid-phrase.
e5 c5/0.5 d5/0.5 e5 g5/1.5 f5/0.5 e5/0.5 d5/0.5 | g4/2 e4/2 f4/2 | c4/4 -/2 | - | c3/4 b2/2
c5/2 b4/1.5 a4/0.5 g4 f4 | e4/2 c4/2 -/2 | - | - | e3 c3/0.5 d3/0.5 e3 f3/2 a2
g4/2 b4 e5 g5/2 | e4/4 d4/2 | b3/2 -/4 | - | e3/0.5 b2/0.5 g2/0.5 b2/0.5 e3/0.5 g3/0.5 b3/0.5 g3/0.5 d3/0.5 f3/0.5 b3/0.5 f3/0.5
f5/2 e5 d5 B4/2 | a4/2 f4/2 ~/2 | c4/2 -/4 | - | a2/0.5 e3/0.5 a3/0.5 e3/0.5 f2/0.5 c3/0.5 a3/0.5 c3/0.5 g2/2
# 36. A low C-sharp. For the first time the cross takes seven bars.
- | - | - | - | c2/6
-/3 g5 e5/0.5 d5/0.5 b4 | e5/3 d5/0.5 b4/0.5 c5/0.5 b4/0.5 a4/0.5 b4/0.5 | g4 e4/0.5 d4/0.5 b3 f4/3 | - | ~/6
f5/3 a5/2 f5 | d5/2 a4 B4 d5/2 | a4/2 f4 d4 B3 d4 | - | B1/6
e5/2 g5/0.5 f5/0.5 e5/0.5 d5/0.5 e5/2 | g4/3 a4 c5/2 | b3/2 e4/2 -/2 | g3 e3/0.5 d3/0.5 b2 f3/3 | e2/6
f5/3 a5/2 f5 | b4/2 a4/2 f4/2 | d4/3 c4/0.5 b3/0.5 a3/2 | a3/2 f3 d3 B2/2 | d2/6
d5 B4/0.5 c5/0.5 d5 f5 g5 B5 | f4/3 d4 f4/2 | a3/2 B3/2 d4/2 | f3/2 g3/4 | ~/6
c6/4 b5/2 | e5/2 c5/3 b4 | g4/3 e4 g4/2 | c3/2 e3/2 E3/2 | c2/6
# 43. Where the soprano might rise further, let it break off.
a5/1.5 g5/0.5 f5 a5/1.5 g5/0.5 f5 | c5/3 D5/2 c5 | a4/4 f4/2 | f3/2 -/4 | f2/6
e5/2 d5/2 -/2 | c5/2 B4/2 -/2 | g4/2 f4/2 -/2 | c4/2 g3/2 -/2 | g2/4 -/2
# 45. The high voice alone, still answering the bass.
c5/6 | - | - | - | -
B4/3 e5/3 | f4/3 g4/3 | - | - | -
d5/6 | a4/2 f4/2 g4/2 | f4/2 d4/3 B3 | - | f3/2 a2/2 g2/2
c5/4 -/2 | a4/2 e4/2 -/2 | e4/2 c4 b3 a3/2 | -/2 f3/2 -/2 | a2/2 c3/2 f2/2
# 49. The four notes have reached the middle voice again.
g4 e4/0.5 d4/0.5 e4 f4/3 | c4/3 B3/3 | g3/3 f3/3 | - | g2/6
g4/3 f4/3 | e4/3 d4/3 | c4/3 B3/3 | - | c3/3 g2/3
e4/6 | c4/6 | g3/6 | e3/6 | c2/6
"""
pc={'c':(1,'cis'),'d':(3,'dis'),'e':(4,'e'),'f':(6,'fis'),'g':(8,'gis'),'a':(9,'a'),'b':(11,'b'),
    'B':(12,'bis'),'E':(5,'eis'),'A':(10,'ais'),'F':(7,'fisis'),'D':(2,'d')}
def q(m):return 3*(m-1)
def manuscript(is_fugue):
    key='04f' if is_fugue else '04p'
    source=json.loads(src(key).read_text())
    names=['Soprano','Alto','Tenor','Baritone','Bass'] if is_fugue else ['Treble','Inside','Bass']
    pieces,bar=(fugue,7) if is_fugue else (prelude,13)
    voices=[]
    for i,v in enumerate(source['voices']):
        seq=[]
        for n in v['events']:
            if n['t']<q(bar):
                seq.append({k:n[k]for k in ('t','d','p','spell','v')})
                seq[-1]['d']=min(n['d'],q(bar)-n['t'])
        voices.append(dict(name=names[i],clef=v['clef'],events=seq))
    for raw in pieces.strip().splitlines():
        if raw.strip().startswith('#') or not raw.strip():continue
        cols=raw.split('|')
        assert len(cols)==len(voices),(bar,raw)
        for i,col in enumerate(cols):
            seq=voices[i]['events']
            at=q(bar)
            for cell in col.strip().split():
                if col.strip()=='-':cell='-/6'
                tok,_,d=cell.partition('/')
                length=.5*float(d or 1)
                if tok=='~':
                    assert seq and seq[-1]['t']+seq[-1]['d']==at,(bar,i,col)
                    seq[-1]['d']+=length
                elif tok!='-':
                    x,spell=pc[tok[0]]
                    seq.append(dict(t=at,d=length,p=x+12*(1+int(tok[1])),spell=spell,v=60))
                at+=length
            assert at==q(bar+1),(bar,i,col,at-q(bar))
        bar+=1
    return key,voices,q(bar)

# Bar, voice, length in quarter notes, label.
p_heads=[(1,0,6,'The spring'),(5,2,3,'Left hand'),(9,0,3,'In E'),(17,1,9,'Crux'),(21,2,3,'The question'),
         (25,2,3,'Return below'),(27,0,3,'Return above'),(35,0,9,'The high cross'),(39,0,6,'The half cadence')]
f_heads=[(1,0,6,'Subject'),(3,1,6,'Answer'),(5,2,6,'Subject'),(7,3,6,'Answer'),(10,4,6,'Subject'),
         (13,1,6,'In E'),(17,2,9,'Crux'),(21,1,9,'Crux in G-sharp'),(26,2,6,'In F-sharp'),
         (28,4,6,'Cross in diminution'),(30,3,6,'Answer'),(32,0,3,'From the Prelude'),(33,4,3,'Echoing it'),
         (36,4,21,'Cross in augmentation'),(37,2,6,'Subject'),(39,3,6,'Subject'),(45,0,9,'The last call'),(49,1,6,'Cross in the alto')]
p_cues=[(1,'The spring'),(9,'E major'),(17,'The hidden voice'),(21,'A question'),(25,'Return below'),(29,'D natural'),(35,'At the height'),(39,'Left open')]
f_cues=[(1,'The question'),(10,'The fifth voice'),(13,'E major'),(17,'Cross in the tenor'),(21,'The reply'),(26,'F-sharp minor'),
        (32,'The Prelude returns'),(36,'One note'),(37,'Voices closing in'),(42,'The high C-sharp'),(45,'Without the bass'),(49,'In the middle again')]

# One dynamic per bar. The lines share this pulse but articulate independently.
pl=[62,60,61,58,56,57,60,62,64,59,60,55,58,58,62,65,56,58,60,55,58,62,66,65,60,58,63,64,64,66,65,66,68,68,69,61,57,52,48,46,41]
fl=[58,59,58,56,58,58,60,56,54,59,59,60,59,57,60,60,52,53,55,51,54,55,56,56,51,57,57,60,61,62,60,59,60,62,58,46,57,60,64,65,65,69,62,57,53,50,54,50,49,46,42]
def one(f):
    key,voices,end=manuscript(f)
    if f:
        pace=[(1,73),(9,74),(13,75),(17,72),(25,73),(34,76),(36,71),(38,73),(42,72),(45,69),(49,70),(51,63)]
        cues,heads,levels=f_cues,f_heads,fl
        text='Moderato, una voce'
        title='Fugue IV in C-sharp minor · Crux'
    else:
        pace=[(1,102),(9,104),(17,100),(25,103),(34,105),(35,101),(38,98),(41,91)]
        cues,heads,levels=p_cues,p_heads,pl
        text='Allegro inquieto'
        title='Prelude IV in C-sharp minor · An open cadence'
    assert len(levels)*3==end
    marks=[[q(m),label]for m,label in cues]
    entries=[dict(voice=i,t=q(m),label=label)for m,i,d,label in heads]
    if f:entries.append(dict(voice=0,t=q(37)+1.5,label='Stretto'))
    credit='After Sam and Claude, IV. Cross subject from J. S. Bach, BWV 849.'
    meta=dict(title='The Well-Tempered clAIvier',subtitle=title,composer=credit,key='C#',mode='minor',
         meter=[3,4],bpm=pace[0][1],tempo_text=text,tempo_map=[[q(m),z,'ramp']for m,z in pace],
         markers=[dict(t=t,label=s)for t,s in marks])
    score=dict(metadata=meta,voices=voices,subject_entries=entries)
    pts=tempo_points(meta)
    def time(a):return seconds_at(a,pts)
    notes=[]
    for i,v in enumerate(voices):
        seq=v['events']
        for j,n in enumerate(seq):
            p,t,d=n['p'],n['t'],n['d']
            b=int(t//3)+1
            active=any(i==k and q(m)<=t<q(m)+span for m,k,span,label in heads)
            if f and i==0 and q(37)+1.5<=t<q(39)+1.5:active=True
            dyn=levels[b-1]
            strength=4 if active else 0
            if f:
                strength+=[1,-3,-3,-4,-3][i]
                if b>=36 and i==4:strength-=2
                if i==0 and b==42:strength+=2
                if b==36 and i==4:strength+=4
                if i==2 and 17<=b<=20:strength+=4
                if b==10 and i==4:strength+=3
                if b==11 and i==4:strength-=3
                if i==1 and b>=49:strength+=2
            else:
                strength+=[2,-2,-5][i]
                if i==2 and (b in [5,6,10,21,25,26] or (b>=35 and t%1==0)):strength+=4
                if i==1 and 17<=b<=20:strength+=6
                if b==35 and i==0:strength+=1
            strength+=2.1*sin(t*pi/3+.71*i)+sin(t*.36-.43*i)
            strength+=2.1 if t%3==0 else (-2 if t%1 else 0)
            if d>=1.5:strength+=1.8
            if d==.25:strength-=2.3
            if j and p>seq[j-1]['p']+4:strength+=1.8
            vel=round(dyn+strength)
            lag=.004*sin(2.5*t+i)+.0025*(1-i)
            if d>=1.5 and i==0:lag+=.012
            start=max(0,time(t)+lag)
            gate=.98 if f else .936
            if d<.5:gate=.89
            if d>=1:gate=.996
            if j+1==len(seq) or seq[j+1]['t']>t+d:gate=.94
            if b in ([16,35,44] if f else [16,24,38]):gate*=.93
            n.update(v=vel,gate=gate)
            notes.append([round(start,6),round(start+gate*(time(t+d)-time(t)),6),p,vel,0,0,1,.16-.32*i/(len(voices)-1),0,i,t,int(active),d])
    pedal=[]
    for b in range(1,len(levels)+1):
        if f:
            if b in (10,11,16,35,44):continue
            cuts=[0,1,2] if b<36 else [0,1.5]
            depth=.48 if b<36 else .71
        else:
            if b not in (1,3,9,13,14,17,18,19,20,27,29,30,31,32,33,34) and b<35:continue
            cuts=[0,1,2]
            depth=.42 if b<35 else .71
        if b in ([36,45,51] if f else [39,41]):cuts=[0];depth=.92
        for a,z in zip(cuts,cuts[1:]+[3]):pedal.append([q(b)+a+.015,q(b)+z-.028,depth])
    clock=[round(time(j/2),6)for j in range(end*2+1)]
    perf=dict(p=key,edition='cantabile',scoreTime=clock[-1],seconds=clock[-1]+(4.3 if f else 2.2),
        room=[.225 if f else .184,2.38,-.10],meter=3,notes=sorted(notes),voices=[v['name'] for v in voices],
        end=end,pedal=pedal,clock=clock,entries=entries,cues=marks,changes=[],title=title,composer=credit)
    return key,(score,perf)

def build():
    return dict(one(f)for f in (False,True))
