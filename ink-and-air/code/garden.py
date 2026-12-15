"""The Forking Garden • a branching four-part invention in G minor.
All bars below are composed, including the alternatives and the three memories.
One unit after / is an eighth note. A rest occupies its own time.
"""
import json,math,itertools,sys,os
from pathlib import Path
from math import sin,cos,pi
from copy import deepcopy
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path(os.getenv('CLAVIER_REPO',R.parent))/'tools'))
from render_music import temperament_offsets,tempo_points,seconds_at,create_musicxml
from editions import midi,check_xml
# The blackbird drops down a broken triad, then reaches a semitone too high.
# Its second wing, E flat to A, is the source of the falling thirds.
prologue=[
'-/6 | -/6 | 74/3 81 77 74 | 82/2 81 79 77 76 | 74/2 70 69 67 65 | 63/2 65 67 65 66 | 67/2 70 69 67/2 | 70/2 69 67 66/2',
'67/3 74 70 67 | 75/2 74 72 70 69 | 67 65 65/2 69/2 | 67 65 64/2 62 61 | 62/2 62/2 58/2 | 60 58 57/2 62 60 | 58 60 62/2 63/2 | 62/3 60 57/2',
'-/6 | -/6 | -/6 | -/6 | -/6 | -/6 | 50/3 57 53 50 | 58/2 57 55 50/2',
'-/6 | -/6 | -/6 | -/6 | 43/3 50 46 43 | 51/2 50 48 46 45 | 43/2 46 42 48/2 | 43/2 42 40 38 -'
]
# First fork. A chromatic bass and its displaced upper echo, or a dance
# in the relative major. Both have to leave the bird on a D.
thorns=[
'70/3 69 67 70 | 69/2 74/2 72/2 | 70/2 69 67 65 62 | 67/2 72 70 69 67 | 75/3 74 72 75 | 74/2 70 69 67 65 | 67 69 70 67 75/2 | 74 72 70 69 67 66',
'62/2 - 62 63 62 | 60/3 62 60 57 | 58/2 62 60 58/2 | 60/2 64/3 62 | 60 58 60/2 63/2 | 65 63 62/2 58/2 | 60/3 62 63 60 | 57/2 55/2 57/2',
'55/3 54 55/2 | 50 52 54 57 54 50 | 53/2 50/2 53/2 | 55/3 52 55 58 | 55/2 51 53 55/2 | 58/2 53/2 50/2 | 55 54 55/2 51/2 | 54/2 50/2 48 50',
'43/3 50 46 43 | 42/4 45/2 | 41/3 45 46 41 | 40/4 36/2 | 39/3 46 48 39 | 38/4 43/2 | 36/2 43/2 48/2 | 38/4 50 -'
]
orchard=[
'67/2 - 74 70 67 | 75 74 72 70 69 67 | 65/3 72 69 65 | 74 72 70 69 67 65 | 67/2 75/2 72/2 | 74/2 - 77 74 70 | 79/2 75 74 72 70 | 69 67 66 67 69/2',
'58 62 67/2 62/2 | 63/2 60/2 60 58 | 57 60 - 65 60/2 | 62/2 58/2 55 53 | 58 60 63/2 60 63 | 62 65 70/2 65/2 | 63/2 67/2 63 62 | 60/2 57/2 54/2',
'55/2 -/2 58/2 | 55/3 51 50 48 | 53/2 -/2 57/2 | 53/3 50 48 46 | 51/2 55/2 55/2 | 53/2 58/2 62/2 | 60/2 55/2 57 55 | 54 52 50/2 48 50',
'43/2 46/2 43/2 | 48/4 36/2 | 41/2 45/2 41/2 | 46/4 34/2 | 39/2 43/2 48/2 | 38/2 41/2 46/2 | 48/4 41/2 | 38/4 50 -'
]
# Second fork. The theme takes four measures below, or one above.
roots=[
'-/2 70 69 67 66 | 67/3 74 70 67 | 75/2 74 72 70 69 | 70 69 67 66 67 69 | 70/4 72/2 | 74/2 72 70 69 67 | 69/3 72 70 67 | 66 64 66 67 69/2',
'58/2 62/2 63/2 | 62/2 58 60 62/2 | 60 58 57/2 62/2 | 62/2 63/2 60/2 | 58 57 55 58 60/2 | 58 62 63 62 60/2 | 60/2 57/2 58/2 | 57/4 -/2',
'55/3 62 58 55 | 63/2 62 60 58 57 | 55/3 54 55 57 | 58/2 55/2 54/2 | 55/2 50/2 51/2 | 53/2 55/2 51/2 | 50/2 51/2 55/2 | 50/2 48/2 46 45',
'43/6 | 50/2 46/2 43/2 | 51/4 50/2 | 48/2 46/2 45/2 | 43/4 48/2 | 46/2 45/2 43/2 | 42/2 39/2 36/2 | 38/4 50 -'
]
leaves=[
'79/1.5 86/.5 82/.5 79/.5 87 86/.5 84/.5 82/.5 81/.5 | 79 77 75 74 72 70 | 77/1.5 84/.5 81/.5 77/.5 86 84/.5 82/.5 81/.5 79/.5 | 77 75 74 72 70 69 | 70 72 74 75 77 79 | 81/2 79 77 75 74 | 72 74 75 74 72 70 | 69/2 72 70 69 66',
'70/2 74/2 67/2 | 67/1.5 74/.5 70/.5 67/.5 75 74/.5 72/.5 70/.5 69/.5 | 65/2 69/2 65/2 | 65/1.5 72/.5 69/.5 65/.5 74 72/.5 70/.5 69/.5 67/.5 | 62/2 65/2 70/2 | 69 67 66/2 67/2 | 67/2 63/2 60/2 | 60 58 57/2 57/2',
'62/2 58/2 -/2 | 55/2 60/2 63/2 | 60/2 57/2 -/2 | 53/2 58/2 62/2 | 58/2 62/2 65/2 | 63/2 60/2 58/2 | 55/2 60 58 57 55 | 54/2 50/2 48 45',
'43/2 46 50 48 46 | 39/2 43/2 48/2 | 41/2 45 48 46 45 | 38/2 41/2 46/2 | 46/2 50/2 43/2 | 39/2 38/2 43/2 | 48/2 45/2 39/2 | 38/4 50 -'
]
# Third fork. A stretto at the distance of one bar, then half a bar,
# or a still passage in which the tonic turns major for the first time.
storm=[
'67/3 74 70 67 | 75/2 74 72 70 69 | 67/2 - 74 75 77 | 79 77 75 74 72 70 | 69/3 76 72 69 | 77/2 75 74 72 70 | 72 70 69 67 66 64 | 66/2 69/2 74/2',
'-/6 | 60/3 67 63 60 | 68/2 67 65 63 62 | 63/2 60 62 63/2 | 64/2 - 69 66 62 | 69/2 67 65 63 62 | 60/2 63/2 60/2 | 57 55 54 55 57 60',
'-/6 | -/6 | 55/3 62 58 55 | 63/2 62 60 58 57 | 57 55 54 52 50/2 | 53/3 60 57 53 | 62/2 60 58 57 55 | 54/2 50/2 48/2',
'43/2 50/2 46/2 | 48/2 43/2 39/2 | 36/2 39/2 43/2 | 48/3 55 51 48 | 56/2 55 53 51 50 | 38/2 41/2 43/2 | 45/2 48/2 50/2 | 38/4 50 -'
]
moon=[
'67/4 69 70 | 71/4 74/2 | 76/3 74 72 71 | 69/2 67 66 64 62 | 67/4 69 70 | 72/3 70 69 67 | 65/2 67/2 69/2 | 69/2 67/2 66/2',
'62/3 60 58 60 | 62/2 67/2 65/2 | 64/2 60/4 | 60/2 58 57 55 54 | 55/2 58/2 62/2 | 63/2 60/2 55/2 | 57/2 60/2 63/2 | 62/3 60 57/2',
'58/4 55/2 | 55/4 59/2 | 60/2 55/2 52/2 | 54/4 50/2 | 51/3 53 55/2 | 55/4 51/2 | 53/2 55/2 57/2 | 54/2 55/2 50/2',
'43/4 46/2 | 43/2 41/4 | 40/2 43/2 48/2 | 42/3 38 40 42 | 39/4 43/2 | 36/2 39/2 43/2 | 41/2 39/2 33/2 | 38/4 50 -'
]
# Three memories. The first choice determines what the bass does against
# the answer. The second chooses the register of the last bird. The third
# determines which B the alto finally sings.
def remember(a,b,c):
    return [
    '79/3 86 82 79 | 87/2 86 84 82 81 | '+('79 77 75 74 72 70 | 72/2 74 75 74 72' if not b else '79/1.5 86/.5 82/.5 79/.5 87 86/.5 84/.5 82/.5 81/.5 | 79/2 - 75 74 72')+' | 75/2 74 72 70 69 | 70 69 67/2 66/2 | 67/6 | -/6',
    ('70/2 67 66 62/2 | 60/2 62 60 58 57' if not a else '70/2 74/2 67/2 | 67/2 65/2 62 60')+' | 70/2 67/2 63/2 | 67/2 66/2 67 66 | 67/2 65/2 62/2 | 63/2 58/2 57/2 | 58/2 - 62 58 55 | '+('59/6' if c else '58/6'),
    '62/2 58/2 55/2 | 55/2 54/2 55 54 | 55/3 62 58 55 | 63/2 62 60 58 57 | 60 58 57/2 55 54 | 55/2 50/2 48/2 | 50/6 | 50/6',
    ('43/3 50 46 43 | 39/2 38/2 43 45' if not a else '43/2 46/2 43/2 | 48/2 50/2 43 45')+' | 39/2 43/2 48/2 | 48/2 45/2 43 38 | 48/2 41/2 43 38 | 39/2 38/4 | 31/6 | 43/6'
    ]
