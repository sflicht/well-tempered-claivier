"""XVII. The unasked question.

The first two bars introduce a small line that the fugue can answer. It
returns after the silence at bar 36 and hands its ending to the tenor.
Both scores start from the checked-in pair by Sam and Claude. The guest
quotation in bars 25 and 26 of the fugue is J. S. Bach, BWV 862.
"""
from pathlib import Path
import os, re, json
from math import sin, pi
from render_music import tempo_points, seconds_at, temperament_offsets

def source(key):
    root=os.environ.get('CLAVIER_REPO')
    if root is None:
        root=next(p for p in Path(__file__).resolve().parents if (p/'tools/render_music.py').is_file())
    root=Path(root)
    f=root/(key+'.json')
    if not f.is_file():
        f=next((root/'cycle').glob(key[:2]+'-*/'+('prelude' if key.endswith('p') else 'fugue')+'.json'))
    score=json.loads(f.read_text())
    score.pop('literal_bars',None)
    return score

def writer(score):
    # Fields in score order. Quavers are implicit, /n specifies n quavers.
    # None preserves the original part, a dash rests and a tilde ties.
    num,den=score["metadata"]["meter"]
    span=num*4/den
    def bar(b,*fields):
        assert len(fields)<=len(score['voices'])
        for i,phrase in enumerate(fields):
            if phrase is None:continue
            q=span*(b-1)
            voice=score['voices'][i]
            first=[n for n in voice['events']if n['t']<q]
            rest=[n for n in voice['events']if n['t']>=q+span]
            if first and first[-1]['t']+first[-1]['d']>q:first[-1]['d']=q-first[-1]['t']
            for note in (phrase or f'-/{2*span}').split():
                k,_,d=note.partition('/')
                d=float(d or 1)/2
                if k=='~':
                    assert first[-1]['t']+first[-1]['d']==q,(b,i,q)
                    first[-1]['d']+=d
                elif k!='-':
                    letter,acc,octave=re.fullmatch('([a-g])(b|#{1,2}|)([1-6])',k).groups()
                    p=12*(int(octave)+1)+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[letter]+{'':0,'b':-1,'#':1,'##':2}[acc]
                    first.append(dict(t=q,d=d,p=p,spell=letter+{'':'','b':'es','#':'is','##':'isis'}[acc],bar=b))
                q+=d
            assert q==span*b,(b,i,phrase,q)
            voice['events']=first+rest
    return bar

