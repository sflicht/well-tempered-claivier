"""Five Windows, second setting · In C minor
Five continuous parts in C minor. Durations after / count quavers, ~ ties.
Each bar is written separately. The numbers refer to bars of the manuscript.
"""
from math import sin,pi
from score import decode,seconds_at,tempo_points,names
# Soprano | Alto | Tenor | Baritone | Bass. Omitted fields are rests.
bars=[]
def bar(j,s='',a='',t='',r='',b=''):
    assert len(bars)==j-1
    bars.append([s,a,t,r,b])
# The head of I. Keep the G, lower E. Let the two lowest voices
# fill the gap in the tune in bar seven.
bar(1,a='-/4 g4/2')
bar(2,a='c5/3 d5 eb5 c5',b='c3/4 g3 ab3')
bar(3,a='g5/2 f5/2 eb5 d5',t='-/2 d4 b3 c4 b3',b='b2/4 g3 f3')
bar(4,a='eb5/3 d5 c5 bb4',t='c4/3 g3 eb4 d4',b='bb2/4 c3 g3')
bar(5,a='c5/2 f5/3 eb5',t='eb4/2 d4 c4 d4 c4',b='a2/4 f3/2')
bar(6,a='d5 c5/3 bb4 ab4',t='f4/2 eb4/2 f4/2',b='ab2/2 c3 ab2 f2/2')
bar(7,a='g4/2 -/2 g4/2',t='eb4/3 d4 c4 bb3',r='-/2 g3 f3 eb3 g3',b='g2/4 c3/2')
bar(8,a='a4/2 d5/3 c5',t='c4/2 a3/2 f#3/2',r='d3/2 f#3/2 -/2',b='f#2/4 d2/2')
bar(9,s='-/4 d5/2',a='b4/2 a4 g4 f4/2',t='g3/2 d4/2 b3/2',b='g2/3 a2 b2 g2')
# A deceptive arrival. A seventh above the new bass takes almost
# two beats to let go. The answer has to wait until the next bar.
bar(10,s='g5/3 f5 eb5 d5',a='eb4/2 c5/2 g4/2',r='c4/2 eb4/0.5 d4/0.5 c4 bb3/2',b='ab2/4 c3/2')
bar(11,s='c5/2 -/2 c5/2',a='ab4/2 g4 f4 eb4/2',t='f4/2 eb4/2 c4/2',r='c4/2 bb3/2 -/2',b='f2/2 g2/2 ab2/2')
bar(12,s='f5/3 g5 ab5 f5',a='ab4/2 c5/2 f4/2',t='c4/3 bb3 ab3/2',b='d3/2 f3/2 d3/2')
bar(13,s='bb5/2 ab5 g5 f5 eb5',a='g4/2 -/2 bb4/2',t='eb4/4 ab4/2',r='-/2 c4/2 -/2',b='eb3/6')
bar(14,s='ab5/3 g5 f5 eb5',a='c5/2 f4/2 bb4/2',t='f4/2 c4/2 -/2',b='c3/2 ab2/2 bb2/2')
bar(15,s='d5/2 f5/3 eb5',a='bb4/2 ab4/3 g4',t='f4/2 d4 eb4 f4/2',r='bb3/2 -/4',b='bb2/6')
bar(16,s='eb5/4 -/2',a='g4/2 bb4/2 eb5/2',t='eb4/2 f4 g4 f4 eb4',b='eb3/3 f3 g3 eb3')
# The bass takes up the leap in the relative major. Let the top voice
# enter after it. The subject dissolves into a continuous descent.
bar(17,s='-/2 f5/3 g5',a='d5/2 c5/2 bb4/2',t='f4 ab4 c4 d4 c4 bb3',b='bb3/2 ab3/2 g3 f3')
bar(18,s='ab5 g5/3 f5 eb5',a='c5/2 bb4/2 g4/2',t='eb4/3 d4 c4 bb3',b='eb3/2 g3/2 c3/2')
bar(19,s='eb5/2 g5/2 c6/2',a='g4/2 c5/3 bb4',t='c4 bb3 c4 eb4 f4/2',r='-/4 c4/2',b='c3/4 ab2/2')
bar(20,s='bb5/3 ab5 g5 f5',a='ab4/2 c5/2 bb4/2',t='f4/3 eb4/2 -',r='d4/2 c4/2 -/2',b='bb2/2 ab2/2 eb3 d3')
bar(21,s='g5/2 eb5/2 c5/2',a='bb4/3 ab4 g4/2',t='eb4 f4 g4 f4 eb4/2',r='-/4 g3/2',b='c3/2 bb2/2 c3/2')
# The little turn starts in the alto, then finds its way down the keyboard.
bar(22,s='f5/3 eb5 d5 c5',a='ab4/2 g4/0.5 f4/0.5 g4 f4/2',t='c4/3 bb3/3',b='ab2/2 f2/2 bb2/2')
bar(23,s='bb4/2 -/4',a='g4/2 bb4/3 ab4',t='eb4/3 f4 d4 c4',r='bb3/2 g3/2 f3/2',b='g2/2 eb3/2 d3/2')
bar(24,a='g4/2 -/4',t='eb4/2 g4 f4/0.5 eb4/0.5 d4 c4',r='eb3/3 d3 f3/2',b='c3/2 bb2/2 ab2/2')
bar(25,a='-/4 eb4/2',t='b3/3 ab3/0.5 b3/0.5 c4 g3',r='d3/2 g3 f3 eb3/2',b='g2/3 ab2 g2 f2')
bar(26,s='-/4 g4/2',a='ab4/3 g4/0.5 f4/0.5 eb4 d4',t='c4/2 -/4',r='f3/2 c4/2 b3/2',b='f2/2 ab2/2 g2 f2')
bar(27,s='c5/3 d5 eb5 c5',a='eb4/2 g4/3 f4',t='-/4 c4/2',r='g3 ab3 g3/0.5 f3/0.5 g3/0.5 f3/0.5 eb3/2',b='eb3/2 c3/3 g2')
bar(28,s='ab5/2 g5/2 f5/2',a='c5/3 bb4 ab4/2',t='eb4/4 c4 d4',b='ab2/2 eb3/2 f3/2')
bar(29,s='eb5/3 d5 c5 b4',a='g4/2 f4/2 g4/2',t='c4/2 -/2 d4/2',r='c3/2 b2/2 -/2',b='g2/6')
bar(30,s='c5/2 -/4',a='eb4/3 d4 c4 bb3',t='-/2 g3/3 eb3',b='c3/3 d3 eb3 c3')
# For the first time the bass plays both opening bars in C minor.
# Its descending answer is still in progress when the soprano enters.
bar(31,s='-/5 d5',a='b3/2 -/2 g4 f4',t='-/2 d4/2 -/2',b='g3/2 f3/2 eb3 d3')
bar(32,s='g5/3 a5 bb5 g5',a='bb4/2 c5/3 bb4',t='d4/2 f4/2 g4/2',b='bb2/2 a2/2 eb2/2')
bar(33,s='d6/2 c6/2 ~/0.5 bb5/0.5 a5',a='f#4/2 d5/2 c5/2',t='a3/2 f#4/3 eb4',r='d3/3 c4/0.5 bb3/0.5 a3/2',b='d2/4 f#2/2')
bar(34,s='bb5/3 a5 g5 f5',a='d5/2 -/2 g4/2',t='bb3/2 c4/2 bb3/2',r='g3/2 -/4',b='g2/2 f2/2 eb2/2')
bar(35,s='eb5/2 d5/2 c5/2',a='g4/2 f4/2 eb4/2',t='c4/2 -/4',r='-/2 ab3/2 c4/2',b='c3/2 bb2/2 f2/2')
bar(36,s='b4/3 c5 d5 f5',a='g4/2 d4 eb4 g4/2',t='d4/2 -/2 b3/2',b='g2/2 b2 a2 g2/2')
# A turn in the soprano leads into a quieter answer.
bar(37,s='eb5/4 ~ g5/0.5 f5/0.5',a='g4/2 c5/4',t='c4/2 eb4/2 -/2',r='-/2 g3/2 ab3/2',b='c3/4 f2/2')
bar(38,s='eb5 d5/3 d5/0.5 eb5/0.5 f5',a='b4/3 c5/0.5 d5/0.5 b4/2',t='g4/2 -/2 f4/2',r='-/2 d4/2 -/2',b='b2/3 g2/3')
bar(39,s='d5 c5/3 -/2',a='ab4/2 g4/2 eb4/2',t='f4 eb4/3 c4/2',r='-/4 ab3/2',b='ab2/2 c3/2 f2/2')
bar(40,s='-/4 g4/2',a='d4/2 f4/2 b3/2',t='b3/2 d4/2 g3/2',r='-/4 d3/2',b='g2/4 f2/2')
# The bass resolves to E-flat. Starting in bar 42 the chromatic steps
# of the beginning spread out while the high G stays put.
bar(41,s='c5/3 d5 eb5 c5',a='g4/3 f4 g4/2',t='-/2 eb4/0.5 c4/0.5 b3 c4 g3',b='eb2/3 g2 c3/2')
bar(42,s='g5/6',a='~/2 eb4/2 -/2',t='~/2 c4/2 eb4 c4',b='c2/3 eb3 f3 g3')
bar(43,s='~/2 f5/3 eb5',a='g4/2 ~/2 f4/2',t='b3/3 d4 c4 ab3',b='b2/4 ab2/2')
bar(44,s='d5/4 -/2',a='f4/3 g4 ab4 f4',t='g3/2 d4/2 c4 b3',b='b2/3 d3 g2/2')
bar(45,s='-/2 g5/3 f5',a='eb4/2 eb5/4',t='c4/2 ~/2 g3/2',r='-/2 g3/2 -/2',b='bb2/4 c3/2')
bar(46,s='eb5/2 d5/2 c5 bb4',a='bb4/2 f4/2 g4/2',t='g3/2 bb3/3 eb4',b='bb2/3 c3 eb3/2')
bar(47,s='c5/4 f5/2',a='f4/2 -/2 c5/2',t='eb4/2 d4 c4 eb4/2',r='c4/2 a3/2 f3/2',b='a2/4 -/2')
bar(48,s='~/2 g5 ab5 g5 f5',a='a4/2 c5/4',t='c4/2 f4/2 eb4 d4',b='a2/2 f3/2 c3/2')
bar(49,s='ab5/4 ~/2',a='f5/3 eb5 d5 c5',t='c4/4 f4/2',r='-/2 ab3/2 bb3/2',b='ab2/3 c3 bb2 ab2')
bar(50,s='~/2 g5/2 f5/2',a='d5/4 c5/2',t='f4/3 d4 eb4 f4',r='b3/2 c4 b3 c4/2',b='g2/4 c3/2')
# The expected F-sharp is lowered to F. One D-flat changes the destination.
bar(51,s='f5/2 ab5/4',a='db5/3 c5 db5 eb5',t='ab4/3 f4 ab4/2',r='ab3/2 f3/3 ab3',b='f2/3 ab2 db3/2')
bar(52,s='g5/2 -/4',a='eb5/2 d5/3 c5',t='-/2 g4/2 f4/2',r='c4/2 b3/2 -/2',b='g2/6')
bar(53,s='-/4 g4/2',a='b4/2 -/4',t='d4/3 c4 b3/2',r='g3/6',b='~/3 d3 f2/2')
# Almost the first bar. Now there is somebody to answer in the rest.
bar(54,s='c5/3 d5 eb5 c5',a='-/2 g4/2 -/2',t='eb4/3 f4 g4/2',b='c3/4 bb2/2')
bar(55,s='g5/2 f5/2 eb5 d5',a='c5/2 ab4/3 f4',t='eb4/2 f4/2 c4/2',r='-/2 c4/2 -/2',b='ab2/2 f2/2 ab2/2')
bar(56,s='c5/6',a='g4/3 f4/2 eb4',t='eb4/2 c4/3 ab3',r='g3/3 ab3/2 -',b='g2/2 f2/4')
bar(57,s='~/3 b4/3',a='-/2 f4/2 g4/2',t='d4/2 eb4/0.5 d4/0.5 g3 d4/2',r='g3/2 -/4',b='g2/6')
bar(58,s='c5/3 bb4 ab4/2',a='eb4/2 f4/4',t='c4/6',r='g3/2 ab3/3 f3',b='c3/4 f2/2')
bar(59,s='g4/6',a='d4/4 eb4/2',t='b3/2 -/4',r='-/2 g3/2 -/2',b='g2/4 c3/2')
# The pickup again. Where the fourth should rise there is only its echo.
bar(60,s='~/3 -/3',a='~/2 d4/2 c4/2',r='-/2 g3/4',b='~/6')
bar(61,a='~/6',t='g3/6',b='c2/6')

