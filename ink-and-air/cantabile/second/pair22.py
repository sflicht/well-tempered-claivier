"""XXII • Tombeau. The song inside the mirror.

Durations count quavers. ~ joins to the previous note. Lower case means
the five flats in the signature of B-flat minor, capitals cancel a flat.
"""
from pathlib import Path
import copy, json, math, os, sys
from math import sin,pi

def repository():
    env=os.environ.get("CLAVIER_REPO")
    if env: return Path(env)
    return next(p for p in Path(__file__).resolve().parents if (p/'tools/render_music.py').exists())

PC={'a':(8,'aes'),'A':(9,'a'),'b':(10,'bes'),'B':(11,'b'),'c':(0,'c'),
    'x':(-1,'ces'),'d':(1,'des'),'D':(2,'d'),'e':(3,'ees'),'E':(4,'e'),
    'f':(5,'f'),'g':(6,'ges'),'G':(7,'g'),'s':(6,'fis')}

def put(seq,start,row,length):
    q=start
    for tok in (row if row!='-' else '').split():
        a,_,dur=tok.partition('/')
        d=float(dur or '1')*.5
        if a=='~':
            prev=seq[-1]
            assert prev['t']+prev['d']==q,(start,row,prev)
            prev['d']+=d
        elif a!='-':
            chrom,spell=PC[a[0]]
            n=12*(int(a[1])+1)+chrom
            seq.append(dict(t=q,d=d,p=n,spell=spell,v=58))
        q+=d
    assert q==start+length or row=='-',(start,row,q-start,length)

# A sarabande. Leave the second beat for the voice asking the question.
# The opening leap of a ninth narrows to a seventh in the D-flat song.
PRE="""
-/4 f4/2 | -/3 d4/3 | - f3/2 b3/3 | b2/6
b4/3 f4 - g5 | ~/2 -/2 b4/2 | ~/2 a3/2 b3/2 | b2/3 c3 d3/2
f5/2 e5 d5 c5/2 | a4/2 g4 b4 A4/2 | d4/2 b3/2 -/2 | d3/2 e3/2 f3 e3
b4/2 A4/2 c5 B4 | f4/3 g4 f4/2 | b3/2 c4/2 e4 D4 | d3/2 c3/2 A2 a2
c5/2 d5/3 c5 | f4/2 - d4 e4/2 | e4 c4 b3/3 a3 | A2/2 b2/4
b4/2 f5/3 e5 | d4/2 f4/2 b4/2 | f3/2 d4 c4/0.5 b3/0.5 d4/2 | b2/6
d5/3 c5/2 A4 | f4 e4/3 - e4 | f3/3 A3/2 f3 | A2/6
b4/2 c5/2 d5 e5 | d4/2 a4 g4 f4/2 | b3/2 e4/2 d4 c4 | a2/6
f5/3 e5/2 d5 | e4/2 G4/2 e4/2 | b3/2 d4 c4 b3/2 | G2/6
x5/2 b4/3 a4 | e4/2 b3 d4 e4/2 | g3/2 -/2 b3/2 | g2/6
g4/2 f4/3 e4 | d4/2 c4/4 | b3/2 A3/2 f3/2 | f2/6
d4/2 e4/2 - a4 | b3/3 c4/3 | d3/2 c3/2 a3/2 | b2/2 a2/2 g2/2
# The song. Let the seventh hover for two beats while the tenor replies.
d5/2 a4/2 g5/2 | f4/3 e4 d4/2 | a3/2 -/2 b3/2 | f2/2 c3/2 g2/2
~/2 f5/3 e5 | ~/2 f4/2 a4/2 | ~/2 d4 c4 b3 c4 | ~/2 a2/4
d5/2 e5/2 f5/2 | a4/2 g4/2 a4/2 | d4/2 b3/3 a3 | f2/2 g2/2 d3/2
~/2 e5/2 - a4 | a4/2 g4 f4 e4/2 | ~/2 -/2 c4/2 | a2/4 g2/2
d5/2 a4/2 b4/2 | f4/3 e4 d4/2 | a3/4 f3/2 | f2/2 c3/2 b2/2
c5/2 d5/3 e5 | e4/3 f4/2 g4 | g3/2 a3/4 | a2/6
f5/2 b4/3 a4 | d4/2 e4/2 d4/2 | a3/2 g3/2 a3/2 | f2/2 e3/2 f3/2
g4/2 f4/3 e4 | b3/2 d4/3 c4 | e3/2 a3/3 g3 | g2/2 a2/3 c3
# Withdraw the song's expected final D-flat into an inner line.
f4/2 b4/3 c5 | d4/2 f4/4 | b3/3 a3 f3/2 | b2/6
d5/2 f5/2 e5/2 | f4/2 b4/2 g4/2 | b3/2 a3/3 b3 | b2/2 d3/2 e3/2
d5/2 b5/3 a5 | b4/2 g5/2 f5 e5 | g3/3 a3 b3 c4 | g2/3 e3 d3 c3
g5/2 f5/2 e5 d5 | b4/3 a4 g4/2 | b3 g3 d4 c4 b3 g3 | e3/2 f3/2 g3 e3
c5/2 b4 A4 c5 B4 | A4/2 f4/2 e4 D4 | e4/2 d4/0.5 c4/0.5 A3 f3/2 | f3/2 d3 c3 A2 a2
c5/2 -/2 a5/2 | e4/2 - D5/3 | A3/2 B3/4 | f2/6
A5/2 G5/.5 f5/.5 E5/.5 D5/.5 c5/.5 b4/.5 A4/.5 G4/.5 | c5/2 -/4 | c4/3 A3/3 | f2/6
f4/2 e4/4 | -/2 d4 c4 b3 A3 | b3/2 g3/2 f3/2 | d3/2 e3/2 f2/2
d4/2 -/2 f4/2 | b3/3 c4 d4/2 | f3/2 d3 e3 f3/2 | b2/6
b4/3 f4 - g5 | ~/2 a3/2 b3/2 | f3/3 e3 d3/2 | b2/6
~/2 f5/3 e5 | d4/2 e4/2 A4/2 | b3/2 c4/4 | g2/3 f2/3
d5/2 c5/2 b4/2 | f4/3 e4 d4/2 | b3/2 - A3 b3/2 | b2/2 f2/2 b1/2
~/6 | ~/3 -/3 | ~/2 -/4 | ~/6
"""

