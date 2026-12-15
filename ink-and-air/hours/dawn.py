"""Hours, first six pairs. The written revisions and the hands that pass them on.

revise takes a Cantabile II manuscript and performance, leaving both intact.
Locations count quarters from zero, note values after / count eighths.
"""
from collections import defaultdict
from copy import deepcopy
from math import floor
from pathlib import Path
import re
import sys

_second = str(Path(__file__).resolve().parents[1] / 'cantabile/second')
if _second not in sys.path:
    sys.path.insert(0, _second)
import session
from performance import well

NOTES = {
    '01p': ('The borrowed hands', 'The wheel of arpeggios stops. In E-flat minor the hand that was spinning it sings the first three notes of VIII.', 63),
    '01f': ('The ladder', 'Listen to the two hands chasing one another up the last rung. There is only an eighth note between them.', 163),
    '02p': ('The long five', 'The tune steps out of the flurry in the right hand. Each of its notes lasts five sixteenths.', 103),
    '02f': ('The answer', 'Here is the tune again, an octave higher. Listen to the middle voice slipping under it.', 31),
    '03p': ('Glass bells', 'Each peal leaves a gap. Two low bells over the same bass come back in the middle of the gigue.', 83),
    '03f': ('The gigue in the glass', 'The dancing feet stop on G sharp. Two whole bars of the prelude slip through before the dance starts again in the bass.', 202.5),
    '04p': ('The spring', 'Follow the little turn in the bass. As the music climbs, a still voice inside it traces the cross.', 47),
    '04f': ('Crux', 'Listen for the solitary low C sharp. The four notes of the cross take nearly six bars to pass under the quicker entries.', 103.5),
    '05p': ('The distant drum', 'The two hands trade the drumbeat. The first four notes of the prelude eventually find their way into the left hand.', 71),
    '05f': ('The fifth player', 'The fifth player comes back between two trumpets. The high one drops a whole octave below its usual path.', 166),
    '06p': ('The withheld note', 'The bass recites a chromatic line. Follow it through the cascade to the deep A that waits for the fugue to answer.', 137),
    '06f': ('The lament', 'The old toccata returns far below the last long statement of the subject. This time the falling scale finds its D.', 176),
}


def _put(s, voice, begin, end, tokens, level=53, touch=.95):
    """Write exactly this much music, leaving the next onset intact."""
    seq = s['voices'][voice]['events']
    line = []
    for e in seq:
        if begin <= e['t'] < end:
            assert e['t'] + e['d'] <= end, (voice, begin, end, e)
            continue
        if e['t'] < begin < e['t'] + e['d']:
            e['d'] = begin - e['t']
        line.append(e)
    q = begin
    for token in tokens.split():
        name, _, length = token.partition('/')
        d = float(length or 1)/2
        if name != '-':
            letter, acc, octave = re.fullmatch('([a-g])(##|bb|#|b|)([0-8])', name).groups()
            p = 12*(1+int(octave)) + dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[letter]
            p += acc.count('#')-acc.count('b')
            spell = letter + 'es'*acc.count('b') + 'is'*acc.count('#')
            line.append(dict(t=q,d=d,p=p,spell=spell,v=level,gate=touch))
        q += d
    assert q == end, (begin, end, q, tokens)
    seq[:] = sorted(line, key=lambda e:e['t'])


def _note(s, voice, q, pitch):
    e = next(e for e in s['voices'][voice]['events'] if e['t'] == q)
    _put(s, voice, q, q+e['d'], pitch+'/'+str(2*e['d']), e['v'], e.get('gate',.95))


def _sixteenth(s, voice, q, tokens, level):
    """One or several groups of four, written without fractions."""
    _put(s, voice, q, q+len(tokens.split())/4,
         ' '.join(t+'/0.5' for t in tokens.split()), level, .91)