# Timing and balance. Left to right, one row per bar. Pace in quarters/minute,
# then the five touches. As the low melody takes over, let the top retreat.
playing = """
138 00 54 00 00 00
 65 00 62 00 00 48
 67 00 67 49 00 51
 73 00 63 53 00 53
 70 00 64 51 00 54
 73 00 62 54 00 54
 68 00 53 58 49 51
 71 00 62 50 49 52
 63 57 56 48 00 51
 56 69 46 00 48 58
 66 57 57 46 46 54
 72 64 52 47 00 54
 74 67 52 51 46 55
 76 64 51 51 00 51
 68 60 51 50 46 52
 65 56 55 52 00 62
 76 59 56 50 00 64
 77 65 57 52 00 59
 72 69 57 55 48 56
 73 65 56 50 51 59
 76 63 53 54 45 52
 73 60 51 48 00 54
 64 53 53 51 48 49
 58 00 46 58 47 47
 64 00 47 56 46 51
 67 54 58 48 50 51
 73 61 51 48 55 49
 77 66 53 50 00 53
 71 59 55 49 47 53
 64 54 55 48 00 65
 72 54 48 52 00 68
 78 66 53 51 00 57
 77 71 56 54 51 58
 80 69 52 55 52 59
 81 63 51 55 54 63
 78 64 59 49 00 63
 74 65 57 51 50 58
 76 65 61 55 50 62
 69 58 56 54 51 59
 58 49 50 48 44 50
 64 56 45 50 00 49
 57 67 46 50 00 52
 62 58 50 53 00 55
 65 57 57 51 00 56
 66 64 56 47 51 55
 69 62 58 52 00 58
 71 64 56 54 50 60
 74 68 58 56 00 63
 66 73 63 56 55 64
 55 66 54 53 54 63
 61 65 62 50 49 61
 54 59 57 48 50 57
 47 46 47 46 46 43
 58 52 44 46 00 45
 55 60 45 42 40 48
 58 54 47 44 41 44
 53 50 44 43 42 44
 50 52 45 43 37 46
 46 53 43 38 38 42
 39 00 42 00 39 00
 34 00 00 36 00 40
"""
touches=[list(map(int,v.split()))for v in playing.strip().splitlines()]
assert len(touches)==len(bars)
marks=[(0,'One voice'),(27,'Over A-flat'),(45,'The bass sings'),(69,'Below the tune'),
       (87,'The whole leap'),(123,'The long G'),(144,'The seventh'),(158,'The return'),(174,'An open fifth')]
