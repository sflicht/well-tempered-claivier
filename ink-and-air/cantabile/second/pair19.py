"""XIX • Le maître à danser and Ballo a quattro.

New prelude on the slow version of the bourrée, taking four steps into the
fugue. The fugue keeps the original four simultaneous metres and the
quotation from BWV 806. The middle couples and the last bows have new music.

In the manuscript, unmarked notes are quavers, /0.5 means a semiquaver.
A leading ~ lengthens the preceding note. The gigue divides each pulse
into three, and only that part has three quavers to a pulse.
"""
import json
from pathlib import Path
from math import sin,pi
from render_music import tempo_points,seconds_at

def parse(q,text,part,beats,unit=2):
    start=q
    for c in text.split():
        token,_,span=c.partition('/')
        d=float(span or '1')/unit
        if token=='~':
            assert abs(part[-1]['t']+part[-1]['d']-q)<1e-6
            part[-1]['d']+=d
        elif token!='-':
            k=token[0]
            p=12*(1+int(token[-1]))+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[k]
            alt=token[1:-1]
            p+=dict({'#':1,'b':-1,'':0})[alt]
            name=k+{'#':'is','b':'es','':''}[alt]
            part.append(dict(t=q,d=d,p=p,spell=name,v=60))
        q+=d
    assert abs(q-start-beats)<1e-6,(text,start,q-start,beats)

# First the dance teacher shows one step. The second beat comes late.
# The little gap will sound even when somebody else fills it.
P=[
# 1
('-/4 e4/2', '', 'a2/2 - e3 c#3 b2'),
('a4/3 g#4 b4 a4', 'c#4/2 - b3 d4/2', 'a2/2 e3/2 g#2 e3'),
('c#5/2 - b4 a4 g#4', 'e4/3 d4 c#4/2', 'a2/2 e3/2 f#3/2'),
('f#4/3 e4 g#4 f#4', 'd4/2 - g#3 d4/2', 'd3/2 c#3/2 b2/2'),
('e4/2 - d4 c#4 b3', 'g#3/3 f#3 g#3/2', 'c#3/2 d3/2 e2 g#2'),
# 6. A different voice picks it up.
('e4/2 f#4 g#4 a4 b4', 'c#4/2 d4/3 b3', 'a2/2 d3/2 f#3 g#3'),
('c#5/2 e5/3 b4', 'e4/2 - e4 f#4 d4', 'a2/2 a3/3 g#3'),
('c#5/2 f#5/2 e5/2', 'a4/2 b4/2 c#5/2', 'f#3/2 d#3/2 e3/2'),
('d#5/0.5 e5/0.5 d#5/0.5 c#5/0.5 d#5/2 e5/2','b4/2 a4/2 g#4/2',  'b2/4 e3/2'),
# 10. A soft answer, one octave down. The bass tries the step first.
('', 'g#4/3 f#4 a4 g#4', 'e3/3 d#3 f#3 e3'),
('e5/3 d#5 f#5 e5',                  'b4/2 - a4 g#4/2',              'g#3/2 f#3/2 e3/2'),
('g#5/2 - f#5 e5 d5', 'b4/3 a4 g#4/2', 'e3/2 b2/2 e3/2'),
('c#5/2 b4 a4 g#4/2', 'a4/2 g#4 f#4 e#4/2', 'a2/2 e3/2 c#3/2'),
('f#4/2 - b4 g#4 e#4', 'a3/2 f#3/2 c#4/2', 'd3/2 d#3/2 e#3/2'),
# 15. Two bars in three broad steps.
('d5/4 c#5/2', 'f#4 g#4 a4 g#4/0.5 a4/0.5 f#4 a4', 'f#3/4 a3/2'),
('b4/2 ~/2 a4/2', 'g#4/3 e#4 f#4/2', 'c#3/4 f#2/2'),
('~/2 g#4/3 e5', 'f#4/2 d4 e4 d4/2', 'd3/2 b2/2 e3 d3'),
# 18. The feet now move into the gaps.
('a5/3 g#5 b5/0.5 a5/0.5 g#5/0.5 a5/0.5', 'c#5/2 - b4 d5/2', 'a2/2 e3/0.5 f#3/0.5 g#3/0.5 b3/0.5 g#3 e3'),
('c#6/2 - b5 a5 g#5', 'e5/2 d5/2 c#5/2', 'a3/2 e3/2 f#3/2'),
('f#5/2 e5/0.5 f#5/0.5 e5 g#5 f#5', 'd5/2 - g#4 d5/2', 'd3/2 c#3/2 b2/2'),
('e5/2 - d5 c#5 b4',                 'c#5 b4 a4 f#4 g#4/2',          'c#3/2 d3/2 e3/2'),
# 22. The instrument remembers a quicker version before the master does.
('a4/2 -/3 e4/0.5 f#4/0.5',          'c#4/2 b3 a3 b3/2',             'f#3/3 e3 d3/2'),
('a4 g#4/0.5 b4/0.5 a4/0.5 c#5/0.5 b4/0.5 d5/0.5 c#5 b4/0.5 g#4/0.5','c#4/2 d4/2 e4/2','c#3/2 b2/2 a2/2'),
('a4/0.5 f#4/0.5 e4 b4/2 a4/2',     '-/2 d4/2 c#4/2',                'd3/2 b2/2 e3/2'),
('~/2 g#4/4',                        'b3/4 -/2',                      'e2/6'),
]
Pmarks=[(0,'The raised heel'),(15,'Two steps back'),(27,'At the octave'),(42,'Three broad steps'),(51,'Between the notes'),(63,'The pupil interrupts')]
Pentries=[(0,2,7,'The sarabande'),(2,27,5,'The bass answers'),(0,50.5,7,'The sarabande'),(0,65.5,3.75,'The allemande')]
Plevels=[
(53,0,54),(64,50,52),(61,51,53),(62,50,51),(58,48,51),
(55,55,50),(59,50,50),(64,53,54),(58,49,53),
(0,52,59),(57,48,53),(62,50,56),(57,52,54),(54,50,58),
(64,54,57),(58,55,55),(55,56,53),
(68,54,58),(66,55,56),(64,54,57),(62,57,54),
(54,50,54),(61,46,50),(56,48,53),(51,44,50)]
def prelude():
    voices=[dict(name=n,clef=c,events=[])for n,c in [('Dessus','treble'),('Partie','treble'),('Basse','bass')]]
    for j,row in enumerate(P):
        for i,col in enumerate(row):parse(3*j,col or '-/6',voices[i]['events'],3)
    return voices