def lullaby():
    s=source('17p')
    b=writer(s)
    # One half bar at the keyboard. Someone begins to sing before the tune.
    b(1,None,'-/6 - db5/2 c5/3','ab3/2 c4 eb3/2 ab3 ab3/2 f3 eb3/2 ab3')
    b(2,None,'- eb5/2 db5/3 c5/2 bb4 -/3',
      'ab3/2 c4 f3/2 ab3 eb3/2 f3 bb3/2 eb3','ab2/6 ab2/3 g2/3')
    # Keep the first verse intact. Take care of the last syllable.
    b(3,None,None,'ab3/2 c4 eb3/2 ab3 eb3/2 c4 eb3/2 c4')
    b(4,None,None,'ab3/2 db4 f3/2 ab3 f3/2 ab3 f3/2 ab3','db3/6 f2/6')
    b(5,None,'-/6 f4/2 g4 ab4/3','db4/2 f3 bb3/2 f3 ab3/2 bb3 bb3/2 db4','bb2/6 bb2/3 db3/3')
    b(6,None,'~/2 g4 ab4/3 g4/2 f4 eb4/3',
      'ab3/2 c4 eb4/2 c4 g3/2 bb3 eb3/2 g3')
    # In the second verse make a suspension of the end of every sentence.
    b(7,'ab4/4 bb4/0.5 c5/0.5 db5/0.5 eb5/0.5 ab5/4 g5/2',
      '~/3 f4/3 c5/2 bb4/0.5 ab4/0.5 bb4/3',
      'ab3/2 eb3 bb3/2 db4 eb3/2 ab3 f3/2 g3','c3/3 bb2/3 c3/3 eb3/3')
    b(8,'f5/3 eb5 db5/2 c5/3 ~/0.5 bb4/0.5 c5 db5',
      '~/2 ab4 f4/3 ~/2 g4 ab4/2 f4',
      'ab3/2 f3 db4/2 bb3 ab3/2 c4 f3/3','db3/6 f2/6')
    b(9,'bb4/4 c5/2 db5/2 eb5/2 f5/2',
      'f4/3 eb4/3 bb3/2 db4 eb4/3',
      'db4/2 f3 g3/2 bb3 g3/2 f3 ab3/3','bb2/6 eb3/2 db3 c3/3')
    b(10,'eb5/3 db5 c5/2 bb4/2 c5/0.5 db5/0.5 c5/0.5 bb4/0.5 ab4/0.5 g4/0.5 bb4',
      'ab4/2 g4 ab4/3 g4/2 f4/2 db4/2',
      'c4/2 eb4 ab3/2 c4 eb3/2 g3 bb3/2 g3','eb3/6 eb2/6')
    # The third verse begins in the alto. Its octave is answered by a
    # downward octave in the bass. Leave the quavers to the middle parts.
    b(11,'ab4/3 -/9',None,'c4/2 ab3 f3 ab3 c4 ab3/2 c4 eb4/2 c4','f3/3 f2/3 ab2/3 c3/3')
    b(12,'-/6 - db5/2 c5/3',None,'f3/2 bb3 f3/2 db4 f3 ab3 db4 ab3/2 f3','bb2/6 db3/3 f2/3')
    b(13,'- eb5/2 db5/3 c5/2 bb4 ab4/3','ab4/3 f4/3 e4/3 f4/3',
      'ab3/2 c4 g3/2 bb3 g3/2 c4 ab3/2 c4','c3/3 bb2/3 c3/3 f2/3')
    b(14,'~/2 g4 f4/3 -/3 - bb4/2','f4/2 eb4 db4/3 bb3/3 db4/3',
      'db4/2 bb3 f3/2 ab3 f3/2 ab3 g3/3','db3/3 bb2/3 db3/3 eb3/3')
    # Above the pedal the rocking hand slowly runs out. The final chord
    # holds no bass note of its own.
    b(15,'ab4/6 ab5/4 g5/2','c4/4 eb4/2 c5/2 bb4/2 g4/2',
      'ab3/2 f3 ab3/2 c4 eb4/2 c4 eb4/2 bb3')
    b(16,None,'ab4/3 f4/3 eb4/4 f4/2','ab3/3 db4/2 ab3 c4/3 ab3/3')
    b(17,None,'g4/3 -/3 f4/2 g4 ab4/3','g3/2 bb3 eb4/3 db4/3 c4/3')
    b(18,None,'~/3 ~/2 f4 g4/3 -/3','ab3/2 c4 ab3/3 g3/3 bb3/3')
    return s