def rows(manuscript):
    return [[x.strip() for x in line.split('|')]for line in manuscript.splitlines()
        if line.strip() and not line.lstrip().startswith('#')]

def pscore():
    vv=[dict(name=n,clef='treble' if i<2 else 'bass',events=[])for i,n in enumerate(('Soprano','Alto','Tenor','Bass'))]
    for j,row in enumerate(rows(PRE)):
        assert len(row)==4
        for v,part in zip(vv,row):put(v['events'],3*j,part,3)
    return vv

# Ornamented counterpoint in the outer leaves. The inherited subject,
# tonal answers and the fourfold signature at the crest stay in place.
# The running figure passes from alto to bass. Its last appearance is the
# tenor under the augmented subject. It comes back first on the other side.
LINES = {
 (15,4):'f2/6 c3/2',
 (33,1):'f5/4 e5/4',
 (33,0):'b5/3 A5 c6/3 B5',
 (17,2):'G4/4 f4/3 e4',
 (5,2):'c5/2 - a4 d5 c5 b4 a4',
 (6,2):'d5/3 e5 f5 e5 f5/2',
 (7,2):'G5/3 f5 ~/2 e5 c5',
 (8,2):'d5/3 c5 e5/4',
 (9,3):'G4/2 - d4 g4 f4 e4 d4',
 (10,3):'c4 d4 e4 c4 f4/2 b4/2',
 (11,2):'c5/4 b4/2 c5/2',
 (11,3):'A4/4 f4 g4 a4 f4',
 (12,3):'~/2 g4 f4 e4/2 D4/2',
 (13,2):'G4/2 - a4 ~/2 b4 a4',
 (13,3):'E4/3 d4 c4/2 d4 c4',
 (14,2):'f4 g4 f4 e4 E4/4',
 (14,3):'d4/4 c4/4',
 (15,2):'f4/2 G4/2 a4/4',
 (16,2):'f4/3 g4 b4/4',
 (17,3):'G3/3 c4/3 b3/2',
 (18,3):'G3 b3 c4 b3 E3/2 D3/2',
 (20,3):'f3/2 b3 a3 c4/4',
 (21,3):'d4/2 e4/2 f4/3 e4',
 (22,3):'d4/2 c4 a3 b3/4',
 (23,2):'a4/3 b4 a4/2 g4 f4',
 (24,2):'g4/3 a4 g4/2 f4/2',
 (25,1):'e5 d5 ~/2 c5/4',
 (25,3):'b3/2 a3 b3 g3 e3 g3 b3',
 (26,1):'c5/4 -/4',
 (27,1):'-/2 d5/2 g5/4',
 (27,3):'b3/4 e4 d4 g3 b3',
 (28,3):'d4/2 c4 a3 b3/4',
 (29,3):'A3/3 b3 f3/2 A3/2',
 (30,3):'d3/2 c3/2 -/4',
 (31,3):'A3/2 c4 b3 A3/2 G3/2',
 (32,3):'f3/2 a3 g3 f3/4',
}
# Two bars to come out of the B diminished seventh. Leave the extremely
# high D and the low B sounding until the inner C has nearly arrived.
OPEN = """
~/4 -/4 | ~/4 e5/4 | ~/4 c5/4 | ~/4 G3 c4 b3 G3 | ~/4 -/4 | ~/4 c3/4
- | e5/2 d5/2 c5/2 - a4 | -/2 g4/2 e4/4 | a3/2 b3/2 c4/2 a3/2 | - | a2/4 g2/4
"""
# The tune of the prelude, same sounding pulse. Each of these written
# quavers is now a crotchet. Six half-bars make one pair of triple bars.
SONG = """
f4/2 e4/2 d4/2 | a3/2 c4 a3 b3 g3 | d3/2 c3/2 b2/2
~/2 - a4/3 | b3 g3 a3 b3 c4/2 | ~/2 a2/4
f4/2 g4/2 a4/2 | d4/2 b3 c4 d4/2 | d3/2 g2/2 f2/2
a4/2 g4 f4 e4/2 | c4 e4 c4/2 -/2 | a2/4 g2/2
f4/3 e4 d4/2 | d4/2 c4/2 f3/2 | f2/2 c3/2 b2/2
e4/2 f4/3 g4 | a3 g3 a3/2 b3 c4 | a2/4 a3/2
a4/2 g4/2 d4/2 | d4/2 b3 g3 a3/2 | d3/2 e3/2 f3/2
e4/2 d4/3 c4 | b3 a3 ~/3 g3 | e3/2 a2/3 c3
"""
CLOSE = """
- | f4/4 b4/3 c5 | d4/4 f4/4 | d3 f3 b3 a3 f3/4 | - | b2/8
-/4 A5/2 c6/2 | d5/4 f5/2 g5/2 | f4/2 b4/2 c5/2 e5/2 | b3 a3 g3 f3/3 A3/2 | -/4 e3/4 | b2/4 A2 c3/3
"""
def manuscript():
    candidates=[repository()/f for f in ('cycle/22-b-flat-minor/fugue.json','22f.json')]
    candidates+=list(repository().glob('cycle/22-*/fugue.json'))
    return json.loads(next(p for p in candidates if p.exists()).read_text())

