"""XVIII. Carry the question of XVII through the night.

A-flat and G-sharp sound on the same piano key. The prelude turns
the answering C into a B. The fifth voice at dawn restores the C.
"""
from pair17 import source,writer
from render_music import seconds_at,tempo_points,temperament_offsets
from math import sin,pi

def night():
    s=source('18p')
    b=writer(s)
    # The knocks move from the upper hand to the lower, then into the bass.
    # Their empty spaces gradually fill with a second, singing voice.
    b(1,None,None,'-/4 - c#4/1.5 b3/1.5')
    b(2,None,'f#4 - f#4 - e4/2 -/2','- d#4/1.5 c#4/1.5 b3 a3 g#3/2')
    b(3,None,'e4/2 - f#4 e4/2 -/2','c#4/2 b3/2 g#3/2 -/2')
    b(4,None,'g#4/2 f#4/2 e4/2 d#4/2','b3 - b3 - c#4/2 -/2')
    b(5,None,'e4/2 d#4 c#4 b3/3 -','c#3 - c#3 - d#3/2 -/2')
    b(6,'a#4 - a#4 - g#4/3 f#4','d#4/4 b3/2 c#4/2','f#3/2 g#3/2 -/4')
    b(7,'a#4 - a#4 - d#5/4','c#4/2 d#4/2 f#4/2 g#4 f#4')
    b(8,'~/2 c#5/2 b4/3 a#4','f#4 - f#4 - d#4/2 -/2','-/4 b3/2 c#4/2')
    b(9,'a#4/2 g#4/2 f#4/4','c#4/3 b3 d#4/4','-/4 f#3 - f#3 -')
    b(10,'g#4/4 a#4/4','e4/4 c#4/2 -/2','g#3/4 f##3/2 -/2')
    # With all those doors open, a single player gets the full figure.
    b(11,None,None,'g#3/3 f#3 g#3/2 -/2')
    b(13,'b4/2 a#4/2 ~/2 g#4/0.5 a#4/0.5 b4','~/2 f##4/2 d#4 - d#4 -','-/4 f##3/4')
    b(14,'c#5/3 b4/0.5 a#4/0.5 b4/2 a#4/2','d#4/2 f##4/2 d#4/4',
      '~/4 g#3/2 f##3/2')
    b(15,None,'d#4/2 e4/2 f#4/4','g#3 - g#3 - c#4/2 -/2')
    b(16,None,'g#4/3 f#4 e4/2 c#4/2','b3/5 g#3/3')
    b(17,None,'c#4/2 d#4/2 f#4/4','g#3/2 f#3/2 f#3/2 c#4/2')
    b(18,None,'f#4/2 d#4/2 e4/4','d#4/2 c#4/2 b3/2 c#4/2')
    b(19,None,'d#4 - d#4 - b3/2 -/2','a#3/2 f#3/2 -/4')
    return s