themes=[(1,2,7,'In the alto'),(0,32,7,'In the soprano'),(4,45,6,'In E-flat'),
        (0,77,7,'The wider leap'),(4,87,6,'In the bass'),(0,92.5,6.5,'In G minor'),
        (0,119,10,'A note held over'),(0,158,7,'As at first')]

def score():
    tempi={3*i:v[0]for i,v in enumerate(touches)}
    tempi.update({1.5:138,2:58,4.5:71,6.5:65,9.5:75,15.5:77,26.5:54,
        28:62,31:69,38:79,43:72,46:73,55.5:67,65:73,68.5:59,
        70:68,75.5:64,84:72,86.5:56,88.5:77,92.5:69,96.5:73,98.5:82,
        107.5:70,114:73,118.5:49,119:57,121:70,124:62,126.5:66,
        132.5:63,134:72,140:77,143.5:62,146:58,147.5:49,148:60,
        150.5:54,152.5:51,156.5:42,157:34,158:50,160:62,161.5:51,
        164:56,169:46,170:42,173.5:45,175:43,179.5:29,183:30})
    credit='After Sam and Claude, Fugue I of The Well-Tempered clAIvier'
    meta=dict(title='Five Windows',subtitle='In C minor, for five voices',composer=credit,
        key='C',mode='minor',meter=[3,4],bpm=65,tempo_text='Cantabile, una voce',
        tempo_map=[[q,v,'ramp']for q,v in sorted(tempi.items())],
        markers=[dict(t=q,label=label)for q,label in marks])
    return dict(metadata=meta,voices=decode(bars),subject_entries=[dict(voice=i,t=q,label=t)for i,q,d,t in themes])

