"""VIII • E-flat minor, for three voices.

Bar text reads from top to bottom. Each field is one part. The letters
c d e f g a b belong to the E-flat minor key signature (c is C-flat).
C D G A cancel a flat. F is F-flat. The digit is the octave.
After / comes the duration in eighths. A tie continues the last event.
"""
import sys,os,json
from pathlib import Path
from math import sin,cos,pi
HERE=Path(__file__).resolve().parent
REPO=Path(os.getenv('CLAVIER_REPO') or next((p for p in HERE.parents if (p/'tools/render_music.py').is_file()),HERE.parent))
sys.path.insert(0,str(REPO/'tools'))
from render_music import tempo_points,seconds_at,create_musicxml
pc={'c':(-1,'ces'),'d':(1,'des'),'e':(3,'ees'),'f':(5,'f'),'g':(6,'ges'),'a':(8,'aes'),'b':(10,'bes'),
    'C':(0,'c'),'D':(2,'d'),'F':(4,'fes'),'G':(7,'g'),'A':(9,'a')}
bars="""
# 1. The call
- | e4/2 b4/2 c5/2 | -
- | ~ b4 a4 g4 f4 D4 | -
b4/2 e5/2 g5/2 | e4 b3/0.5 e4/0.5 g4/1.5 f4/0.5 e4/0.5 f4/0.5 e4/0.5 d4/0.5 | -
~ f5 e5 d5 C5 A4 | c4/2 - b3 e4 f4 | -
b4/3 a4 g4/2 | g4/0.5 a4/0.5 g4/0.5 f4/0.5 d4/2 e4/2 | e3/2 b3/2 c4/2
a4 b4 c5/1.5 b4/0.5 a4 f4 | ~ d4 e4/2 D4/2 | ~ b3 a3 g3 f3 D3
g4 b4 e5 d5 c5 b4 | b3/3 e4 g4/2 | e3/2 g3/2 e3/2
a4/3 g4 f4 e4 | f4 g4/0.5 f4/0.5 e4/2 d4/2 | f3/3 a3 b3/2
d4 f4 a4 c5 b4/0.5 c5/0.5 b4/0.5 a4/0.5 | -/2 d4 e4 b3/2 | b2/3 a2 g2/2
g4/3 f4 e4 d4 | ~ d4/0.5 c4/0.5 b3 a3 g3/2 | e3/2 b2/2 c3/2
c4 e4 g4 b4 a4/0.5 b4/0.5 a4/0.5 g4/0.5 | -/2 c4 d4 c4/2 | a2/3 g2 f2/2
f4/3 e4 d4/2 | a3 c4/0.5 b3/0.5 a3 g3 f3 a3 | d3/2 c3/2 d3/2
# 13. Looking up
b4/3 a4/0.5 b4/0.5 a4/0.5 g4/0.5 f4/0.5 g4/0.5 | g3/2 d4/2 e4/2 | g2/2 f2/2 e2/2
~ a4 e5/2 f5/2 | ~ d4 c4 b3 a3 f3 | c3/2 a2 g2 d3/2
b4/3 a4 g4 f4 | d4/2 e4/0.5 d4/0.5 b3 e4 d4 | g2/2 d3/2 e3 b2
e4/2 - g4/0.5 a4/0.5 b4 c5 | c4/3 b3 g3 a3 | c3/2 g2/2 e2 f2
a4/3 b4 C5 d5 | f3/2 C4/2 A3/2 | f2/2 a2/2 f2/2
e5/2 d5/2 C5 b4 | b3/3 A3 b3 g3 | g2/2 f2/2 e2/2
A4/0.5 b4/0.5 C5 f5/2 ~ e5 | f3/2 A3 C4 b3 A3 | f2/2 f3 e3 d3 C3
d5/3 C5 b4 A4 | b3 f4 e4/2 C4/2 | b2/2 g2/2 f2/2
# 21. Under the falling third
b4/2 f5/2 g5/2 | d4/2 ~ C4 b3/2 | b2/2 A2/2 b2/2
~ f5 e5 d5 C5 A4 | b3/2 ~ a3 g3 f3 | e3/2 f3/2 e3/2
b4/3 d5 C5 b4 | f3 b3 d4/2 e4/2 | d3/2 b2/2 g2/2
A4/2 ~ g4 f4/2 | C4/2 - b3 A3/2 | f2/3 -/3
# 25. The bass remembers the answer
-/6 | - | b2/2 f3/2 g3/2
- | d4/3 f4 e4/2 | ~ f3 e3 d3 C3 A2
- | d4 C4 b3/2 d4/2 | b2/2 d3/2 g2/2
- | ~ e4 ~/0.5 f4/0.5 e4/0.5 d4/0.5 C4 b3 | a2/2 f2/2 g2/2
a4/2 e5/2 F5/2 | c4 b3 e4/2 c4/2 | f2/2 g2/2 a2/2
~ e5 d5 c5 b4/2 | a3/2 e4/2 D4/2 | c3/2 a2/2 b2/2
# 31. The lower voice insists
g4 b4 e5 f5 g5 a5 | e4/2 g4/0.5 f4/0.5 e4 D4 f4 | e2/4 b2/2
b5/3 a5 g5 f5 | D4 f4 e4/3 a4 | ~/2 c3/4
e5/3 d5 c5 b4 | g4/2 ~ d4 e4/2 | ~/2 b2/2 a2 g2
a4 c5 b4/0.5 c5/0.5 b4/0.5 a4/0.5 g4 f4 | D4/2 b3/2 e4/2 | f2/2 D2/2 e2/2
g4/2 b4 e5 ~ d5 | b3 e4 g4/2 f4/2 | g2/3 a2 b2/2
c5 e5 a5/2 ~ g5 | ~/2 e4/1.5 f4/0.5 g4/0.5 f4/0.5 e4 | a2/2 c3/2 ~ e3
f5/2 b5/2 ~/2 | a4/2 ~ g4/0.5 f4/0.5 D4 f4 | D3/2 b2/2 D3/2
# 38. The note that won't move
~/3 a5 g5 f5 | e4/2 g4 f4 e4/2 | c3/3 d3 e3 f3
e5/3 f5 D5/2 | c4 b3 e4/2 a3/2 | g3/2 a3/2 b2/2
c5/3 b4 a4/2 | e4/3 d4 c4/2 | a2/2 c3 d3 f3/2
g4/0.5 a4/0.5 g4/0.5 f4/0.5 g4/3 f4 | b3/2 e4/2 D4/2 | e3/4 b2/2
# 42. The remembered call
e4/2 b4/2 c5/2 | g3 b3 e4/2 -/2 | e3/4 -/2
~/2 ~ b4 a4 g4 | -/2 e4/2 D4 e4 | -/2 a2/2 b2 c3
f4/2 ~ D4 e4 f4 | D4/2 a3/2 b3 a3 | a2/2 b2/3 D3
g4/3 f4 e4/2 | b3 e4/1.5 d4/0.5 c4/0.5 d4/0.5 c4/0.5 b3/1.5 | e3/2 a2/2 g2/2
~/2 ~ D4 f4/2 | c4/2 b3/2 a3/2 | f2/2 b2/4
e4/6 | G3/6 | e3/6
"""
def score():
    voices=[dict(name=n,clef=c,events=[])for n,c in [('Soprano','treble'),('Alto','treble'),('Bass','bass')]]
    b=0
    for raw in bars.splitlines():
        row=raw.strip()
        if not row or row.startswith('#'):continue
        fields=[s.strip()for s in row.split('|')];assert len(fields)==3
        for i,(v,part) in enumerate(zip(voices,fields)):
            q=b*3;line=v['events']
            if part=='-':continue
            for cell in part.split():
                code,_,duration=cell.partition('/');d=float(duration or 1)/2
                if code=='~':
                    prev=line[-1];assert prev['t']+prev['d']==q
                    prev['d']+=d
                elif code!='-':
                    k,l=pc[code[0]]
                    p=12*(int(code[1])+1)+k
                    line.append(dict(t=q,d=d,p=p,spell=l,v=65))
                q+=d
            assert q==(b+1)*3,(b+1,i,q,part)
        b+=1
    credits='After Sam and Claude, Fugue VIII. The subject head is from J. S. Bach, BWV 853.'
    metadata=dict(title='The Well-Tempered clAIvier',subtitle='VIII • As long as you stay — Fugue in E-flat minor for three voices',composer=credits,key='Eb',mode='minor',meter=[3,4],bpm=tempo[0][1],tempo_text='Sostenuto, con respiro',tempo_map=[[t,v,'ramp'] for t,v in tempo],markers=[dict(t=t,label=label)for t,label in marks])
    roles=[dict(voice=i,t=t,label=label)for i,t,n,label in entries]
    return dict(metadata=metadata,voices=voices,subject_entries=roles)