def fugue():
    s=source('17f')
    b=writer(s)
    # Move the long E-flat in the alto aside for a few quavers.
    b(7,'bb4/2 ab4 g4/3 c5/2 bb4 c5/3','bb3/3 eb4/3 ~/2 f4 eb4/3','g3/3 bb3/3 ab3/3 bb3/2 c4')
    b(8,'ab4/2 bb4 c5/2 bb4 eb5/2 db5 db5/3','eb4/3 ~/2 f4 eb4/3 f4/3',
      'c4/3 ab3/3 g3/2 bb3 ab3/3')
    # Keep the missing bass in Air. The upper three enter on its heels.
    for i,v in enumerate(s['voices'][:4]):
        for n in v['events']:
            if n['t']==90:
                if i==3:n['d']=0
                else:n['t']+=.75;n['d']-=.75
        v['events']=[n for n in v['events'] if n['d']]
    # At the edge of the dream, let the sighs spell out E major.
    # The quavers come from the hand that used to rock the cradle.
    b(17,'cb5/3 -/6 db5/3')
    b(18,'b4/3 -/0.5 a5 g#5/1.5 -/0.5 b5 a5/1.5 g#5 f#5/2',
      'g#4/3 e4/3 f#4/3 b3/3','g#3/2 b3 c#4/2 b3 a3/2 c#4 g#3/2 b3','e3/3 e2/9')
    b(19,None,'g#4/3 b4/3 c#5/3 b4/3')
    b(21,None,'d#5/3 b4/3 c#5/2 a4 b4/3',
      'f#3/2 b3 d#4/2 f#3 d#3/2 f#3 g#3/2 f#3')
    b(22,None,'e5/2 c#5 b4/2 g#4 d#5/3 f#4/2 a4',
      'g#3/2 b3 e4/3 a3/2 f#3 d#3/2 b3')
    b(23,'e5/3 g#5/2 a5 cb6/6',
      'c#5/3 b4/2 a4 ab4/3 f5/3',
      'g#3/2 b3 c#4/2 e4 f4/2 d4 ab3/2 cb4')
    # No break inside the quoted Bach passage. The soprano lands a bar late.
    # The trill falters. Its turns change hands and catch again on the B-flat.
    b(28,'bb4/2 c5 db5 eb5 f5 eb5/1.5 db5/0.5 c5 c5/0.5 bb4/0.5 c5/0.5 bb4/0.5 ab4/0.5 bb4/0.5',
      'f4/3 f4/3 c4/3 bb3/2 db4')
    b(29,'~/3 c5/0.5 bb4/0.5 c5/0.5 bb4/0.5 c5/0.5 bb4/0.5 c5/0.25 bb4/0.25 c5/0.25 bb4/0.25 c5/0.25 bb4/0.25 c5/0.25 bb4/0.25 c5/0.25 bb4/0.25 c5/0.25 bb4/0.25 c5/0.5 bb4/0.5 ab4/0.5 g4/0.5 ab4/0.5 bb4/0.5',
      'c4/0.5 bb3/0.5 c4/0.5 bb3/0.5 ab3/0.5 bb3/0.5 -/3 eb4/2 c4 bb3/3',
      'g3/2 - g3/2 f3 g3/3 -/3')
    # Use a new turn to bring the altered sixth back to the dominant.
    # The echo is left intact.
    b(31,'cb5/4 db5 cb5 ab4/3 cb5/3','ab4/3 fb4/2 db4 d4/6',
      'ab3/2 cb4 ab3/3 ab3/2 cb4 ab3/3')
    b(32,'c5/4 db5 c5 bb4/6','eb4/3 ~/2 c4 db4/6','ab3/3 ~/2 eb3 g3/6')
    # Leave the father alone for half a bar. His long notes and the
    # second child's inversion are retained exactly, under the two sighs.
    b(37,'-/6 - db5/2 c5/3')
    b(38,'- eb5/2 db5/2 ab4 c5/2 bb4 ab4/3')
    b(39,'~/3 bb4/3 ab4/2 g4 ab4/3',None,'-/6 db4/3 c4/3')
    b(40,'c5/3 bb4 ab4/2 db5/3 c5 bb4 ab4',
      'ab4/2 eb4 f4/3 f4/3 ~/2 eb4','c4/3 ab3/2 eb3 bb3/3 ~/2 db4')
    # Take the trill away. Make every note of the turn a sung quaver.
    b(41,'c5/3 db5/2 c5 eb5/3 db5 c5 bb4',
      'ab4/3 f4/3 g4/2 f4 eb4/3','eb3/2 ab3 bb3/2 ab3 g3/6')
    # Hold the low A-flat into the next bar. Restore the rocking hand and
    # pass the last word down to the tenor. Let the low note come last.
    b(42,'ab4/3 -/3 - db5/2 c5/3','c4/2 eb4 ~/3 ab4/2 f4 eb4/3',
      'ab3/3 -/9','eb2/3 ab3/2 c4 f3/2 ab3 eb3/2 ab3')
    b(43,'- eb5/2 db5/3 c5/0.5 bb4/2.5 -/3','f4/3 ab4/3 g4/2 ab4 f4/2 eb4',
      None,'db3/2 ab3 f3/2 db3 eb3/2 f3 g3/3','~/3 -/9')
    b(44,'-/3 eb4/9','c4/12',None,'ab2/12','-/6 ab1/6')
    for x in s['subject_entries']:
        if x['t']==156:x['label']='The last time at home'
    return s