def fscore():
    src=manuscript()
    voices=src['voices']
    for i,v in enumerate(voices):
        original=v['events']
        line=v['events']=[]
        for j in range(1,35):
            q=(j-1)*4
            if (j,i) in LINES:
                put(line,q,LINES[j,i],4)
            else:
                for e in original:
                    if not q<=e['t']<q+4: continue
                    n={k:e[k]for k in ('t','d','p','spell','v')}
                    if n['t']+n['d']>136:n['d']=136-n['t']
                    if (j+1,i) in LINES and n['t']+n['d']>q+4:n['d']=q+4-n['t']
                    line.append(n)
        mirror=[dict(e,t=336-e['t']-e['d'])for e in reversed(line)]
        for j,row in enumerate(rows(OPEN)):put(line,136+4*j,row[i],4)
        if i in (1,2,3,5):
            for j,row in enumerate(rows(SONG)):
                if i==1:part=rows(PRE)[12+j][0]
                else:part=row[{2:0,3:1,5:2}[i]]
                notation=[]
                for e in part.split():
                    p,_,d=e.partition('/')
                    notation.append(p+'/'+str(2*float(d or 1)))
                put(line,144+j*6,' '.join(notation),6)
        for j,row in enumerate(rows(CLOSE)):put(line,192+4*j,row[i],4)
        line.extend(mirror)
    return voices