def _first(c, s):
    if c == '01p':
        # The first departure. Keep the Royal Theme while the bass
        # stays on C to let the minor third ring clear.
        _note(s,3,18,'c3')
        # The bass goes to E flat under the high G flat, so the F
        # can come down to B flat without parallel fifths.
        _note(s,3,72,'eb3')
        _note(s,1,77.5,'gb4')
        _put(s,2,85.5,87,'gb3 bb3/2',48)
        _note(s,1,97,'b3')
        _note(s,3,112,'ab2')
        _put(s,0,126,128,'a4 c5 e5 f#5',63)
        _put(s,0,156,159,'c#5/4 a5/2',59)
        _put(s,0,160,162,'b4 c#5 b4 g#4',57)
        _note(s,3,176,'db3')
        _put(s,0,188,192,'b4/4 c#5/2 e5/2',57)
    else:
        _note(s,1,20,'b3')
        _note(s,0,43,'g4')
        _note(s,1,132,'a3')
        # The borrowed bass steps down instead of shadowing the last
        # octave. Three bars later it climbs through E flat and F.
        _put(s,1,141.5,144,'e3 c3 g2 c3 b2',55)
        _put(s,1,152,156,'d3/2 eb3/2 f3/2 b2/2',52)


def _second_pair(c, s):
    if c == '02p':
        _note(s,0,12,'c5')
        _sixteenth(s,0,43,'d5 f5 ab5 f5',55)
        # The quintuple walking bass is inviolate. Let a single line
        # rise against it instead of a cycle of octave transfer leaps.
        _sixteenth(s,0,48,'g4 ab4 bb4 db5  bb4 g4 ab4 bb4  g4 ab4 bb4 db5  c5 bb4 ab4 g4',58)
        _sixteenth(s,0,52,'c5 eb5 ab5 g5  f5 eb5 db5 c5  eb5 ab4 bb4 c5  ab4 bb4 c5 eb5',59)
        _sixteenth(s,0,56,'db5 f5 eb5 db5  bb4 g4 bb4 db5  c5 g4 bb4 c5  e5 g5 f5 e5',59)
        _sixteenth(s,0,60,'ab5 g5 f5 e5  f5 ab5 g5 f5  c5 db5 c5 bb4  ab4 bb4 c5 f5',61)
        _sixteenth(s,0,64,'ab5 c5 eb5 f5  ab5 g5 f5 eb5  db5 c5 bb4 ab4  f5 db5 f5 ab5',62)
        # At the pedal, avoid sounding an accented sharp seventh over
        # the low G. Make the two climbs feel like a single breath.
        _sixteenth(s,0,75,'d5 f5 d5 b4',62)
        _sixteenth(s,0,76,'eb5 d5 c5 d5  eb5 f5 ab5 g5  eb5 d5 c5 b4  d5 f5 ab5 b5',64)
        _sixteenth(s,0,80,'eb6 d6 c6 g5  d5 f5 ab5 g5  b5 c6 d6 c6  b5 ab5 f5 d5',66)
        _sixteenth(s,0,84,'b4 d5 f5 ab5  d5 f5 ab5 f5  b5 d6 f6 ab5  b5 d6 f6 ab6',67)
        _note(s,1,107,'c4')
    else:
        _note(s,1,35,'c5')
        _put(s,0,47,48,'d5 f5',58)
        _put(s,1,47,48,'f4 ab4',48)
        _put(s,2,118,119.5,'ab2/2 g2',54)
        _put(s,1,119,120,'b3 c4',52)
        _note(s,2,127,'g3')
        _note(s,1,148,'eb4')


def _third(c, s):
    # The gigue lets go of its wheels. Return the two peals in full,
    # down here under the suspended dance. The bass is a deep key,
    # held with the sostenuto pedal, as in the opening.
    if c == '03f':
        peals, _ = session.piece('03p')
        for i, v in enumerate(s['voices']):
            events = [e for e in v['events'] if e['t'] < 204 or e['t'] >= 216]
            for e in peals['voices'][i]['events']:
                if 84 <= e['t'] < 96:
                    p = dict(e, t=e['t']+120, v=[55,49,48,54][i])
                    events.append(p)
            v['events'] = sorted(events, key=lambda e:e['t'])
        marks = s['metadata']['markers']
        for m in marks:
            if m['t']==204:
                m['label']='The two peals'
        marks.append(dict(t=216,label='The dance below'))
        marks.sort(key=lambda m:m['t'])