tempo=[
    (0,51),(1,54),(2,47),(3.5,52),(4.5,60),(6,53),(8,50),(10,59),(11,63),
    (12,57),(15,54),(18,62),(21,55),(22.5,52),(24,59),(25.5,61),(27,56),(30,61),(31.5,63),
    (33,56),(35,50),(36,54),(38,57),(40.5,61),(42,56),(45,49),(46.5,57),(48,60),
    (51,62),(54,64),(58,61),(59,56),(60,50),(61,57),(62,51),(63.5,58),(66,56),(69,49),
    (70.5,44),(71,39),(72,36),(73,54),(74,47),(75.5,56),(78,52),(81,54),(84,55),
    (86,47),(88,53),(89.5,43),(90,54),(92,60),(93,54),(94,50),(96,54),(99,59),
    (102,61),(104,63),(106,56),(108,54),(109,44),(110.5,39),(111,35),(112,43),(113,50),
    (114,52),(116,56),(119,57),(121,50),(122.5,44),(123,49),(125,41),(126.5,34),(127,42),
    (129,49),(131,54),(133,48),(135,43),(136.5,39),(137,32),(138,26),(139,32),(141,34)]
marks=[(0,'The call'),(12,'Answer below'),(36,'The relative major'),(60,'B-flat minor'),(72,'Bass alone'),(90,'Twice as long'),(109,'Hold the B-flat'),(111,'C-flat'),(123,'In the opening register')]
entries=[(1,0,6,'The call'),(0,6,6,'Tonal answer'),(2,12,6,'The call below'),
         (1,36,6,'In G-flat'),(0,60,6,'In B-flat minor'),(2,72,6,'Below, alone'),
         (0,84,6,'In A-flat'),(2,90,12,'The call, twice as long'),(0,123,9,'The extra beat')]