aliases=[('Thorns','Orchard'),('Roots','Leaves'),('Storm','Moonlight')]
def route(bits):
    a,b,c=map(int,bits)
    sections=[prologue,(thorns,orchard)[a],(roots,leaves)[b],(storm,moon)[c],remember(a,b,c)]
    names=['Blackbird','Answer','Shadow','Ground']
    voices=[dict(name=n,clef='treble' if i<2 else 'bass',events=[])for i,n in enumerate(names)]
    labels=['The blackbird']+[v[int(bit)]for v,bit in zip(aliases,bits)]+['Three memories']
    marks=[dict(t=j*24,label=v)for j,v in enumerate(labels)]
    entries=[(0,1,'The call'),(6,0,'Answer'),(12,3,'Below'),(18,2,'Short answer'),(24,3 if not a else 0,labels[1]),(48,0 if b else 3,labels[2]),(72,0,labels[3]),(96,0,'The call returns'),(102,2,'One more answer'),(115.5,1,'Tail')]
    if not c:entries.extend([(75,1,'Second'),(78,2,'Third'),(81,3,'Fourth')])
    if b:entries.extend([(51,1,'Answer in half time'),(54,0,'A step lower'),(57,1,'Last answer')])
    tempo=[[0,102],[5,95,'ramp'],[6,106],[12,103,'ramp'],[18,110,'ramp'],[21,101],[23.5,77,'ramp'],[24,103],[36,109,'ramp'],[45,103],[47.5,81,'ramp'],[48,100],[60,110,'ramp'],[69,111],[71.5,73,'ramp'],[72,97],[84,110,'ramp'],[92,105],[95.5,79,'ramp'],[96,111],[105,107,'ramp'],[111,93,'ramp'],[114,65,'ramp'],[117,58],[120,41,'ramp']]
    for j,section in enumerate(sections):
        for i,row in enumerate(section):
            bars=row.split('|');assert len(bars)==8
            for r,bar in enumerate(bars):
                start=q=j*24+r*3
                for token in bar.split():
                    p,_,d=token.partition('/');d=float(d or 1)/2
                    if p!='-':voices[i]['events'].append(dict(t=q,p=int(p),d=d,v=66))
                    q+=d
                assert q==start+3,(bits,j,i,r,q-start)
    metadata=dict(title='The Forking Garden',subtitle='A four-part invention • '+' / '.join(labels[1:4]),composer='An original invention for Ink & Air',key='G',mode='minor',meter=[3,4],bpm=102,tempo_map=tempo,markers=marks)
    from branches import retouch
    return retouch(bits,dict(metadata=metadata,voices=voices,subject_entries=[dict(t=t,voice=i,label=s)for t,i,s in sorted(entries)]))