def _fourth(c, s):
    if c == '04p':
        _note(s,2,26,'g#3')
        _put(s,2,50,51,'c#3 e3',49)
        _note(s,2,52,'d#3')
        _note(s,2,56,'b2')
        _note(s,2,63,'f#3')
        _put(s,0,71,72,'d#5/1.5 f#5/0.5',57)
        _put(s,2,72,73,'e3 g#3/0.5 f#3/0.5',54)
        _note(s,1,108,'f#5')
        _note(s,1,111,'e5')
    else:
        # Turn the soprano against the tenor, then leave room for the
        # bass. No bass below the baritone until its own fifth entry.
        _note(s,0,19,'c#5')
        _note(s,2,22,'g#4')
        _put(s,2,25,27,'c#4 b3 d#4/2',50)
        _put(s,2,30,32,'c#4/2 a3 d#4',47)
        _note(s,2,80,'g#3')
        _note(s,1,101,'f#4')
        _note(s,1,102,'c#5')
        _note(s,0,103,'c#5')
        # At the stretto the long cross in the pedal takes precedence.
        # Give the tenor two rests on either side of a single C sharp.
        # The new rests let the baritone articulate its entry.
        _note(s,1,112.5,'d#5')
        _note(s,2,112,'d#4')
        _note(s,2,113,'f#4')
        _put(s,2,114,121,'-/4 c#4/2 -/8',48)
        _note(s,1,116,'a4')
        _put(s,0,116,117,'c#5 d#5',60)
        _put(s,3,115.5,118,'f#3/2.5 a3/2.5',56)
        _put(s,1,117,118,'- b4',47)
        _note(s,0,120.75,'d#5')
        _put(s,2,123,124.5,'- g#4/2',52)
        _put(s,2,128,130,'f#4/2 - e4',52)
        _put(s,2,139,141,'b3/3 b#3',47)
        _put(s,1,141,142,'- g#4',46)
        _put(s,2,141,142,'-/2',49)
        _put(s,2,145.5,147,'d#3/3',43)


def _fifth(c, s):
    if c == '05p':
        # The four turning notes of the treble steal into the left
        # hand in thirds. The last time they cancel the drumbeat in D.
        _sixteenth(s,1,74,'c#3 e3 g3 b3 a3 g3 f#3 e3',54)
        _sixteenth(s,1,110,'b2 d3 f3 b3 g#3 f3 d3 b2',53)
        _sixteenth(s,1,134,'a2 g2 f#2 g2 a2 f#3 d3 c3',55)
        _sixteenth(s,1,136,'g2 f#2 e2 f#2 g2 b2 a2 g2',58)
        _sixteenth(s,1,138,'g2 f2 eb2 f2 g2 bb2 a2 g2',53)
        _sixteenth(s,1,140,'f#2 e2 d2 e2 f#2 d3 a3 d3',54)
    else:
        _note(s,2,58,'a4')
        # The upper trumpet breaks register on F sharp. Keep the
        # precise tattoo and the untouched bass augmentation.
        for e in s['voices'][0]['events']:
            if 172 <= e['t'] < 178:
                e['p'] -= 12
        next(e for e in s['subject_entries'] if e['voice']==0 and e['t']==170)['label']='Subject, folded at the third'
        # The drum hands the first turn of the prelude back to the
        # tenor. The guest interrupts before its next turn can close.
        _put(s,2,196,204,'f#4 e4 d4 e4 a4/2 f#4/2 f#4 e4 d4 e4 f#4/2 -/2',49)


