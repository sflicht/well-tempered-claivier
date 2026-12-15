"""The two keyboards, the four viols, and a canon closed at both ends."""
from house import *
import math, numpy as np
import music, hour, pair01
from render_music import temperament_offsets
from interpret import insert

# Each bar counts six eighths. The first voice is x followed by y,
# the other y followed by x an octave below. Two different basses
# let the clock complete its circuit without repeating the harmony.
x=[
'g4/4 c5/3 d5/1 e5/4',
'f5/6 e5 d5/4',
'e5/4 d5 c5 b4 a4',
'b4/4 g4/4 -/4',
'a4/4 d5/3 e5/1 f5/4',
'g5/6 f5 e5 d5',
'c5/4 b4/4 a4/4',
'g4/4 - g4 a4 b4',
'c5/4 e5/4 g5/4',
'a5/6 g5 f5 e5',
'd5/4 c5/3 d5/1 b4/4',
'c5/8 -/4']
y=[
'e4/4 e4/4 g4/4',
'a4/4 g4/4 f4/4',
'g4/4 b4 a4 g4 f4',
'g4/6 d4 e4 f4',
'f4/4 f4/4 a4/4',
'b4/4 b4/4 g4/4',
'e4 g4 f4 d4 f4/4',
'e4/4 d4/4 b3/4',
'e4/6 f4 e4 d4',
'c4/4 e4/4 a4/4',
'f4/4 e4/4 d4/4',
'e4/12']
ground=[
'c3/4 c3 b2 c3/4','f2/4 c3/4 b2/4','c3/4 g2 c3 e3/4','g3/4 b2/4 c3/4',
'd3/4 b2/4 d3/4','g2/8 e3/4','a2/4 g2/4 f2/4','c3/4 b2/4 g2/4',
'c3/4 c3/4 e3/4','f3/4 c3/4 f3/4','g3/4 g2/4 g3/4','c3/12',
'c3/8 c3/4','f3/4 e3/4 g3/4','c3/4 g3/8','g3/4 b2/4 c3/4',
'd3/4 b2/4 d3/4','g3/4 g2/4 e3/4','a2/4 g2/4 f2/4','c3/4 b2/4 g2/4',
'c3/4 g2/4 c3/4','a2/4 c3/4 d3/4','b2/4 c3/4 g2/4','c3/12']
def canon():
    parts=[dict(name=n,clef=c,events=[]) for n,c in zip(('Day','Night','Bass'),('treble','treble','bass'))]
    for j,(l,r,b) in enumerate(zip(x+y,y+x,ground)):
        for i,row in enumerate([l,r,b]):
            pair01.line(parts,i,j*3,row,3)
    # Keep the register of the first half close. In the second, open
    # out into the two ends of the keyboard. The delay wraps around.
    for j,e in enumerate(parts[1]['events']):
        if e['t']>=36:e['p']-=12
    for e in parts[0]['events']:
        if e['t']>=36:e['p']+=12
    them=parts[0]['events'];reply=parts[1]['events']
    assert sorted(((e['t']+36)%72,e['d'],e['p']-12) for e in them)==[(e['t'],e['d'],e['p'])for e in reply]
    cues=[(0,'The opening fourth'),(12,'A step higher'),(24,'The turn'),(36,'The two hands trade'),(60,'The return')]
    meta=dict(title='The Well-Tempered clAIvier',subtitle='The Borrowed Hour',composer='OpenAI Codex for Sam',
        mode='major',key='C',meter=[3,4],tempo_text='Andante semplice',bpm=72,
        markers=[dict(t=k,label=c)for k,c in cues])
    s=dict(metadata=meta,voices=parts,subject_entries=[dict(t=0,label='Dux',voice=0),dict(t=36,label='Comes',voice=1)])
    for l in parts:
        for e in l['events']:e.update(accent=False,short=False)
    a=music.play(s,24,[(1,72,57,46,46),(5,74,63,50,49),(9,75,65,53,51),(12,71,51,56,45),
        (13,72,48,57,50),(17,75,51,64,53),(21,73,46,57,47),(23,70,44,50,43),(24,67,38,46,40)])
    a['p']='return'
    for n in a['notes']:
        n[4]=temperament_offsets('bach-lehman')[n[2]%12]
        if n[9]==2 and n[12]>2:n[1]=a['clock'][int(2*(n[10]+n[12]))]
    a['pedal']=[[i+.07,i+.86,.57]for i in range(0,71,3)]+[[71,71.95,.85]]
    return s,a