def perform(bits,s):
    a,b,c=map(int,bits)
    m=s['metadata'];points=tempo_points(m);temper=temperament_offsets('bach-lehman')
    # A common pulse is essential at the three forks. The leading line pushes
    # into the bar, then waits for the answer. The bass speaks a little late.
    def time(q):
        return seconds_at(q,points)+.023*sin(pi*q/3)+.011*sin(2*pi*q/3)
    hit=[];entries=s['subject_entries']
    for i,v in enumerate(s['voices']):
        for k,n in enumerate(v['events']):
            q=n['t'];p=n['p'];d=n['d'];section=int(q//24);bar=int(q//3)
            inst=[133,131,138,128][i];vel=[67,63,54,55][i];lag=[-.005,-.002,.004,.007][i]
            pan=[-.35,.38,-.19,.14][i];shade=-.24
            if section==0 and i==2:vel+=5
            if section==1:
                inst=([133,132,131,128] if not a else [139,133,131,132])[i]
                if not a:vel+=[1,-5,-4,7][i]
                else:vel+=3 if i==1 else -2
            elif section==2:
                inst=([133,131,138,129] if not b else [131,139,132,134])[i]
                if b:vel+=1 if d<.5 else -3
                else:vel+=6 if i==3 else -2
            elif section==3:
                inst=([141,138,134,129] if not c else [133,128,131,134])[i]
                vel+=-9 if c else 1;shade=-.46 if c else .03
            elif section==4:
                inst=[133,131,138,134][i];vel+=1 if q<108 else -2
                if q>=114:
                    inst=[133,131,128,134][i];vel=[50,58,43,43][i]
                    if q>=117:vel=[42,48,36,37][i]
            head=any(h['voice']==i and 0<=q-h['t']<5.97 for h in entries)
            vel+=5*head+3*(q%3==0)-2*(q%1!=0)+1.8*sin(q*.63+.17*i)+1.67*sin(q*pi/6-.96)
            if q<6:vel-=5
            if not b and section==2 and i==3:vel-=4
            if section==2 and b and i in [0,1]:vel-=4 if i==0 else 7
            if section==4:
                if i==0:vel-=7
                if q<102 and i in [2,3]:vel-=4
                if 102<=q<108:vel+=4 if i==2 else -4
                if q>=108:vel-=min(6,q-108)
            if section==3 and not c and i==0:vel-=7
            if (q+.5)%24==0:vel-=7
            n['v']=round(vel)
            gate=.91 if d<=.5 else .964
            if inst in (131,132,139):gate*=.89
            if section==3 and c:gate=1.002
            if q%3==2.5 and d==.5:gate*=.91
            if (q+d)%24==0:gate*=.94
            if (q+d)%24==0 and q<96:gate*=.89
            if q>=117:gate=1.007-.018*i
            on=max(time(section*24),time(q)+lag+.004*sin(q*1.43+i))
            end=on+(time(q+d)-time(q))*gate
            cents=temper[p%12]
            if q==117 and c and i==1:cents=temper[7]-13.686
            hit.append([round(on,5),round(end,5),p,n['v'],cents,inst,1,pan,shade,i,q,int(head),d])
    return dict(p='30f',edition='air',scoreTime=time(120),seconds=time(120)+3.5,room=[.287,2.41,-.095],meter=3,notes=sorted(hit),voices=[v['name']for v in s['voices']],end=120,clock=[round(time(j*.5),5) for j in range(241)],entries=entries,cues=[[x['t'],x['label']] for x in m['markers']],changes=[],title=m['subtitle'],composer=m['composer'])

def build():
    folder=R/'garden';folder.mkdir(exist_ok=True)
    for bits in map(''.join,itertools.product('01',repeat=3)):
        s=route(bits);a=perform(bits,s);prefix=folder/bits
        (prefix.with_suffix('.json')).write_text(json.dumps(a,ensure_ascii=False,separators=(',',':')))
        midi(a,prefix.with_suffix('.mid'))
        create_musicxml(s,prefix.with_suffix('.musicxml'))
        check_xml(a,prefix.with_suffix('.musicxml'))
        print(bits,len(a['notes']),round(a['seconds'],3))
if __name__=='__main__':build()