P_MARKS=[(0,'Sarabande'),(15,'Six steps down'),(36,'A song in D-flat'),
         (60,'The intercepted cadence'),(72,'The name'),(78,'The fall'),(84,'The bell again')]
F_MARKS=[(0,'Alto'),(16,'Tenor'),(32,'Bass'),(56,'Soprano'),(80,'Mezzo-soprano'),
         (104,'The sixth voice'),(128,'The name'),(144,'The song from the sarabande'),
         (192,'The intercepted cadence'),(200,'In reverse'),(232,'Silence'),
         (240,'Farewell in D-flat'),(264,'Soprano'),(288,'Bass'),(304,'Tenor'),(320,'Alto alone')]
# The sarabande's quarter and the fugue's half have the same weight.
# There is one pulse for the entire central song in both settings.
P_TEMPO=[(0,49),(3,51),(9,51),(15,50),(27,50),(34,49),(35.5,50),(60,50),
         (66,52),(75,51),(77.5,48),(78,50),(89,50),(93,48),(95,45),(99,44)]
F_TEMPO=[(0,98),(8,100),(32,100),(56,102),(80,102),(96,100),(102,98),(104,100),
         (124,102),(131,100),(134,96),(140,100),(192,100),(200,102),(216,102),
         (232,99),(236,100),(272,101),(304,100),(320,99),(328,98),(332,92),(336,90)]

# Balance of the four registers, bar by bar. Silence in a line may be
# followed by a different dynamic when the voice slips in again.
P_TOUCH=[
 (51,47,48,53),(58,44,46,47),(63,49,48,52),(59,48,48,49),
 (53,45,52,49),(59,47,47,56),(58,48,50,56),(61,49,48,55),
 (63,49,51,55),(58,46,45,53),(56,45,47,51),(50,45,46,49),
 (59,46,44,46),(57,46,48,46),(56,49,47,49),(54,52,45,49),
 (55,49,46,47),(60,51,48,49),(63,52,47,52),(58,50,49,53),
 (52,55,49,52),(62,54,51,55),(67,55,52,56),(64,54,54,57),
 (66,56,55,60),(63,60,58,58),(68,50,51,50),(58,53,45,52),
 (48,48,47,49),(52,42,45,44),(55,44,44,46),(47,42,39,44),(40,39,39,39)]
# In the retrograde let the former accompanist lead. Mark the octave reply
# on the way out and give the first two notes of each farewell a little time.
F_TOUCH=[
 (0,[0,0,58,0,0,0]),(16,[0,0,50,58,0,0]),(32,[0,0,48,51,59,0]),
 (48,[0,0,54,49,50,0]),(56,[62,0,50,48,50,0]),
 (72,[54,0,58,52,53,0]),(76,[59,0,51,50,52,0]),
 (80,[0,62,50,48,51,0]),(92,[0,59,51,56,51,0]),
 (96,[0,54,50,54,54,0]),(104,[0,46,60,46,0,57]),
 (112,[0,52,61,50,0,58]),(120,[60,57,54,52,0,62]),
 (128,[68,54,56,54,50,64]),(134,[64,53,57,52,49,59]),
 (138,[0,50,47,45,0,47]),(144,[0,58,44,45,0,46]),
 (156,[0,56,47,50,0,49]),(168,[0,58,47,50,0,49]),
 (180,[0,62,50,48,0,51]),(192,[64,57,52,52,50,55]),
 (196,[62,60,55,54,53,60]),(200,[68,57,56,54,52,63]),
 (208,[61,53,56,53,0,65]),(216,[0,50,56,51,0,60]),
 (224,[0,47,54,46,0,57]),(234,[0,57,50,54,49,0]),
 (240,[0,59,49,54,52,0]),(252,[0,55,48,56,49,0]),
 (256,[58,0,52,52,48,0]),(264,[61,0,52,51,50,0]),
 (280,[0,0,52,51,48,0]),(288,[0,0,48,48,57,0]),
 (304,[0,0,50,53,0,0]),(316,[0,0,51,48,0,0]),
 (320,[0,0,49,0,0,0]),(332,[0,0,44,0,0,0])]