# The balance is composed bar by bar. In bars 32 and 38 the upper sound
# must last after the chord and lower melody have gone elsewhere.
levels=[
(0,59,0),(0,60,0),(63,50,0),(59,45,0),(54,47,64),(56,44,61),
(64,48,53),(60,50,44),(63,52,54),(61,50,46),(64,51,56),(56,48,48),
(55,66,50),(54,63,53),(57,50,52),(51,58,50),(57,48,46),(58,51,53),
(63,52,60),(60,55,56),(68,52,53),(64,54,56),(60,51,51),(48,42,46),
(0,0,55),(0,44,57),(0,55,47),(0,57,50),(65,46,54),(61,53,57),
(60,51,70),(64,53,66),(62,54,67),(61,56,64),(67,55,61),(73,58,63),
(77,59,62),(63,45,52),(54,44,51),(56,53,46),(55,51,47),(52,45,43),
(49,43,45),(55,46,43),(52,46,42),(48,45,43),(43,42,39)]
# Deviations from the prevailing touch at the beginning, apex and release.
detail={
 (1,0):-5,(1,2):5,(1,3.5):-3,(1,5):-8,(1,5.5):-4,(0,8):4,
 (2,12):-2,(2,14):4,(0,19):3,(0,21):4,(0,23.5):-6,(0,25.5):3,
 (0,31.5):3,(1,38):4,(0,39.5):-4,(0,40):5,(0,45):-6,(0,46.5):-5,
 (0,50):-3,(0,55):4,(0,62):5,(0,67.5):-4,(0,71):-8,(1,71):-4,
 (2,72):-4,(2,74):4,(2,77.5):-6,(1,81.5):5,(0,84):-5,(0,86):5,
 (2,90):1,(0,93):1,(2,94):5,(2,100):4,(0,104):4,(0,106):3,
 (0,109):1,(1,110.5):-7,(2,111):4,(0,112.5):-10,(0,113):-7,
 (0,114):1,(1,116):-4,(0,122.5):-7,(0,123):-5,(0,125):4,
 (0,127.5):-7,(0,130.5):-5,(1,136.5):-6,(0,137):-6,(1,138):-2}