def fugue():
    s=source('18f')
    b=writer(s)
    # The Phrygian and Aeolian watches keep the same opening stance.
    # The long pedal answers the three taps of the prelude.
    b(13,'d#5/4 e5/5 d#5/0.5 c#5/0.5 d#5 e5',None,None,
      'g#3/2 d#4/2 c#4/2 b3 a3 -/2 c#4/2')
    b(14,'e5/4 d#5/4 c#5/2 d#5/2','g#4/2 f#4 e4 f#4/2 f#4/2 a4/4',None,
      'b3/4 a3/2 b3/2 f#3/4')
    b(17,None,None,'g#3/4 e3/2 b3/2 f#3/4')
    b(20,None,'b4/4 ~/2 a#4 b4 a#4/2 b4/2',None,'g#3/4 b3/2 c#4/2 d#4/4','e3/4 -/8')
    b(21,None,'b4/4 c#5/4 d#5/4','g#4/4 f#4/2 -/2 b4/4','g#3/2 d#3/2 a#3/4 g#3/4')
    b(22,None,'b4/2 c#5 b4 g#4/2 f#4/2 b4/2 a#4/2')
    b(23,'d#5/2 c#5/2 b4/3 c#5/0.5 b4/0.5 a#4/4','f#4/4 g#4/2 f#4/2 e4/4')
    b(24,None,None,'b3/3 a#3 g#3/2 a#3/2 b3/4')
    # Just before the cock crows for the second time, make the high
    # answer hang above the bass below the threshold.
    b(29,None,'d#4/2 c#4/2 -/8')
    b(31,None,None,'g#4/4 ~/2 b4/2 g#4/4',None,'c#3/2 g#2/2 b2/4 e#3/4')
    b(32,None,None,None,None,'b2/2 f#3/2 c#3/2 b2/2 a#2/4')
    b(35,None,None,None,None,'f#3/4 -/8')
    b(37,None,'g#4/4 f#4/2 e#4/2 d#4/2 f#4/2')
    b(38,None,None,'d#4/2 c#4/2 a#3/2 g#3/2 a#3/4')
    # Leave three complete entries of the stretto in place. Let their
    # highest note die away before the last knock.
    b(41,None,'d#5/3 c#5 d#5/8')
    b(42,None,None,None,None,'b#2/4 a#3/4 b#2/4')
    b(44,'~/12',None,None,'g#3/4 f##3/4 a#3/4')
    b(45,'~/12',None,None,'a#3/2 b3/2 g#3/3 a#3 f#3/2 a#3/2')
    # Morning. The fifth voice carries on through the change of spelling.
    # The answering sigh first heard in XVII returns in the same register.
    b(46,None,'eb4/4 -/8')
    b(47,None,None,None,None,'-/4 eb3/4 f3/4')
    b(48,None,None,None,None,'g3/4 c4/6 bb3/2')
    # Delay the soprano entry two bars, allowing the earlier entries
    # to finish beneath the untransposed lullaby from XVII.
    for v in s['voices']:
        for n in v['events']:
            if n['t']>=288:
                n['t']+=12
                n['bar']+=2
    s['subject_entries'][-1].update(t=300,label='Dawn. The G in the soprano rises to A-flat')
    b(49,'-/4 db5/4 c5/4','eb4/2 f4/2 eb4/4 f4/2 eb4/2',None,
      'c4/4 bb3/4 ab3/4','ab3/4 g3/2 f3/2 eb3/4')
    b(50,'- eb5/3 db5/4 c5/2 bb4/2','ab4/4 f4/2 g4/2 ab4/2 g4/2',None,
      'c4/2 bb3/2 ab3/2 bb3/2 c4/2 db4/2','f3/4 bb2/4 eb3/4')
    b(51,None,'eb4/2 f4/2 g4/2 eb4/2 ab4/2 g4/2',None,
      'c4/2 bb3 c4 bb3/4 ab3/2 c4/2','c3/4 g2/2 f2/2 eb3/4')
    b(52,None,'f4/2 ab4/2 bb4/2 g4/2 f4/2 bb4/2',None,
      'db4/2 eb4/2 f4/2 db4/2 eb4/2 bb3/2','db3/4 bb2/4 eb3/4')
    b(53,None,'ab4/2 g4/2 f4/4 eb4/4',None,
      'c4/4 db4/4 bb3/4')
    b(54,None,'~/12')
    return s

night_pace=[(0,66),(15,66),(23,68),(35,68),(40,65),(48,66),(55,64),(58,67),(69,67),(75,64),(80,61)]
vigil_pace=[(0,104),(78,104),(85,101),(90,107),(143,108),(151,104),(156,111),
            (198,112),(205,108),(210,114),(244,115),(253,104),(264,102),
            (270,94),(275,94),(289,92),(297,90),(305,94),(313,94),(318,86),(324,84)]
night_cues=[(0,'A knock and a voice from XVII'),(20,'The watch in the bass'),
            (40,'BWV 61, the whole sentence'),(56,'A raised second'),(76,'Still outside')]
vigil_cues=[(0,'Evening · Phrygian'),(84,'Midnight · Aeolian'),(150,'Cockcrow · Dorian'),
            (204,'Morning · Mixolydian'),(228,'The three entries converge'),
            (252,'The last knock'),(270,'Daybreak · A-flat major'),
            (288,'The answering voice of XVII'),(300,'The soprano comes home')]
# First note of each group of three. Taps have their own duration and touch.
knocks=[(0,1),(4,1),(12,2),(16,2),(20,0),(24,0),(28,1),(34,2),
        (40,1),(50,1),(56,2),(72,1),(76,1)]