flight_cues=[(0,'The children'),(36,'The fourth child'),(51,'The first escape'),
             (78,'A step higher'),(90,'A missing bass'),(96,'Home in minor'),(102,'In his sleep'),
             (132,'Footsteps'),(144,'J. S. Bach · BWV 862'),(165,'The runaway trill'),
             (180,'The floor gives way'),(192,'Four in pursuit'),(213,'The unanswered chord'),
             (216,'The father'),(237,'One last time'),(246,'The first full close'),(252,'The tenor finishes')]
flight_pace=[(0,92),(36,94),(51,94),(60,96),(78,97),(94,98),(96,91),(100.5,83),(102,76),(132,76),
             (138,87),(144,91),(156,93),(174,95),(180,91),(183,89),(189,91),(192,91),
             (207,94),(211.5,90),(213,86),(213.001,36),(214.5,36),(215.999,36),
             (216,75),(240,75),(245,73),(246,71),(252,74),(257,71),(258,62),(264,62)]
flight_touch=[
 (0,0,56,0,0),(0,0,55,0,0),(0,60,48,0,0),(0,58,50,0,0),
 (61,49,48,0,0),(59,51,48,0,0),(54,47,46,63,0),(54,50,49,62,0),
 (62,50,52,54,0),(54,63,50,53,0),(60,59,50,51,0),(56,49,64,56,0),
 (59,52,62,56,0),(61,50,55,62,0),(60,53,51,61,0),(60,54,52,56,0),
 (46,44,45,54,0),(52,44,43,43,0),(58,43,53,43,0),(56,44,53,44,0),
 (55,48,46,43,0),(54,48,45,44,0),(56,50,49,52,0),(63,52,49,55,0),
 (0,0,59,51,0),(47,0,59,55,0),(60,52,53,53,0),(60,51,48,54,0),
 (56,60,51,56,0),(63,56,55,62,0),(52,46,45,48,0),(62,57,57,59,0),
 (45,50,45,53,0),(61,59,58,53,0),(66,55,60,55,0),(69,61,59,62,0),
 (50,48,0,0,59),(54,51,0,0,59),(52,53,44,0,60),(59,49,47,0,58),
 (62,51,49,0,58),(56,46,46,47,57),(47,43,55,41,0),(35,40,48,38,39)]
def flight_shaping(q,d,p,i,base,accent,shape,lag,gate):
    if 144<=q<156 and i in (2,3):
        accent=-2 if d<.5 else .5
        gate=.942
    if 51<=q<96 and i==0 and d<=.25:
        accent-=1.2
        gate=.896
    if q in (90.75,144,180,192):shape-=3
    if 165<=q<174 and d<=.25:
        gate=.85
        shape-=2
    if 189<=q<192:
        shape+=4
        gate=.86
    if 192<=q<193.5:shape-=4
    if 211.5<=q<213:
        gate=.9
    if q==213:
        gate=.97
        if i==0:lag+=.01
    if q>=216:
        gate=.99 if i==4 else .998
        if i==4 and q==216:shape-=3
        if i==0 and q in [219.5,222.5,249.5,252.5]:accent+=2.8
        if 246<=q<258 and i==3:gate=.953
    if p>81:shape-=2.5
    return base,accent,shape,lag,gate
lullaby_pace=[(0,75),(12,76),(30,76),(36,74),(42,77),(54,77),(60,73),(72,77),
              (81,76),(84,72),(96,73),(105,72),(108,64),(114,62)]
lullaby_cues=[(0,'Two sighs'),(12,'An octave in the dark'),(36,'The first interruption'),
              (60,'The alto in F minor'),(69,'The second sigh'),(84,'The held bass'),(108,'Empty hands')]
lullaby_touch=[
 (0,52,40,42),(0,53,38,42),(56,0,38,43),(55,0,39,45),(57,46,41,44),(54,45,39,43),
 (57,46,38,44),(59,48,40,42),(60,49,41,45),(58,47,40,46),
 (51,57,43,45),(54,58,41,46),(62,52,44,48),(54,51,41,46),
 (53,44,39,45),(51,42,38,42),(49,43,37,0),(46,40,36,0),(42,39,37,0)]