# A few changes of pedal are deliberately late. Hold onto the bass
# when it moves further away than the pianist can span in one hand.
def pedal():
    bars=[
        [0,2],[],[0,1],[0,2],[0,1,2],[0,1,2],
        [0,1,2],[0,1.5,2],[0,1.5,2],[0,1,2],[0,1.5,2],[0,1,2],
        [0,1,2],[0,1,2],[0,1,2],[0,1,2],[0,1,2],[0,1,2],
        [0,1,2],[0,1,2],[0,1,2],[0,1,2],[0,1,2],[],
        [0,2],[1,2],[0,1,2],[0,1,2],[0,1,2],[0,1,2],
        [0,2],[0,1],[0,1,2],[0,1,2],[0,1.5,2],[0,1,2.5],
        [0,1,2],[0,1.5,2],[0,1,2],[0,1,2],[0,1,2],[0,1,2],
        [1,2],[0,1,2.5],[0,1,2],[0,1,2],[0]]
    assert len(bars)==47
    pedals=[]
    for b,positions in enumerate(bars):
        depth=.79 if b<12 else .88 if b<30 else .96
        for first,last in zip(positions,positions[1:]+[3]):
            pedals.append([b*3+first+.01,b*3+last-.015,depth])
    return pedals

def perform(s):
    metadata=s['metadata'];points=tempo_points(metadata)
    def time(q):
        return seconds_at(q,points)+.015*sin(2*pi*q/3)-.006*sin(pi*q)
    notes=[]
    for i,v in enumerate(s['voices']):
        line=v['events']
        for j,n in enumerate(line):
            q,p,d=n['t'],n['p'],n['d'];base=levels[int(q//3)][i];assert base
            head=any(k==i and t<=q<t+span for k,t,span,label in entries)
            peak=detail.get((i,q),0)
            finger=2 if q%3==0 else -3 if q%1 else 0
            if d==.25:finger-=3
            if d>=1.5:finger+=2
            if j>0 and p-line[j-1]['p']>=4:finger+=2
            if q>=138:finger=0
            delta=2.1*sin((q-.6)*pi/3+i*.54)+1.1*sin(q*pi/9)
            vel=round(base+peak+finger+delta)
            n['v']=vel
            lag=[.006,.012,-.009][i]+.006*sin(1.31*q+i)
            if head:lag-=.008
            if d==.25 and q%0.5:lag+=.015
            if (i,q) in [(0,19),(1,38),(0,48),(0,55),(0,85),(0,106)]:lag+=.024
            if i==1 and q in (94,96,108):lag+=.026
            if (i,q) in [(0,62),(0,86),(0,93),(0,109),(0,125)]:lag+=.022
            if q==111:lag={1:.025,2:-.014}[i]
            if q==138:lag=[.021,.056,-.031][i]
            t=max(0,time(q)+lag)
            duration=time(q+d)-time(q)
            breath=q+d in [6,12,18,24,30,36,48,60,72,84,90,123,138]
            gate=1.01 if d>=.5 else .951
            if i==2:gate=.98
            if breath:gate=.90 if d<1 else .956
            if q+d==72:gate=.72
            if q==122.5:gate=.82
            if q==138:gate=[.87,.93,.95][i]
            if (i,q) in [(0,109),(0,125)]:gate=.996
            off=t+duration*gate
            n['gate']=gate
            notes.append([round(t,6),round(off,6),p,vel,0,0,1,[.1,.015,-.1][i],0,i,q,int(head),d])
    dur=time(141)
    return dict(p='eight',edition='cantabile',scoreTime=dur,seconds=dur+4.8,ring=[109,125],room=[.235,2.74,-.08],meter=3,
       notes=sorted(notes),voices=[v['name']for v in s['voices']],end=141,pedal=pedal(),clock=[round(time(k/2),6)for k in range(283)],
       entries=s['subject_entries'],cues=marks,changes=[],title=metadata['subtitle'],composer=metadata['composer'])
def build(out=HERE):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    s=score();a=perform(s)
    for name,data in [('score',s),('performance',a)]:
        (out/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1))
    create_musicxml(s,out/'eight.musicxml')
    return s,a
if __name__=='__main__':
    s,a=build();print(len(a['notes']),a['seconds'])
    print([(round(a['clock'][int(q*2)],1),txt) for q,txt in marks])