def play(key,s):
    pre=key=='18p'
    pace,cues=(night_pace,night_cues) if pre else (vigil_pace,vigil_cues)
    meter=4 if pre else 6
    meta=s['metadata']
    meta.update(bpm=pace[0][1],tempo_map=[[q,v,'ramp']for q,v in pace],
                markers=[dict(t=q,label=label)for q,label in cues])
    pts=tempo_points(meta)
    offsets=temperament_offsets('bach-lehman')
    def time(q): return seconds_at(q,pts)+.004*sin(2*pi*q/meter)+.002*sin(pi*q)
    hands=knocks if pre else [(e['t'],e['voice'])for e in s['subject_entries'] if 'door subject' in e['label'] and e['t'] in [86,104,116,142,152,170,196,206,262]]
    swell=([0,1,0,-2,-1,1,4,3,2,0,3,7,4,3,2,4,4,1,-2,-5] if pre else [
           0,1,-1,1,2,0,0,2,1,2,3,1,2,3,-3,
           -1,1,2,3,0,2,2,0,2,5,1,
           4,3,2,3,6,5,4,6,2,
           4,6,5,6,9,11,7,1,-3,-1,
           -3,1,-2,-5,-3,0,3,0,-5])
    notes=[]
    for i,voice in enumerate(s['voices']):
        line=voice['events']
        for j,n in enumerate(line):
            q,d,p=n['t'],n['d'],n['p']
            entry=False
            for e in s['subject_entries']:
                span=(10 if (e['t'],e['voice'])in hands else 18)
                if e['voice']==i and e['t']<=q<e['t']+span:entry=True
            accent=1.2 if q%meter==0 else .3 if q%2==0 else -.8 if q%1==0 else -2
            shape=1.8*sin(.64*q-.33*i)+.6*sin(2.1*q)
            lag=[.006,.005,.003,-.002,-.005][i]+.003*sin(1.7*q+i)
            if p>78:shape-=2
            if p<38:shape-=2
            if d<.5:shape-=1.8
            gate=.996 if d>=1 else .955
            base=([50,45,44,44] if pre else [50,47,47,47,46])[i]
            if entry:base+=9 if pre else 10
            for t,v in hands:
                if i==v and t<=q<=t+2:
                    if q==t or q==t+1:
                        gate=.49 if pre else .64
                        base=(47 if pre else 51)+(1.7 if t==q else -.4)
                        lag+=.005
                    elif q==t+2:
                        base=(51 if pre else 55)
                        gate=.934
            if pre:
                if i==2 and q<8:base+=10
                if q>=72:base-=3
            else:
                if q<18:base-=2
                if 252<=q<270:
                    if i==3:base+=3
                    if i==4:base-=4
                if q>=270:
                    gate=.998
                    if i==0 and 288<=q<300:
                        base=59
                        if q in [292,296,298,299]:base-=3
                        lag+=.009
                    if i==4 and q>=300:base+=2
                    if q>=318:base-=1
            if j+1<len(line):
                if line[j+1]['t']>q+d:gate=min(gate,.936)
                elif line[j+1]['p']==p:gate=min(gate,.88)
            v=round(base+accent+shape+swell[int(q//meter)])
            attack=max(0,time(q)+lag)
            release=attack+(time(q+d)-time(q))*gate
            n.update(v=v,gate=gate)
            notes.append([round(attack,6),round(release,6),p,v,offsets[p%12],0,1,(1.5-i)*.09,0,i,q,int(entry),d])
    end=meter*len(swell)
    pedals=[]
    for q in range(0,end,2):
        if not pre and q<252:continue
        if any(t<=q<t+2 for t,v in hands):continue
        if q>=end-meter and not pre:continue
        pedals.append([q+.02,q+1.95,.72 if pre else .81])
    if not pre:pedals.append([318.01,323.96,.9])
    return dict(p=key,edition='cantabile',title=meta['subtitle'],composer=meta['composer'],end=end,meter=meter,
                scoreTime=time(end),seconds=time(end)+4.25,room=[.233,2.53,-.12]if pre else [.20,2.28,-.08],
                pedal=pedals,notes=sorted(notes),voices=[v['name']for v in s['voices']],
                entries=s['subject_entries'],cues=cues,changes=[],clock=[round(time(i/2),6)for i in range(2*end+1)])
def build():
    return {k:(s,play(k,s)) for k,s in [('18p',night()),('18f',fugue())]}