def check_arch(vv,pv):
    # Compare clipped notes at the seam, including notes held into the song.
    for w in vv:
        seq=w['events']
        front=[(e['t'],min(e['t']+e['d'],136),e['p'])for e in seq if e['t']<136]
        back=[(336-e['t']-e['d'],336-max(200,e['t']),e['p'])for e in seq[::-1]if e['t']+e['d']>200]
        assert front==back,w['name']
    first=[(e['t']-36,e['d'],e['p'])for e in pv[0]['events'] if 36<=e['t']<60]
    again=[((e['t']-144)/2,e['d']/2,e['p'])for e in vv[1]['events'] if 144<=e['t']<192]
    assert first==again
    assert len(P_TOUCH)==len(rows(PRE))==33

def score(f,voices):
    if f:
        entries=manuscript()['subject_entries']
        for e in entries:
            if e['t']>=136:e['t']+=64
        entries.append(dict(voice=1,t=144,label='Sarabande'))
        entries.sort(key=lambda e:e['t'])
        mtl='Fugue XXII in B-flat minor · Ma fin est mon commencement'
        name='Fugue'
        pulse='Grave, alla breve'
        credit='After Sam and Claude. Subject after J. S. Bach, BWV 867. Motto after Machaut.'
        tempo=F_TEMPO
        marks=F_MARKS
    else:
        entries=[dict(voice=0,t=q,label=title)for q,title in
                 [(3,'After BWV 867'),(36,'Song'),(69,'The descent'),(87,'Return')]]
        mtl='Prelude XXII in B-flat minor · Sarabande en tombeau'
        name='Prelude'
        pulse='Grave, très mesuré'
        credit='After Sam and Claude, with the opening leap of BWV 867 and the falling scale after Froberger.'
        tempo=P_TEMPO
        marks=P_MARKS
    m=dict(title='The Well-Tempered clAIvier',subtitle=mtl,key='Bb',mode='minor',
           movement_number=22,piece_type=name.lower(),composer=credit,
           meter=[2,2] if f else [3,4],bpm=tempo[0][1],tempo_text=pulse,
           tempo_map=[[t,b,'ramp']for t,b in tempo],markers=[dict(t=t,label=l)for t,l in marks])
    return dict(metadata=m,voices=voices,subject_entries=entries)

def dampers(f):
    pedal=[]
    for j in range(84 if f else 33):
        if f:
            q=4*j
            changes=[0,2]
            depth=.67
            if j in (0,4,14,26,34,48,57,69,79,83):
                changes=[0]
                depth=.84
            if j in (3,11,17,23,32,51,60,66,72,80):changes=[0,1,2,3]
            if j in (25,58):changes=[]
            if 36<=j<48:depth=.81
            if j==34:changes=[0,2]
            end=q+4
        else:
            q=3*j
            changes=[0,1,2]
            depth=.78
            if j in (0,26,28,29,32):changes=[0];depth=.92
            if j in (5,6,8,9,10,13,17,22,25):changes=[0,1]
            if j==30:changes=[0,1.5]
            if j==26:changes=[0,1,2];depth=.52
            end=q+3
        for a,b in zip(changes,changes[1:]+[end-q]):
            pedal.append([q+a+.02,q+b-.075,depth])
    return pedal