def pedal():
    strokes=[]
    for j in range(1,62):
        changes=[0,1,2]
        if j in {1,13,15,30,37,41,42,53,57,61}:changes=[0]
        if j in {2,3,4,5,8,10,16,19,24,25,26,27,29,31,33,40,43,44,45,46,47,49,50,54,59}:changes=[0,2]
        if j in {6,11,23,32,48,55,56,58,60}:changes=[0,1]
        if j in {25,32,38,51,57}:changes=[0,1.5]
        if j==1:changes=[2]
        if j==53:changes=[0,1.5,2]
        depth=.83 if j<=40 else .92
        if j in {2,10,41,42,49,55,59,60,61}:depth=.975
        if j in {24,25,27,28,31,35,37,38,46}:depth=.71
        for a,b in zip(changes,changes[1:]+[3]):
            strokes.append([3*(j-1)+a+.03,3*(j-1)+b-.045,depth])
    return strokes

def perform(s):
    pts=tempo_points(s['metadata'])
    def time(q):return seconds_at(q,pts)+.017*sin(2*pi*q/3)-.008*sin(pi*q)
    notes=[]
    for i,voice in enumerate(s['voices']):
        line=voice['events']
        for j,n in enumerate(line):
            q,p,d=n['t'],n['p'],n['d']
            idx=int(q//3)
            touch=touches[idx][i+1]
            assert touch,(i,q)
            solo=any(k==i and a<=q<a+l for k,a,l,t in themes)
            accent=1.7 if q%3==0 else -2.8 if q%1 else -.8
            if j and line[j-1]['p']+5<=p:accent+=1.4
            if d>=2:accent+=1.5
            if d<.5:accent-=3.5
            if p>77:accent-=1.8
            if i==4 and q%3:accent-=1.4
            if i==4 and 145<=q<=148:accent-=4
            if q in [2,26,77,119,158]:accent-=1
            if (i,q) in [(0,27),(0,123),(0,144),(0,162),(1,150),(4,87),(1,6)]:accent+=3
            if q>=174:accent*=.6
            tone=1.9*sin((.67*q-.4)+.68*i)+1.2*sin(.23*q+1.2*i)
            n['v']=v=round(touch+accent+tone)
            lag=[.014,.009,.007,-.003,-.009][i]+.008*sin(1.7*q+.8*i)
            if solo:lag-=.007
            if q%1==.75:lag+=.011
            if (i,q) in [(0,27),(0,54),(0,81),(0,96),(0,123),(0,144),(0,162),(0,174),(1,150)]:lag+=.027
            if q in [27,120,144,150,162,171,180]:lag+=(2-i)*.004
            t=max(0,time(q)+lag)
            dur=time(q+d)-time(q)
            gate=[1.012,1.004,.991,.974,.969][i]
            if d<.5:gate=.968
            if j+1==len(line) or line[j+1]['t']>q+d:gate=.94
            if q+d in (21,45,69,87,119,158,174):gate=.90
            if q>=174:gate=.976
            n['gate']=gate
            notes.append([round(t,6),round(t+gate*dur,6),p,v,0,0,1,[.25,.12,0,-.12,-.23][i],0,i,q,int(solo),d])
    end=len(bars)*3
    return dict(p='stay',edition='cantabile',scoreTime=time(end),seconds=time(end)+4.7,ring=[123,144,165,174],room=[.24,2.67,-.11],meter=3,
        notes=sorted(notes),voices=names,end=end,pedal=pedal(),clock=[round(time(x/2),6)for x in range(end*2+1)],
        entries=s['subject_entries'],cues=marks,changes=[],title='Five Windows',composer=s['metadata']['composer'])
