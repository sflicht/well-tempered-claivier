"""Five Windows. The reach to G, its refusal, and a longer reach to C."""
from math import sin,pi
import paths,stay
from score import decode,seconds_at,tempo_points,names

bars=[b[:] for b in stay.bars]
levels=[v[1:] for v in stay.touches]
def put(j,s='',a='',t='',r='',b='',touch=None):
    bars[j-1]=[s,a,t,r,b]
    if touch:levels[j-1]=list(touch)
# In the major the melody only rises as far as the sixth. C6 is reserved.
put(19, 'eb5/2 g5/2 f5/2', 'g4/2 c5/4', 'c4 bb3 c4 eb4 f4/2', '', 'c3/4 ab2/2')
put(20, '~/2 ~/0.5 eb5/0.5 d5 eb5 f5', 'ab4/3 f4 bb4/2', 'd4/2 c4/2 -/2', '-/2 ab3/2 -/2', 'bb2/2 f3/2 eb3 d3')
# First refusal. Exchange the first three notes and let the small turn in
# bar 24 begin running. The top loses courage at the top of the fourth.
put(27, 'c5/3 d5 eb5 c5', 'eb4/2 g4/3 f4', '-/4 c4/2', 'g3 ab3 g3/2 f3/0.5 eb3/0.5 d3/0.5 c3/0.5', 'eb3/2 c3/2 ab2/2')
put(28, '~/2 bb4 ab4 g4/2', 'f4/3 eb4 d4/2', 'c4/3 bb3 b3/2', '', 'ab2/2 g2 f2 g2/2')
put(29, '', 'eb4 d4/0.5 c4/0.5 d4/0.5 eb4/0.5 f4 d4/2', 'c4/2 b3/3 g3', '', 'g2/6')
# Keep the bass answer at mm. 30–31. In the earlier setting the highest
# register was already spent here. Now go down by fifths in the shadows.
put(32, '', 'g4/3 a4 bb4 g4', 'd4/2 c4/2 d4/2', 'bb3/2 a3/2 g3/2', 'bb2 d3 f3/0.5 eb3/0.5 d3/0.5 c3/0.5 bb2 d3', (0, 61, 48, 44, 53))
put(33, '', 'eb5/2 d5 c5 bb4 g4', 'eb4/2 f4/0.5 eb4/0.5 d4/0.5 c4/0.5 eb4/2', 'g3/2 ab3/2 -/2', 'c3/2 f3/2 g2 c3', (0, 64, 52, 45, 55))
put(34, '', 'ab4/3 bb4/0.5 c5/0.5 db5 c5', 'c4/2 -/2 f4/2', 'f3/2 f3/0.5 g3/0.5 ab3/0.5 bb3/0.5 ab3/2', 'f2/2 db3/2 bb2 ab2', (0, 60, 51, 53, 55))
put(35, '', 'd5/2 c5 bb4 ab4 f4', 'f4/2 eb4/0.5 d4/0.5 c4/0.5 bb3/0.5 d4/2', '', 'bb2/3 c3 d3 bb2', (0, 63, 55, 0, 55))
put(36, '', 'g4/2 f4 eb4 d4 c4', 'bb3/2 ab3 c4 b3 g3', '', 'eb3/2 f3/2 g2/2', (0, 57, 52, 0, 55))
put(37, '', 'b3/2 -/2 -/2', 'g3/2 f3 eb3/0.5 d3/0.5 c3 d3', '', 'g2/3 ab2 g2 f2', (0, 52, 54, 0, 48))
put(38,'','-/4 eb4/2','c3/3 d3 eb3 c3','','eb2/2 f2/2 c2/2',(0,44,57,0,45))
put(39, '', 'f4 eb4/0.5 d4/0.5 eb4/2 d4 c4', 'ab3/2 g3 ab3 f3/2', '', 'f2/2 c3/2 ab2/2', (0, 54, 47, 0, 45))
put(40, '', 'b3/3 - g4/2', 'g3/2 -/4', '', 'g2/3 -/3', (0, 48, 42, 0, 45))
# Second attempt, piano, in the voice which opened. The leap to G is
# interrupted by the tenor. The turn passes from player to player.
put(41,'','c5/3 d5 eb5 c5','eb4/2 d4 c4/0.5 b3/0.5 c4 g3','','c3/2 f3/2 eb3/2',(0,55,46,0,47))
put(42, '', '~/2 b4/2 -/2', 'd4/2 g4/3 f4', '-/2 b3/0.5 a3/0.5 b3 d4 b3', 'g2/2 f3/2 d3/2', (0, 56, 58, 44, 52))
put(43,'','-/4 c5/2','eb4/3 d4/0.5 c4/0.5 d4/0.5 eb4/0.5 f4','g3/2 c4/2 ab3/2','c3/3 bb2 ab2 f2',(0,56,59,47,54))
put(44, '', '~/2 bb4/3 ab4', 'f4/2 d4 eb4 f4/2', 'd4/2 bb3/2 -/2', 'bb2/2 ab2/2 d3/2', (0, 60, 55, 50, 57))
put(45, '-/4 bb4/2', 'g4/3 ab4/0.5 bb4/0.5 g4/2', 'eb4/2 d4/0.5 c4/0.5 bb3 eb4/2', '', 'eb3/2 f3/2 eb3/2', (62, 59, 51, 0, 59))
put(46, 'eb5/3 f5 g5 eb5', 'g4/2 c5/2 bb4/2', 'eb4/2 f4/2 d4/2', 'c4 bb3/0.5 ab3/0.5 f3/2 -/2', 'c3/2 ab2/2 bb2/2', (65, 55, 50, 55, 61))
put(47, '~/2 d5/2 c5/2', 'a4/2 f4/2 bb4/2', 'f4/2 d4/2 e4/2', 'c4/2 ab3/2 g3/2', 'f2/2 bb2/2 c3/2', (69, 61, 55, 49, 62))
# The very same shape, a fourth higher. Now the top finally clears it.
put(48, 'f5/3 g5 ab5 f5', 'ab4/3 bb4 c5/2', 'c4/2 f4/2 c4 f4', 'f3/2 ab3/0.5 bb3/0.5 g3/0.5 f3/0.5 f3 ab3', 'ab2/2 db3 c3 f2/2', (72, 59, 54, 58, 65))
put(49, 'c6/6', 'f5/2 ~/0.5 eb5/0.5 db5 c5 bb4', 'ab4/2 f4/3 -', 'db4/3 bb3 ab3/2', 'db2/3 f2 ab2 bb2', (77, 66, 54, 55, 68))
put(50, '~/2 bb5 ab5 g5 f5', 'e5/2 f5/2 c5/2', 'g4/2 f4/2 eb4/2', 'bb3/2 c4/2 -/2', 'c3/2 f3 eb3 c3/2', (70, 63, 56, 52, 63))
put(51, 'eb5/3 d5 c5 bb4', 'ab4/2 f4/2 g4/2', 'c4/2 ab3/2 eb4/2', '', 'c3/2 f3/2 eb3/2', (64, 57, 52, 0, 58))
put(52, 'ab4/3 g4 f4 eb4', 'f4/2 d4/2 c4/2', 'c4/2 f3/2 -/2', '', 'f2/2 b2/2 c3/2', (60, 55, 47, 0, 55))
put(53, 'd4/3 - g4/2', 'b3/3 -/3', 'g3/2 -/4', '', 'g2/3 -/3', (49, 44, 44, 0, 48))
for j in range(11,27):
    levels[j-1]=[v-4 if v else 0 for v in levels[j-1]]