def repair(s,edits):
    for i,bar,phrase in edits:
        q=3*(bar-1)
        insert(s,i,q,q+3,phrase,55)
    for v in s['voices']:
        for e in v['events']:
            e.setdefault('short',False)
            e.setdefault('accent',False)
    return s

def piece(k):
    if k=='return':return canon()
    if k=='hour':
        s,a=hour.after()
        repair(s,[
          (3,1,'d3/2 c#3/2 f#2 c#3'),(2,2,'d4/2 c#4/2 a3 g3'),(1,3,'e4/3 d4 e4/2'),
          (2,5,'a3 g3 e3 f#3 b3/2'), (2,9,'c3 d3 c3 d3 g3/2'),(3,9,'a2/2 f#2/2 b2 c#3')])
        a=music.play(s,13,[(1,54,58,47,45,48),(3,56,61,51,54,46),(5,54,55,55,51,53),
                    (7,52,59,51,49,47),(9,53,56,51,55,45),(11,54,65,56,55,54),
                    (12,52,60,54,50,51),(13,48,49,44,43,45),(14,43,40,40,40,40)])
        for n in a['notes']:
            q,d=n[10],n[12]
            n[1]=round(min(a['scoreTime'],n[0]+.986*(a['clock'][int(2*(q+d))]-a['clock'][int(2*q)])),6)
        a['seconds']+=.8
        return s,a
    s,bars=music.manuscript()
    # Resolve the two-beat bass under the three-beat melody. Keep the
    # little running spring audible as it passes between the keyboards.
    repair(s,[
        (3,1,'d3/2 f3 d3/2 f3'), (3,2,'e3 a2 c#3/2 b2 a2'),
        (1,8,'g3/2 a3/2 c#4/2'), (1,9,'f3/2 bb3/2 a3/2'),
        (3,11,'bb2/2 eb3 a2/2 d2'),(1,12,'g3/2 bb3/2 g3/2'),
        (3,16,'f2/2 a2 f2/2 c3'), (1,18,'g3/3 f3 e3/2'),
        (1,22,'a3/2 g3/2 e3/2'), (1,23,'e3/2 b3/2 d3/2'),
        (1,25,'e3/2 g3/2 g3 e3'), (3,27,'f3/2 a2 g2/2 e3'),
        (3,29,'f2/2 a2 d3/2 a2'),(1,29,'a3/3 g3 f3/2'),
        (3,34,'e3/2 g#3 b2/2 e2'),(3,38,'g#2/2 b2/2 g#2/2'),
        (1,41,'g3/3 f3 g3 d3'), (3,46,'c#3 e3 a2 c#3/2 a2'),
        (3,48,'a2/2 c#3 a2 -/2'),
        (3,55,'g2/2 eb2/4'), (3,57,'d3/3 g2/2 d3'),
        (1,58,'a3/2 c4/4'), (1,59,'eb3 g3 c4 g3 bb3 g3'),
        (1,60,'f3/2 a3/2 c4/2'),(2,62,'a4/2 g4 d5/2 g4'),
        (1,63,'e4/2 d4/2 c#4/2'), (1,64,'a3/2 e3/2 f3/2'),
        (1,68,'a3/2 bb3/2 c#4/2'),
        (2,73,'f4/2 a3 -/3'), (3,75,'e3 a2 c#3/2 b2 a2'),
        (1,76,'f3/2 g3/2 d3/2'),(3,76,'d3/2 c3 d3/2 a2'), (1,77,'a3/2 e3/2 g3/2'),
        (3,79,'a2/2 g2/2 a2 g2'),(3,78,'d2/2 a2 d3 b2/2'),(1,79,'c#3/2 d3/2 c#3/2')])
    a=music.play(s,bars)
    # Bring the hand currently carrying the spring into the foreground.
    for n in a['notes']:
        q=n[10]
        if 96<=q<120:n[3]+=4 if n[9]==[2,3,0,1][int((q-96)/6)] else -2
        if q>=216 and n[9]>=2:n[3]-=4
    return s,a