def _sixth(c,s):
    if c == '06p':
        # On the return only, let the octave die away. The middle part
        # takes the C sharp alone above the long A.
        _put(s,1,163.5,169.5,'-/3 e4/3 c#4/6',46)
        _put(s,0,168,174,'-/12',48)
    else:
        # Turn the new soprano upward over the falling ground. It
        # was walking in octaves with the alto for three notes.
        _put(s,0,66,72,'g4/2 c5 bb4 d5/2 f5 e5 f5 e5 c5 b4',54)
        # Answer the interrupted octave in the tenor, a bar away from
        # the last great leap. D now arrives under a held D.
        _put(s,2,178,186,'a3/0.5 g3/0.5 a3/3 -/2 g3 f#3 e3 d3 c#3/2 d3/4',54)


# The level changes are handovers between *particular* lines. A tuple
# gives the instant, then the change to each finger in velocity points.
# Interpolation avoids a step when a new line arrives.
_HANDS = {
'01p': [(0,0,-4,0,-2),(14,0,-1,1,0),(16,3,-5,-2,0),(32,0,-3,0,-1),
        (63,-2,-4,-1,-2),(64,-1,7,-1,-3),(72,2,3,-1,-3),(90,-3,0,2,-2),
        (96,-1,-3,-1,1),(139,0,-2,0,0),(144,-2,-3,0,4),(152,-1,-2,0,4),
        (156,-5,-5,0,0),(173,-2,-3,0,0),(194,-3,-4,3,1),(200,2,-4,-2,-1),
        (204,3,-2,-2,0),(216,-3,-4,0,-2),(223,-4,-5,-1,-3)],
'01f': [(0,2,-2),(4,3,-3),(15,-1,3),(27,0,-2),(43,-1,2),(60,-3,2),(71,2,-3),
        (90,-2,-2),(106,0,2),(120,-1,3),(134,1,-2),(142,1,1),(144,-3,1),
        (155,2,-2),(163,1,-1),(168,-2,3),(172,3,-2),(181,-1,3),(192,-2,2),
        (200,1,-2),(206,-4,-4)],
'02p': [(0,1,-1),(20,-1,0),(28,2,-3),(47,-4,2),(51,-5,7),(67,-2,5),(72,1,-4),
        (84,4,-6),(88,3,-8),(92,-6,-3),(103,-4,-4),(105,4,-4),(112,-3,4),
        (128,1,-3),(140,-3,-4),(150,-4,-6)],
'02f': [(0,1,0,0),(8,-2,2,0),(24,-3,-3,2),(32,5,-2,-3),(46,0,-2,-1),
        (65,-2,-1,4),(81,-2,-3,5),(96,0,0,0),(105,2,-3,0),(112,-2,4,-2),
        (124,0,1,-2),(131,-3,2,1),(140,-2,-1,-2),(146,3,-2,-3),(160,-4,-3,0),(172,-3,-2,-3)],
'03p': [(0,1,-3,1,-3),(12,3,-2,0,-2),(31,-1,2,3,-3),(46,-3,0,-2,-4),
        (54,-1,-2,1,-2),(73,-2,1,4,-4),(78,0,4,2,-3),(84,4,1,-1,-4),
        (90,2,0,2,-3),(96,3,-2,0,0),(103,2,-1,-2,0),(108,-7,3,-2,-6),
        (121,-1,1,2,-2),(132,2,0,3,-2),(138,1,-3,-1,-4)],
'03f': [(0,3,0,0,0),(12,-3,3,0,0),(24,-3,-1,4,0),(36,-3,-3,0,3),
        (48,-1,3,-2,-2),(60,0,0,3,-5),(73,-2,0,3,-3),(106,1,-1,-2,0),
        (120,-3,-3,-1,4),(134,-2,-1,3,-2),(145,-3,3,-1,-2),(165,5,-4,0,-2),
        (179,-4,-3,3,-3),(191,1,-2,0,1),(202,2,0,-2,-2),(204,-1,-2,0,-4),
        (215,2,0,1,-2),(216,-3,-4,0,4),(231,0,-3,0,-1),(234,-5,4,4,-5),
        (246,2,-3,-2,2),(258,-2,2,0,0),(266,-3,-2,-5,-4)],
'04p': [(0,1,0,-2),(9,0,0,2),(25,2,0,-3),(44,-3,0,-2),(48,-4,5,-3),
        (59,-3,6,-2),(65,1,-2,-1),(72,-4,-1,5),(79,3,-2,-2),(87,0,2,1),
        (103,3,-2,-4),(110,-1,2,0),(116,-4,1,-4)],
'04f': [(0,0,0,0,0,0),(6,-2,3,0,0,0),(12,-3,-2,3,0,0),(18,-4,-1,-1,4,0),
        (26,-3,-4,-3,0,2),(36,-2,3,-2,-2,-3),(48,-3,-3,3,-2,-2),
        (62,0,3,-2,-2,-1),(76,-1,-2,2,0,0),(87,-2,-2,-2,4,-2),
        (94,4,-3,-2,-2,-3),(98,-2,-2,0,0,2),(105,0,0,0,0,-4),
        (110,-2,-2,2,0,3),(114,-3,-5,-2,5,2),(120,0,-2,0,-1,0),
        (123,1,-1,-3,-2,0),(131,-4,-6,-2,-2,-3),(144,-4,4,-1,0,-3),(150,-4,-3,-4,-4,-3)],
'05p': [(0,1,-4),(22,-2,-2),(40,1,-4),(56,3,-3),(72,-2,2),(83,0,-3),
        (110,-3,-1),(122,-2,3),(132,2,-2),(135,-4,6),(140,-5,7),
        (145,3,-5),(148,2,-4),(152,-3,-5)],
'05f': [(0,0,1,0,0,0),(9,0,-3,2,0,0),(22,1,-2,0,-2,0),(29,-2,-3,-2,2,0),
        (37,-4,-4,-3,-5,2),(45,0,-3,2,-2,0),(61,-2,3,-1,-2,0),
        (72,-2,-4,3,-2,0),(93,0,1,0,0,0),(111,-3,0,2,-1,0),
        (129,-2,0,-1,0,0),(145,0,-2,-1,-3,0),(148,3,-1,-1,0,0),
        (152,-2,3,-2,0,0),(156,0,-3,3,-2,0),(160,0,0,-2,3,0),
        (168,0,-3,-3,3,0),(171,-4,-6,-3,-1,3),(175,-5,-3,0,1,4),
        (178,-3,-1,3,1,0),(183,-2,-3,0,1,0),(192,-2,-2,0,-3,0),
        (196,0,0,3,-6,0),(200,0,-3,5,-7,0),(205,-4,-2,0,-5,1),(208,-2,-2,-2,-4,0)],
'06p': [(0,0,-4,0,0),(11,0,0,-3,0),(21,0,-1,-2,0),(25,1,-1,-2,-3),
        (31,-3,-2,-2,4),(50,-1,-2,-2,-1),(70,-2,-2,-1,-1),(72,2,0,-4,-2),
        (84,1,-2,-4,-3),(91,1,-1,-1,-3),(126,1,0,-2,-2),(138,-4,-3,0,3),
        (153,-3,-3,0,4),(156,2,0,3,-3),(163,-2,-6,-1,-2),(169,0,-6,-4,-6)],
'06f': [(0,0,0,0,1),(6,0,2,0,-2),(12,3,-2,0,0),(24,-3,-3,3,0),(36,-3,3,-2,0),
        (50,0,-2,0,0),(59,-4,3,0,-1),(67,0,2,-2,2),(74,2,-1,-2,-1),
        (87,-2,0,3,-2),(103,-3,0,3,-2),(109,-2,3,0,-1),(120,-3,-3,1,2),
        (133,4,-2,-2,0),(139,0,3,-2,-2),(146,-2,0,4,-2),(161,-1,-2,0,-1),
        (168,-3,-4,0,-5),(177,-1,-2,2,-4),(181,-4,-6,4,-5),(185,-3,-4,4,-4),
        (190,-4,-5,-4,-4)]}