def perform(f,s):
    from render_music import tempo_points,seconds_at
    pts=tempo_points(s['metadata'])
    def t(q):
        # Slight weight on the sarabande's second beat.
        return seconds_at(q,pts)+(.005*sin(pi*q/2) if f else -.012*sin(2*pi*q/3))
    notes=[]
    for i,w in enumerate(s['voices']):
        seq=w['events']
        for j,e in enumerate(seq):
            q=e['t'];d=e['d'];p=e['p']
            if j:assert seq[j-1]['t']+seq[j-1]['d']<=q
            if f:
                base=next(row[i]for pos,row in reversed(F_TOUCH) if q>=pos)
                if not base:base=46
                wt=1 if q%4==0 else 0 if q%2==0 else -2 if q%1==0 else -4
                offset=([.006,.007,.004,-.002,-.007,-.009][i])
                if i==2 and q in (7,111,224,328):wt+=4
                if i==1 and q in (148,160,180):wt+=3
                if i==1 and q==138:wt-=4
                if i==0 and q in (63,128,204):wt+=2
                if i==0 and q in (129.5,131.5,204,206):wt-=3
                if i==5 and q in (118,218):wt+=4
                if i==2 and q==332:wt-=4
                gate=.957 if d<=.5 else .987
                if d>=2:gate=.981
                if q+d in (16,48,56,80,102,232,256,280,288,320):gate=.919
                if q+d in (136,138,200):gate=.998
                accent=any(k['voice']==i and k['t']<=q<k['t']+
                           (32 if i==5 else 48 if k['t']==144 else 16)for k in s['subject_entries'])
            else:
                base=P_TOUCH[int(q//3)][i]
                wt=2.5 if q%3==1 else -.5 if q%3==0 else -1 if q%1==0 else -3
                offset=[.008,.004,-.003,-.009][i]
                if i==0 and q in (5.5,12,27,38,50,67,78,89.5):wt+=4
                if i==0 and q in (39,42,71,90):wt-=1
                if i==0 and 79<=q<81:wt-=3*(q-78)
                if i==1 and q in (60,61,75.5):wt+=3
                if i==3 and 15<=q<32.5:wt+=2
                if q in (68,75,95):offset+=(1.5-i)*.006
                gate=.952 if d<.5 else .985
                if q+d in (15,35.5,47.5,60,84):gate=.925
                if q+d==99:gate=.975
                accent=(i==0 and (3<=q<12 or 36<=q<60 or 87<=q<93))or(i==3 and 15<=q<33)
            lead=1.7*sin(.71*q+.52*i)+1.1*sin(.29*q-.62*i)
            if d>=2:wt+=1.3
            if j and p-seq[j-1]['p']>=5:wt+=1.5
            if p>=81:wt-=1
            v=round(base+wt+lead)
            if j+1<len(seq) and q+d<seq[j+1]['t']:gate=min(.952,gate)
            if accent and d>=.5 and j+1<len(seq) and q+d==seq[j+1]['t']:gate=max(gate,.996)
            e['gate']=gate;e['v']=v
            onset=max(0,t(q)+offset+.004*sin(q*1.2+i))
            off=onset+gate*(t(q+d)-t(q))
            pan=(.5-i/(len(s['voices'])-1))*.44
            notes.append([round(onset,6),round(off,6),p,v,0,0,1,pan,0,i,q,int(accent),d])
    end=336 if f else 99
    return dict(p='22f' if f else '22p',edition='cantabile',scoreTime=t(end),seconds=t(end)+3.7,
                ring=[56,128] if f else [38,44,89.5],room=[.235,2.67,-.1],
                meter=4 if f else 3,notes=sorted(notes),voices=[w['name']for w in s['voices']],
                end=end,pedal=dampers(f),clock=[round(t(x/2),6)for x in range(end*2+1)],
                entries=s['subject_entries'],cues=F_MARKS if f else P_MARKS,changes=[],
                title=s['metadata']['subtitle'],composer=s['metadata']['composer'])

def build():
    if not any((Path(p)/'render_music.py').is_file() for p in sys.path):
        sys.path.insert(0,str(repository()/'tools'))
    pv=pscore()
    fv=fscore()
    check_arch(fv,pv)
    out={}
    for f,v in enumerate((pv,fv)):
        s=score(f,v)
        a=perform(f,s)
        out[a['p']]=s,a
    return out