def play(key,s):
    pre=key=='17p'
    pace,cues,touch=(lullaby_pace,lullaby_cues,lullaby_touch)if pre else (flight_pace,flight_cues,flight_touch)
    meta=s['metadata']
    meta.update(tempo_text='Andante, cullando' if pre else 'Allegretto giocoso',bpm=pace[0][1],
                tempo_map=[[q,v,'ramp'] for q,v in pace],
                markers=[dict(t=q,label=label)for q,label in cues])
    pts=tempo_points(meta)
    offsets=temperament_offsets('bach-lehman')
    def time(q):return seconds_at(q,pts)+.006*sin(2*pi*q/1.5)+.004*sin(2*pi*q/6)
    notes=[]
    for i,voice in enumerate(s['voices']):
        line=voice['events']
        for j,n in enumerate(line):
            q,d,p=n['t'],n['d'],n['p']
            b=int(q//6)
            base=touch[b][i]
            assert base>0,(b+1,i,q)
            entry=any(k['voice']==i and k['t']<=q<k['t']+(24 if pre or k.get('form')=='augmentation' else 12)for k in s['subject_entries'])
            # Let the three quavers in the beat slope away from the hand.
            beat=q%1.5
            accent=1.2 if beat==0 else -.7 if beat==.5 else -2.5
            rise=p-line[j-1]['p'] if j else 0
            lag=[.008,.006,-.001,-.005,-.006][i]+.004*sin(1.7*q+i)
            shape=1.6*sin(.75*q+.4*i)+.9*sin(2.1*q)
            if abs(rise)>=7:shape+=1.3
            if d<.5:accent-=1.7
            if p>77:shape-=2
            if p<39:shape-=3
            gate=1.002 if pre or d>=1 else .96
            if pre:
                if i==2:
                    gate=.968
                    if beat:accent-=1.4
                if i==1 and q<12 or i==0 and 69<=q<78:
                    if q%6 in (3.5,.5):lag+=.012;accent+=2.6
                    elif q%6 in (4.5,1.5):accent-=3
                if q>=96:shape-=1
            else:
                base,accent,shape,lag,gate=flight_shaping(q,d,p,i,base,accent,shape,lag,gate)
            if j+1<len(line):
                if line[j+1]['t']>q+d:gate=min(gate,.935)
                elif line[j+1]['p']==p:gate=min(gate,.86)
            v=round(base+accent+shape)
            attack=max(0,time(q)+lag)
            release=attack+(time(q+d)-time(q))*gate
            n.update(v=v,gate=gate)
            notes.append([round(attack,6),round(release,6),p,v,offsets[p%12],0,1,(1.5-i)*.09,0,i,q,int(entry),d])
    end=6*len(touch)
    pedals=[]
    for i in range(len(touch)):
        pos=[0,1.5,3,4.5]
        if pre:
            if i+1 in [1,2,3,4,6,18]:pos=[0,3]
            if i+1==19:pos=[0]
            depth=.89 if i<14 else .95
        else:
            if i+1==36:pos=[0,1.5,3]
            if i+1 in [1,17,25,26,29]:continue
            depth=.69 if i<36 else .9
        for a,b in zip(pos,pos[1:]+[6]):
            if not pre and i==35 and a==3:b=4.5
            pedals.append([6*i+a+.01,6*i+b-.035,depth])
    return dict(p=key,edition='cantabile',title=meta['subtitle'],composer=meta['composer'],end=end,meter=6,
                scoreTime=time(end),seconds=time(end)+4.25,room=[.23,2.46,-.12]if pre else [.196,2.1,-.08],
                pedal=pedals,notes=sorted(notes),voices=[v['name']for v in s['voices']],
                entries=s['subject_entries'],cues=cues,changes=[],clock=[round(time(i/2),6)for i in range(2*end+1)])
def build():
    result={}
    for key,score in [('17p',lullaby()),('17f',fugue())]:
        result[key]=(score,play(key,score))
    return result