for j in range(27,32):
    levels[j-1]=[v-5 if v else 0 for v in levels[j-1]]
# Arc without per-beat accelerations. Silence in the two bars before
# each return keeps counting at almost exactly the prevailing tempo.
tempi=[(0,120),(1.5,120),(2,68),(3,69),(15,71),(26,68),(28,67),(35,71),(48,73),
    (60,72),(68,70),(71,70),(84,73),(88,72),(95,76),(102,77),(108,73),(116,68),(120,67),
    (126,70),(132,73),(140,74),(143,71),(144,64),(146.5,63),(149,67),(154,68),(157,64),
    (159,63),(165,65),(170,62),(174,58),(179,54),(180,48),(183,46)]
themes=[(1,2,7,'The opening'),(0,32,7,'In the soprano'),(4,45,6,'In E-flat'),
        (0,77,5,'First interruption'),(4,87,6,'In the bass'),(1,119,5,'Second interruption'),
        (0,134,5,'In E-flat'),(0,140,8,'In F minor'),(0,158,7,'As at first')]
marks=[(0,'One voice'),(27,'G over A-flat'),(45,'The answering bass'),(77,'The first refusal'),
       (87,'Down by fifths'),(119,'A second try'),(134,'Above the turn'),(144,'C over D-flat'),(158,'The return'),(174,'An open fifth')]

def build():
    meta=stay.score()['metadata']
    meta.update(bpm=69,tempo_map=[[t,v,'ramp']for t,v in tempi],markers=[dict(t=t,label=l)for t,l in marks])
    entries=[dict(voice=i,t=t,label=l)for i,t,d,l in themes]
    s=dict(metadata=meta,voices=decode(bars),subject_entries=entries)
    pts=tempo_points(meta)
    def t(q):return seconds_at(q,pts)
    notes=[]
    for i,line in enumerate(s['voices']):
        for j,n in enumerate(line['events']):
            q,d,p=n['t'],n['d'],n['p']
            level=levels[int(q//3)][i]
            assert level,(i,q)
            head=any(v==i and a<=q<a+l for v,a,l,z in themes)
            v=level+1.45*sin(q*.68+.45*i)
            v+=1.6 if q%3==0 else -2 if q%1 else 0
            if d<.5:v-=3
            if i==4 and q%3:v-=1.8
            if p>80:v-=2
            if i==0 and q in [27,144,162,174]:v+=3
            if i==1 and q==6:v+=3
            lag=.0045*(2-i)+.004*sin(q*1.25+i)-.006*head
            if i==0 and q in [27,144,162,174]:lag+=.015
            gate=[.992,.988,.978,.953,.959][i]
            if d<.5:gate=.939
            if q+d in [15,45,69,87,109,118,157,174]:gate=.91
            if d>=1.5:gate=.994
            if q==180:gate=.971
            n.update(v=round(v),gate=gate)
            start=max(0,t(q)+lag)
            notes.append([round(start,6),round(start+gate*(t(q+d)-t(q)),6),p,n['v'],0,0,1,
                          [.25,.12,0,-.12,-.23][i],0,i,q,int(head),d])
    pedal=[[l,r,min(.77,x)]for l,r,x in stay.pedal() if l<81 or l>=159]
    for q in range(81,159,1):
        if q in (109,110,118,157):continue
        pedal.append([q+.025,q+.953,.91 if q>=141 else .62])
    a=dict(p='stay',edition='In tempo',scoreTime=t(183),seconds=t(183)+4.45,room=[.23,2.65,-.1],meter=3,
        notes=sorted(notes),voices=names,end=183,pedal=sorted(pedal),ring=[144,165,174],
        clock=[round(t(x/2),6)for x in range(367)],entries=entries,cues=marks,changes=[],title='Five Windows',composer=meta['composer'])
    return s,a