def _balance(code, part, q):
    points = _HANDS[code]
    for l,r in zip(points, points[1:]):
        if q <= r[0]:
            f = (q-l[0])/(r[0]-l[0])
            return (1-f)*l[part+1] + f*r[part+1]
    return points[-1][part+1]


def _play(c, s, a):
    old = {(n[9], n[10]): n for n in a['notes']}
    at = lambda q: session.grand.seconds(q,a)
    seq = []
    # Make the changes of hand speak without moving the bar lines.
    for i, voice in enumerate(s['voices']):
        events = voice['events']
        for j,e in enumerate(events):
            q, p, d = e['t'], e['p'], e['d']
            if j:
                assert events[j-1]['t'] + events[j-1]['d'] <= q, (c, i, q)
            e['bar'] = floor(q/a['meter'])+1
            n = old.get((i,q))
            span = at(q+d)-at(q)
            lag = 0 if q == 0 else .004-i*.002
            vel = e['v']
            gate = e.get('gate',.94)
            flag = 0
            if n:
                lag = n[0]-at(q)
                flag = n[11]
                if n[2] == p and n[12] == d:
                    vel = n[3]
                    gate = (n[1]-n[0])/span
            shift = _balance(c,i,q)
            # The bell is allowed to die in its own time. Keep the
            # neighboring keys clear. The bass uses the centre pedal.
            bell = (c=='03p' or c=='03f' and 204<=q<216)
            if bell:
                gate = 1 if i==3 else .989
                lag = 0 if q%6==0 else lag*.45
                if c=='03f':
                    vel = [55,48,46,53][i]+(3 if q in (204,210) else 0)
            elif c=='03f':
                if d<=.5:
                    gate *= .94
                if q%1.5==0:
                    shift += 1
            elif c=='05p' and 134<=q<142:
                if i==0:
                    gate *= .9
                else:
                    gate = .976
            elif c=='05f':
                if q>=196 and i==3 and d<=1:
                    gate *= .83
                if i==4:
                    gate = min(1,gate*1.04)
            elif c=='06f' and i==2 and 178<=q<186:
                gate = .972
            if shift>=3:
                lag -= .003
            if j+1<len(events) and events[j+1]['p']==p:
                gate = min(gate,.846 if d<=.5 else .936)
            vel = round(max(18,min(85,vel+shift)))
            start = max(0,at(q)+lag)
            off = min(start+span*gate,a['clock'][-1])
            e.update(v=vel,gate=round(gate,5))
            seq.append([round(start,6),round(off,6),p,vel,round(well[p%12],4),
                        0,1,n[7] if n else 0,0,i,q,flag,d])
    groups = defaultdict(list)
    for n in seq:
        groups[n[10],n[2]].append(n)
    for g in groups.values():
        strike = max(g,key=lambda r:r[3])[0]
        for n in g:
            n[0] = strike
    for prev,nxt in zip(seq,seq[1:]):
        if prev[9]==nxt[9] and prev[2]==nxt[2]:
            prev[1]=round(min(prev[1],nxt[0]-.012),6)
    assert all(0<=n[0]<n[1] for n in seq)
    a['notes'] = sorted(seq)
    a['entries'] = s.get('subject_entries',[])
    a['cues'] = [(v['t'],v['label']) for v in s['metadata']['markers']]
    clear = {'01p':[(63.5,92)], '01f':[(141,144)], '02p':[(48,68),(88,92)],
             '03p':[(0,138)], '03f':[(204,216)], '04f':[(109.5,121),(129,132)],
             '05p':[(134,144)],'05f':[(168,184),(196,205)], '06p':[(163,168)],'06f':[(178,185)]}
    a['pedal'] = [[l,r,d] for l,r,d in a['pedal']
                  if not any(l<stop and r>start for start,stop in clear.get(c,[]))]
    a['seconds'] = a['scoreTime']+{'01p':2.0,'02p':1.45,'03p':1.9,'04p':1.0,'05p':1.25,'06p':1.1}.get(c,a['seconds']-a['scoreTime'])
    return a


def revise(code,s,a):
    """One independent copy of the pair in the tuning shared by all six."""
    s,a=deepcopy((s,a))
    (_first,_second_pair,_third,_fourth,_fifth,_sixth)[int(code[:2])-1](code,s)
    s.pop('literal_bars',None)
    s.pop('entry_verification',None)
    return s,_play(code,s,a)