def fugue():
    from paths import REPO as root
    a=json.loads((root/'cycle/19-a-major/fugue.json').read_text())
    return a

def play(key,vv,layout=None):
    pre=key=='19p'
    if pre:
        cues=Pmarks
        entries=Pentries
        bpm=84
        tempo=[(0,76),(18,77),(23,76),(26,73),(27,76),(39,75),(49,74),(51,78),(67,79),(71,76),(75,73)]
        tempo=[(q,v+8)for q,v in tempo]
        title='Prelude XIX in A major · Le maître à danser'
        subtitle='Sarabande, sans lenteur'
        end=75
    else:
        cues=Fmarks
        entries=Fentries
        bpm=82
        tempo=[(0,82),(21,82),(39,83),(46,83),(48,81),(53,83),(68,84),(71,80),(73,81),(84,80),(94,82),(109,84),(120,84),(135,84),(143,82),(144,81),(147,84),(155,83),(156,79),(157,83),(162,84),(172,85),(175,84),(179,82),(180,80)]
        title='Fugue XIX in A major · Ballo a quattro'
        subtitle='Quatre danses, une seule pulsation'
        end=180
    credit='After Claude and Sam, XIX. Subject after J. S. Bach, English Suite in A, BWV 806, Bourrée I.'
    meta=dict(title='The Well-Tempered clAIvier',subtitle=title,composer=credit,
        key='A',mode='major',meter=[3 if pre else 4,4],bpm=bpm,tempo_text=subtitle,
        tempo_map=[[t,r,'ramp'] for t,r in tempo],markers=[dict(t=t,label=l)for t,l in cues])
    if layout:meta['score_layout']=layout
    pts=tempo_points(meta)
    def time(x):return seconds_at(x,pts)+.006*sin(pi*2*x/(3 if pre else 4))
    heads=[dict(t=t,voice=i,label=l)for i,t,d,l in entries]
    s=dict(metadata=meta,voices=vv,subject_entries=heads)
    pedal=[]
    if pre:
        sustain=[(i,i+1,.76)for i in (3,6,9,15,23,26,33,36,39,42,45,51,54,57,63,69)]+[(71,72,.74),(72,75,.92)]
    else:
        sustain=[(i,i+1,.7) for i in (21,24,33,48,70,72,75,78,81,84,87,90,93,108,123,132,135,138,144,151,156)]+[(174,175,.7),(175,176,.72)]
    for a,b,x in sustain:pedal.append([a+.028,b-.02,x])
    notes=[]
    for i,w in enumerate(vv):
        line=w['events']
        for j,n in enumerate(line):
            q,p,d=n['t'],n['p'],n['d']
            head=any(i==k and a-1.e-6<=q<a+span-1.e-6 for k,a,span,l in entries)
            rest=(line[j+1]['t'] if j+1<len(line) else end+.5)-q-d
            if pre:
                level=Plevels[int(q//3)][i]
                assert level
                if i==0:
                    gate=.953 if d>=.75 else .93
                    if q in (3,9,30,51,57):level+=3
                    if q in (7.5,13.5,34.5,55.5,61.5):level-=5
                elif i==1:gate=.91
                else:
                    gate=.845 if d<=1 else .95
                    if q%3==0:level+=3
                if rest>.01:gate=.865
                if i==0 and q==65.5:level+=4
                if q==0:gate=.805
                if q>=71:gate=.98
                lag=[.008,.005,-.006][i]
                if i==2:level-=5
                if q%3==1:lag+=.007
            else:
                level,gate=fweight(i,q,d,head,rest)
                lag=[.009,.002,.003,-.005][i]
                if q>=156:lag=0
            lag+=.004*sin(q*2+i)
            t=max(0,time(q)+lag)
            off=t+(time(q+d)-time(q))*gate
            level+=1.9*sin(q*.6+i)+1.1*sin(q*.24-i)+1.2*sin(q*1.5)
            if q%1>.01:level-=2.4
            if d<=.25:level-=1
            if p>79:level-=1
            if j>0 and p-line[j-1]['p']>=5:level+=1.6
            n['v']=v=round(level)
            n['gate']=gate
            notes.append([round(t,6),round(off,6),p,v,0,0,1,[.25,.06,-.11,-.25][i],0,i,q,int(head),d])
    duration=time(end)
    a=dict(p=key,edition='cantabile',scoreTime=duration,seconds=duration+(1.22 if pre else 2.55),
           room=[.173,2.11,-.09],meter=meta['meter'][0],notes=sorted(notes),voices=[v['name']for v in vv],
           end=end,pedal=pedal,clock=[round(time(i*.5),6)for i in range(2*end+1)],
           entries=heads,cues=cues,changes=[],title=title,composer=credit)
    return s,a

def cut(line,lo,hi,words,unit=2):
    keep=[]
    for e in line:
        t,d=e['t'],e['d']
        if t>=hi-1e-6:keep.append(e)
        if t<lo-1e-6:keep.append(dict(e,d=min(d,lo-t)))
    middle=[]
    if words:parse(lo,words,middle,hi-lo,unit)
    line[:]=sorted(keep+middle, key=lambda e:e['t'])

def ballo():
    data=fugue()
    s,a,g,b=[v['events']for v in data['voices']]
    # One beat of the master's bass before the pickup in the pupil's
    # hand. His resolution is the first note of the dance.
    cut(b,0,3,'-/2 e3 c#3/0.5 b2/0.5 a2/2')
    # Within the running pair a sigh goes down the keyboard,
    # never quite finding its third. A slower voice will supply it.
    cut(a,62,70,
        'e5 d5/0.5 c#5/0.5 b4 g#4/0.5 b4/0.5 '
        'd5 c#5/0.5 b4/0.5 g#4 b4/0.5 g#4/0.5 '
        'c#5 b4/0.5 a4/0.5 f#4 a4/0.5 f#4/0.5 '
        'b4 a4/0.5 g#4/0.5 e#4 g#4/0.5 e#4/0.5')
    cut(g,62,70,
        'c#3/2 e3 e3/2 b2 '
        'b2/2 d#3 e3/2 b2 '
        'a2/2 c#3 d3/2 a2 '
        'g#2/2 b2 c#3/2 b2',3)
    # The missing eighth now hurts. The allemande tries the slow step
    # for the first time. Her last note melts into the soprano entry in D.
    cut(s,71,86,'-/18 d5/2 e5/3 d5 f#5 e5 d5/2 - c#5')
    cut(a,72,93,
        'f#4/2 g4 f#4 e4/2 '
        'b4/3 a#4 c#5 b4 '
        'd5/2 - c#5 b4 a4 '
        'g4/3 f#4 a4 g4 '
        'f#4/2 - e4 d4 c#4 '
        'f#4/2 - e4 a4 g4 '
        'f#4/2 d4/3 b3')
    cut(b,72,87,
        'b2/2 e3 c#3 f#3/2 '
        'b2/2 f#3/4 '
        'b2/2 a2/2 g2/2 '
        'e3/3 b2 a2/2 '
        'b2/2 a2/2 f#3/2')
    cut(g,93,103.66666666666667,
        'a3/2 b3 c#4/2 a3 f#3/2 a3 '
        'c#4/2 b3 a3 b3 c#4 b3 a3 g3 '
        'a3/2 b3 d4/2 c#4 b3/2 g3 '
        'f#3/2 a3 e4/2',3)
    cut(b,97,99,'a2/4')
    # Answer the leaping gigue with a held interval before the return.
    cut(g,111,114,'e4/2 b3 g#3/2 f#3 d#3/2 b3',3)
    cut(a,111,114,'g#4 b4/0.5 a4/0.5 g#4/2 f#4/2')
    # The entry in D belongs to the gigue. Thin the other moving part
    # and take the fifth out of the bass until the dissonance has passed.
    cut(a,124,132,
        'c#5 b4/0.5 c#5/0.5 d5/2 '
        'f#5/2 e5/2 g#5 e5 '
        'f#5 d5 e5 d5/0.5 b4/0.5 c#5/2')
    cut(g,123,124,'c#4 b3 a3',3)
    cut(b,126,131,'f#3/2 c#3/2 e3/2 b2/2 g#2/2')
    cut(g,127,131,'e4/2 f#4 e4/2 g#4 d4/2 b3 b3/2 g#3',3)
    cut(a,132,144,
        'd5 e5/0.5 d5/0.5 b4/2 e5/2 c#5 a4 '
        'b4/2 d5 b4 c#5 b4/0.5 a4/0.5 '
        'g#4/2 d5/2 e5/2 '
        'f#5/2 d5/2')
    cut(b,132,138,'b2/4 c#3/3 b2 d3/4')
    cut(g,133,135,'e4/2 d4 c#4/3',3)
    cut(g,135,138,'a3/2 c#4 d4/2 b3 a3/3',3)
    # Let the slow voice be the only one to know how close home is.
    # At the next downbeat it is left high and quite alone.
    cut(s,141,156,'c#6/2 - b5 a5 g#5 a5/4 -/8 e5/2 a5/5 g#5/3 ~/2')
    cut(g,138,143.66666666666666,'e4/2 a3 b3/3 g#3/2 b3 c#4/3 a3/2 f#3 b3/2',3)
    cut(b,138,144,'c#3/2 e3/4 a2/2 d3/2 e2/2')
    cut(a,144,145.75,'c#5/2 f#4 -/0.5')
    cut(g,146,150,'b3/2 e4 c#4 b3 a3 f#3/2 a3 e3/3',3)
    cut(b,146,150,'g#2/2 c#3/2 b2/2 c#3/2')
    cut(g,150,154,'e4/2 a3 c#4/2 a3 f#3/2 a3 d4/3',3)
    cut(a,151,152,'e5/2')
    # The sarabande steps on the second pulse and lets the other three
    # runs die down before taking it up once more.
    cut(g,144,146,'a3/3 b3 a3 c#4',3)
    cut(g,153,156,'d4/2 b3 b3/3 e4/2 d4',3)
    # Bring the dancers to rest just short of the anacrusis.
    # The bourrée can start almost in a whisper.
    for line in [s,a,g,b]:cut(line,156.75,157.5,'')
    # The two quick languages fall away. The top and bottom are in
    # Bach's time now. Leave a little air between the two inner lines.
    cut(a,166,175,'e5/2 -/2 c#5 a4 g#4 a4 e5/4 f#5/2 e5/4')
    # One more bow. The first step of the prelude comes back in its own octave.
    cut(s,176,180,'a5/4 -/4')
    cut(a,176,180,'c#5/3 - e4/2 a4/2')
    cut(g,176,180,'e4/3 -/3 c#4/2')
    cut(b,176,180,'a2/3 - c#3 b2 a2/2')
    return data
Fmarks=[(0,'Allemande and courante'),(20,'The high answer'),(39,'The gigue arrives'),
        (52,'The quick pair'),(71,'The slow step'),(86,'Back in the light'),
        (103,'The mirror'),(120,'The ball'),(144,'A false landing'),
        (157.5,'Bourrée, BWV 806')]
Fentries=[
 (1,1.75,4.25,'Allemande in A'),(3,5,13,'Courante in E'),(0,20,19,'Sarabande in A'),
 (2,39+2/3,6.33,'Gigue in E'),(2,51+2/3,6.33,'Gigue in F-sharp minor'),
 (1,57.75,4.25,'Allemande in C-sharp minor'),
 (3,71,7,'Courante in B minor'),(1,72,15,'The sarabande, borrowed'),
 (0,86,18,'Sarabande in D'),(2,103+2/3,6.33,'Mirror in B minor'),
 (1,109.75,4.25,'Mirror in E'),(1,117.75,4.25,'Allemande in A'),
 (0,122,19,'Sarabande in A'),(2,125+2/3,6.33,'Gigue in D'),
 (3,131,7,'Courante'),(2,143+2/3,6.33,'Gigue in A'),
 (1,145.75,4.25,'Allemande in E'),
 (1,157.5,4.5,'Bourrée I, BWV 806'),(3,161.5,4.5,'Bourrée in the bass'),
 (0,165.5,4.5,'The slow dancer runs'),(2,169.5,4.5,'Straight quavers')]
Flevels=[
(0,57),(8,60),(18,56),(21,63),(32,62),(39,55),(44,60),(48,62),(52,55),
(58,60),(68,56),(71,49),(76,53),(84,56),(87,60),(97,54),(103,53),
(109,60),(117,63),(123,64),(130,66),(140,68),(144,70),(147,64),(154,67),
(156,68),(157.5,51),(161,56),(165,60),(170,65),(174,68),(176,66),(179,49)]
def fweight(i,q,d,head,rest):
    l,r=next(((l,r)for l,r in zip(Flevels,Flevels[1:]) if l[0]<=q<r[0]),(Flevels[-1],(181,48)))
    v=l[1]+(r[1]-l[1])*(q-l[0])/(r[0]-l[0])
    if q<156:
        v+=3 if head else -6
        if i==3:v-=3
        if i==3 and q<3:v+=4
        if i==0 and 20<=q<39:v-=2
        if i==0 and q%3==1:v+=2.7
        if i==3 and q%6 in (0,3):v+=2.1
        if i==1 and q%4 in (0,2):v+=2
        if i==2 and q%4==0:v+=2
        gate=[.99,.914,.80,.905][i]
        if i==1 and 72<=q<87:gate=.978
        if i==2 and d>=.66:gate=.78
        if i==1 and d>=.50 and not 72<=q<87:gate=.82
        if 120<=q<144:
            v+=[.5,-2,-2,-2][i]
        if i==0 and 141<=q<147:v+=2
        if i==2 and q>=150:v-=2
        if rest>.01:gate*=.86
        if 80<=q<86 and i==0:v+=4
    elif q==156:gate=.74
    else:
        gate=.875 if d<.5 else .73
        if head:v+=2
        else:v-=4
        if q>=174:gate=.89
        if q>=176:gate=.705
        if i==3 and q==176:gate=.69
        if q>=178: v-=3
        if q>=179:gate=.935
    return v,gate

def build():
    f=ballo()
    return {'19p':play('19p',prelude()),'19f':play('19f',f['voices'],f['metadata']['score_layout'])}
