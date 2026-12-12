"""The small cabinet. The turns of the five choirs and of the table.

Use alongside Cantabile II's session.piece. No recording or engraving at
import time. The new lines use eighths, or sixteenths in the fast postlude.
"""
from pathlib import Path
import copy
import math
import sys

_HERE = Path(__file__).resolve().parent
_SECOND = _HERE.parent/'cantabile/second'
if str(_SECOND) not in sys.path:
    sys.path.insert(0, str(_SECOND))

NOTES = {
    '25f': ('At opposite ends', 'Both players come to rest on the same D. On the far side of that long note the running hand has changed places.', 42),
    '26f': ('Four clocks, one hour', 'Count the four falls onto the leading note and the four rises to E. The slowest bell gets there first.', 180),
    '27f': ('Twenty-four orders', 'The soprano stretches B–A–C–H across four bars. The alto will write the same name in a single bar.', 272),
    '28f': ('The empty chair', 'The answer comes from the other side of a silence. In the second lap, the Royal Theme falls where it used to rise.', 60),
    '29f': ('La porta stretta', 'The posthorn remembers the ladder from the opening fugue. Follow it down into the left hand.', 39.5),
    'stay': ('Five Windows', 'The first attempt falters. Wait for the same leap a fourth higher, when the floor sinks to D flat.', 134),
    'panes': ('Five Windows · The glass', 'The five choirs come together on a single D flat major harmony. Listen for their different ways of leaving it.', 96)
}
for _n in range(8):
    _b=f'{_n:03b}'
    NOTES['garden'+_b] = ('The Forking Garden', (
        ('A falling bass' if _b[0]=='0' else 'The dancing bass')
        + (' returns under the high call. ' if _b[1]=='0' else ' returns as the bird doubles its speed. ')
        + ('The answer closes in minor.' if _b[2]=='0' else 'The answer turns to major at the last moment.')),96)

def _seq(s,i,a,z,text,level=56):
    from interpret import insert
    # The postlude often divides the beat into four. Detect a whole row
    # of sixteenths and convert it to the eighths used by insert().
    row=[(t.partition('/')[0], float(t.partition('/')[2] or 1)) for t in text.split()]
    counts=sum(n for _,n in row)
    if counts==4*(z-a):
        text=' '.join(f'{p}/{n/2}' for p,n in row)
    else:
        assert counts==2*(z-a),(a,z,text)
    insert(s,i,a,z,text,level)
    for e in s['voices'][i]['events']:
        if a<=e['t']<z:
            e['bar']=int(e['t']*s['metadata']['meter'][1]/(s['metadata']['meter'][0]*4))+1

def _retouch(s,i,changes):
    left = set(changes)
    for e in s['voices'][i]['events']:
        if e['t'] in changes:
            p=changes[e['t']]
            e['p']=p
            e['spell']=('c cis d ees e f fis g aes a bes b'.split())[p%12]
            left.remove(e['t'])
    assert not left,(i,left)
    s.pop('literal_bars',None)

def _bar(s,i,q,*music):
    for row in music:
        _seq(s,i,q,q+3,row)
        q+=3

def _garden(bits):
    import garden
    s=garden.route(bits)
    s['metadata']['pitch_spellings']={'6':'fis','1':'cis'}
    first,second,last=map(int,bits)
    # The blackbird belongs to the alto first. Let the upper player
    # relinquish the answer when the low D begins the fourth entry.
    _bar(s,0,12,'d5/2 bb4 a4 g4 f4','eb4/2 f4 g4 a4 f#4',
         'g4/3 f4 eb4 d4','d4/2 f#4/2 a4/2')
    _bar(s,1,12,'d4/3 c4 bb3 a3','g3/2 a3/2 c4/2',
         'bb3/2 a3/2 -/2','-/2 d4/2 c4/2')
    _bar(s,3,18,'g2/2 f2/2 bb2/2','g2/2 d3/2 d2 -')
    _seq(s,2,21,24,'bb3/2 a3 g3 f#3 -')
    if not first:
        # The bass falls by semitones. Drop the inner players out
        # in turns, keeping a thread across the change of harmony.
        _bar(s,1,24,'-/3 d4 eb4 d4','c4/3 bb3 a3/2','d4/2 f4/2 d4/2',
             'c4/2 g3/2 -/2','c4 bb3 c4/2 g4/2','f4 eb4 d4/4',
             'eb4/3 d4 c4/2','a3/2 g3/2 a3 -')
        _bar(s,2,24,'g3/3 f#3 g3/2','d3/2 a3/2 f#3/2','f3/2 c4/2 a3/2',
             'g3/3 e3 g3 bb3','g3/2 eb3/2 g3/2','bb3/2 f3/2 g3/2',
             'g3/2 eb3/2 g3/2','f#3/2 d3/3 -')
        _bar(s,3,36,'eb2/3 bb2 c3/2')
    else:
        # Two different pairs waltz in thirds over the same dance step.
        _bar(s,1,24,'bb3/2 d4/2 g4/2','g4 f4 eb4 d4 c4 bb3','a3/2 c4/2 f4/2',
             'f4 eb4 d4 c4 bb3 a3','bb3 c4 g4/2 eb4/2','f4/2 -/2 d4/2',
             'eb4/2 g4/2 eb4 d4','c4/2 a3/2 f#3 -')
        _bar(s,2,24,'-/6','-/6','-/6','-/6','g3/2 bb3/2 g3/2',
             'bb3/2 a3/2 bb3/2','g3/2 c4/2 a3/2','f#3/2 d3/3 -')
        _bar(s,3,27,'c3/4 eb3/2')
        _bar(s,3,33,'bb2/4 d3/2')
        _retouch(s,3,{44:48})
    if second:
        _retouch(s,3,{49:43,55:41})
        _retouch(s,1,{68:63})
        _seq(s,1,70,72,'a3/2 -/2')
    if not last:
        _retouch(s,3,{76:48,80:43})
        _bar(s,1,81,'g4/2 eb4/2 g4/2')
        _bar(s,1,87,'bb4/2 eb4/2 g4 eb4','d4/2 eb4/2 -/2')
        _bar(s,0,93,'f#4/2 a4/2 c5/2')
    else:
        _bar(s,2,84,'eb3/3 f3 eb3/2')
        _bar(s,2,90,'c3/2 eb3/2 c3/2','f#3/2 a3/2 d3 -')
        _bar(s,1,93,'d4/4 a3 -')
    # The call at the top remembers the first bass, the tenor answers,
    # and then a true 4–3 over the dominant delays the low G.
    _bar(s,2,96,'d4/2 -/2 d4/2','g3/2 f#3/2 g3 f#3')
    if not first:
        _bar(s,1,99,'c4/2 a3/2 -/2')
        _retouch(s,3,{99:48})
        _bar(s,3,96,'g2 d3 bb2 g2/3')
    _retouch(s,3,{104:43,110.5:46})
    _bar(s,1,108,'g4/2 f4/2 d4/2','g4/2 d4/4')
    _bar(s,2,111,'bb3/4 -/2')
    return s

def _table(s):
    # Dance round the second beat of each bar. The dux's principal
    # notes at 1,4,7,...,22 are still E A B C A G F E. A turn over G#
    # becomes a turn under Ab, and the beats of the Goldberg ground stay.
    _bar(s,0,3,'a4/2 a4/2 b4 a4','d5/2 b4/2 c5 b4','c5/4 b4 c5')
    _bar(s,0,12,'b4/2 a4/2 b4 a4','b4/2 g4/2 a4 g4','a4/2 f4/2 g4 f4')
    _bar(s,0,21,'e4/6')
    # Exchange the rests as well as the attacks.
    src=s['voices'][0]['events']
    dst=s['voices'][1]['events']
    dst[:]=[e for e in dst if e['t']<72 or e['t']>=93]
    for e in reversed(src):
        if not 3<=e['t']<24: continue
        n=copy.deepcopy(e)
        n['t']=96-e['t']-e['d']
        n['p']=124-e['p']
        n['bar']=1+int(n['t']//3)
        n['spell']='c cis d ees e f fis g aes a bes b'.split()[n['p']%12]
        dst.append(n)
    dst.sort(key=lambda e:e['t'])
    assert [(e['t'],e['p'],e['d']) for e in dst]==[(96-e['t']-e['d'],124-e['p'],e['d']) for e in reversed(src)]
    assert [next(e['p']%12 for e in dst if e['t']<=q<e['t']+e['d']) for q in range(73,96,3)]==[0,11,9,7,4,5,7,0]
    s.pop('literal_bars',None)

def _gate(s):
    # At the posthorn's second call let B fall to G in the bass. C is
    # now the destination of the treble, instead of a new dissonance.
    _seq(s,3,7,8,'a2 b2')
    _seq(s,3,12,15.5,'e3/6 g3')
    _seq(s,2,12,16,'g3/4 -/4')
    _seq(s,1,17.75,18.75,'f3/2')
    _seq(s,1,19.25,19.5,"-/0.5")
    # Answer at G, the right hand descending in thirds through a
    # retardation. Above the third entry it changes sides with the alto.
    _seq(s,0,19.5,23.5,'b4/2 d5 c5 d5 b4 g4/2 a4/2 c5/2 d5/2 a4 b4')
    _seq(s,0,23.5,27.5,'e5/3 c5 b4/2 d5/2 a4/2 f4/2 g4/2 f4/2')
    _seq(s,1,23.5,27.5,'c4/2 e4/2 g4/2 f4/2 d4/2 e4/2 d4/3 -')
    # Two falling thirds, coming to rest at each other’s starting point.
    _seq(s,0,27.5,31.5,'c5/3 b4 a4 g4 f4 e4 g4/2 f4 e4 d4/2 e4/2')
    _seq(s,1,27.5,31.5,'e4/2 - f4/2 e4 d4 c4 d4/2 g3/2 c4/4')
    _seq(s,3,27.5,31.5,'c3/2 f3/2 d3/2 e3/2 a2/2 b2/2 c3/4')
    _seq(s,0,31.5,39.5,
         'c5/2 b4 a4 d5/2 c5 b4 e5/2 d5 c5 f5/2 e5 d5 '
         'g5/2 f5 e5 d5 c5 b4 a4 b4/2 c5/2 d5/2 -/2',67)
    _seq(s,1,31.5,39.5,'e4/2 a4/2 f4/2 d4/2 g4/2 e4/2 a4/2 f4/2 '
         'd4/2 e4/2 f4/2 d4/2 g4/2 e4/2 b3/2 -/2')
    _seq(s,3,31.5,39.5,'a2/4 f3/3 d3 g2/4 c3/4 b2/2 c3/2 d3/4 b2/2 a2/2 g2/4')
    # The postilion has heard the fugue. The new countersubject descends
    # in augmentation. Do not crowd this entrance with another octave.
    _seq(s,0,39.5,43.5,'-/3 b4 c5/4 a4/2 f4/2 g4/4')
    _seq(s,3,39.5,43.5,'-/4 c3/3 a2 d3/2 a2/2 b2/4')
    _seq(s,0,43.5,47.5,'a4 b4 c5/2 f5/2 e5/2 d5 e5 f5/2 d5/2 g4/2')
    _seq(s,1,43.5,47.5,'-/2 e4/2 a4/2 g4/2 f4/2 d4/4 b3/2')
    _seq(s,3,43.5,47.5,'d3/2 c3/2 d3 c3 b2 a2 b2/4 g2/2 b2/2')
    # A last name. The answer comes in slower than the question.
    _seq(s,0,47.5,51.5,'g4 c5/2 d5 e5 c5 g5/2 f5 e5 d5 c5 d5/2 b4 g4',66)
    _seq(s,1,47.5,51.5,'e4/3 f4 g4/2 e4/2 a4/2 f4/2 d4/2 g3/2')
    _seq(s,3,47.5,51.5,'c3/4 e3/2 c3/2 a2/2 d3/2 g2/3 b2')
    _seq(s,0,51.5,55.5,'c5/3 b4 a4 g4 f4 e4 d4/2 e4/2 c4/4')
    _seq(s,1,51.5,55.5,'bb3/2 a3/2 c4/2 b3/2 a3/2 g3/2 e3/4')
    _seq(s,3,51.5,55.5,'c3/2 f3/2 e3/4 f3/2 g3/2 c3/4')
    _seq(s,1,57.75,58.75,'f3/2')
    _seq(s,0,59.5,64,'c5/2 b4 a4 g4 f4 e4/3')
    _seq(s,1,59.5,64,'c3/2 f3/2 g3/2 c3/3')
    s['subject_entries'][-2]=dict(t=47.5,voice=0,label='The last call')
    s['subject_entries'].append(dict(t=51.5,voice=1,label='A name in the answer'))
    s['metadata']['markers']=[dict(t=e['t'],label=e['label']) for e in s['subject_entries']]
    s['metadata']['markers'].sort(key=lambda x:x['t'])


def _five(s):
    # Preserve the ascent and its interruption. Vary the inner thirds and
    # sixths that used to follow at the octave, especially over the two
    # inversions of the same D flat at the summit.
    _retouch(s,0,{82:72})
    _retouch(s,1,{25:67,53:68,65:68,104:65,149:72,150:67})
    _retouch(s,2,{26:62,38:67,44:62,46:63,50:62,68:58,123:63,128:63,143:60,168:59})
    _seq(s,2,82,82.5,"c4")
    _retouch(s,3,{124:62,128:53,139:58,143:56})
    _retouch(s,4,{50:58,58:44,82:44,123:51,129:41,148:50,164:48})


# A fixed tactus runs through the two canons. At opposite ends of the
# table each pair of matching attacks has exactly the same weight.
_PULSE={
    '25f':[(0,63),(96,63)],
    '26f':[(0,96),(198,96)],
    '27f':[(0,88),(48,89),(116,92),(140,87),(160,88),(224,92),(260,90),(272,82),(284,81),(288,73),(296,66)],
    '28f':[(0,64),(32,66),(55,65),(64,60),(66,60),(68,64),(96,66),(120,65),(128,60),(130,60),(132,66),(152,68),(164,65),(171,61),(176,55)],
    '29f':[(0,64),(10,65),(11.5,66),(15.5,82),(23.5,85),(38,88),(43,87),(51.5,84),(55.5,79),(59.5,71),(64,61)],
    'garden':[(0,103),(18,106),(23,101),(24,103),(45,106),(48,102),(66,108),(72,103),(85,105),(96,103),(108,101),(112,94),(114,86),(120,82)],
    'panes':[(0,76),(16,78),(20,77),(36,81),(44,79),(60,80),(80,84),(94,80),(100,74),(104,72),(112,77),(124,78),(132,76),(140,65),(144,61)]}

def _play(code,s,old=None):
    from render_music import tempo_points,seconds_at,temperament_offsets
    from grand import seconds
    kind='garden' if code.startswith('garden') else code
    well=temperament_offsets('bach-lehman')
    m=s['metadata']
    voices=s['voices']
    if kind=='stay':
        clock=old['clock']
    else:
        speeds=_PULSE[kind]
        m.update(tempo_map=[[q,r,'ramp'] for q,r in speeds],bpm=speeds[0][1])
        curve=tempo_points(m)
        clock=[round(seconds_at(j/2,curve),7) for j in range(speeds[-1][0]*2+1)]
    m['subtitle']=NOTES[code][0]
    s.pop('literal_bars',None)
    s.pop('entry_verification',None)
    def t(q):return seconds(q,{'clock':clock})
    before={(n[9],n[10]):n for n in old['notes']} if old else {}
    notes=[]
    entries=s['subject_entries']
    cues=[(x['t'],x['label']) for x in m.get('markers',[])]
    for i,line in enumerate(voices):
        events=line['events']
        for j,e in enumerate(events):
            q,d,p=e['t'],e['d'],e['p']
            nextnote=events[j+1] if j+1<len(events) else None
            if nextnote:assert q+d<=nextnote['t']+.0001,(i,e,nextnote)
            previous=before.get((i,q))
            head=any(u['voice']==i and 0<=q-u['t']<3 for u in entries)
            gate=.967 if d>=1 else .902
            vel=previous[3] if previous else e['v']
            if kind=='stay':
                gate=e.get('gate',.95)
                # Carry the inner exchange through the gap in the treble.
                if 93<=q<119:vel+=3 if i==2 else -2
                if 134<=q<144:vel-=3
                if 144<=q<148:vel+=2 if i==0 else -3
                if q>=159:vel-=2
            elif kind=='25f':
                u=q if i==0 else 96-q-d
                vel=51+3*(u%3==1)+4*(d>=1)+5*math.sin(u*.213)
                if 24<=u<45:vel+=2+4*math.sin((u-24)*math.pi/21)
                if 46<=u<=50:vel=47
                gate=.846 if d==.25 and u%1==.75 else .954
                if d>=2:gate=.991
            elif kind=='26f':
                # Distinguish the four clocks by the length of each tick.
                # The quicker the train, the lighter the returning hammer.
                gate=(.77,.85,.895,.928)[i]
                u=(q-48*(3-i))/(i+1)
                vel=50+3*(u%3==0)+6*(u<3)+4*(u>=41)+i
                if q>=180 and q<192:vel+=6 if p%12==3 else -2
                if q==192:vel=47;gate=.97
            elif kind=='27f':
                opening,label=max((x,y) for x,y in cues if x<=q)
                # Each change of order passes the long name to another
                # register. Keep the semiquavers light enough for it.
                order='ADBC' if opening>=272 else label.split()[-1]
                part=order[i]
                gate={'A':.993,'B':.959,'C':.838,'D':.877}[part]
                vel={'A':65,'B':55,'C':48,'D':49}[part]
                if (q-opening)>=8:vel-=4
                if opening>=272:vel=(71,53,52,55)[i] if q<288 else (48,64,50,46)[i]
                if q>=292:vel-=7;gate=.98
            elif kind=='28f':
                vel=52+.73*(vel-52)+3*head
                if 68<=q<96:vel-=4
                if q>=132:
                    last=max((x['t'],x['voice']) for x in entries if x['t']<=q)
                    vel+=5 if last[1]==i else -3
                if q>=168:vel-=5
                gate=.969 if d>=1 else .91
            elif kind=='29f':
                vel=(52 if q<15.5 else 58 if q<31.5 else 63 if q<47.5 else 56 if q<55.5 else 48)
                vel+=6*head-2*i+3*(q%1==0)
                if q>=59.5:vel-=6
                gate=.928 if d<=.25 else .97
            elif kind=='garden':
                vel=[57,54,50,49][i]+4*(q%3==0)+7*head
                if 24<=q<48 and i==3 and code[-3]=='0':vel+=6
                if 48<=q<60 and code[-2]=='0':vel+=7 if i==3 else -3
                if 72<=q<96:vel+=(-6 if code[-1]=='1' else 2)
                if q>=96:vel-=5
                if q>=108:vel-=min(11,q-108)
                if q>=114:vel+=5 if i==1 else -4
                gate=(.989 if 72<=q<96 and code[-1]=='1' else .94 if d>=1 else .84)
                if (q+d)%24==0:gate=.84
            elif kind=='panes':
                vel=e['v']+3*head+3*(q%4==0)-3*(q%1!=0)
                if 100<=q<104:vel-=4
                if q>=140:vel-=6
                gate=.98 if d>=1 else .895
            if kind!='25f':vel+=1.75*math.sin(q*.54+i*.38)
            if nextnote and p==nextnote['p']:gate=min(gate,.867)
            v=max(30,min(80,round(vel)))
            e['v']=v;e['gate']=round(gate,4)
            on=t(q)
            if kind=='stay' and previous:on=previous[0]
            off=min(clock[-1],on+(t(q+d)-t(q))*gate)
            if nextnote:off=min(off,t(nextnote['t'])-.012)
            cents=well[p%12] if kind!='stay' else 0
            if kind=='garden' and code[-1]=='1' and i==1 and q==117:cents=well[7]-13.686
            notes.append([round(on,6),round(off,6),p,v,round(cents,4),0,1,0,0,i,q,int(head),d])
    pedal=old['pedal'] if kind=='stay' else {
        '25f':[(46.04,49.98,.75),(93.04,95.98,.48)],
        '26f':[(q+.06,q+1.89,.46)for q in (0,6,12,18,24,30,36,42)]+[(192.02,197.99,.87)],
        '27f':[(272.06,273.78,.46),(292.05,295.95,.82)],
        '28f':[(64.02,65.69,.43),(128.02,129.69,.43),(172.01,175.95,.88)],
        '29f':[(.06,3.94,.45),(8.06,11.45,.48),(61.55,63.94,.80)],
        'garden':[(114.04,116.82,.48),(117.04,119.94,.71)],
        'panes':[(100.03,103.92,.57),(140.02,143.99,.71)]
    }.get(kind,[])
    return dict(old or {},p=code,scoreTime=clock[-1],seconds=clock[-1]+3.4,end=(len(clock)-1)/2,
                clock=clock,notes=sorted(notes),room=[.198,2.3,-.05],meter=m['meter'][0]*4/m['meter'][1],
                voices=[v['name']for v in voices],cues=cues,pedal=pedal,entries=entries,changes=[],
                title=m['subtitle'],composer=m['composer'],edition='The Book of Hours')

def revise(code,s,a):
    if code=='25f':_table(s)
    elif code=='29f':_gate(s)
    elif code=='stay':_five(s)
    elif code=='26f':
        x=s['voices'][0]['events']
        for i,line in enumerate(s['voices']):
            v=line['events'];assert len(v)==len(x)
            for n,e in zip(v,x):
                assert n['p']==e['p']-12*i and n['t']==192-(192-e['t'])*(i+1)
                assert n['d']==(6 if e['t']==192 else e['d']*(i+1))
    elif code=='27f':
        orders=[v['label'].split()[-1] for v in s['metadata']['markers'][:-1]]
        assert len(set(orders))==len(orders)==24 and all(sorted(o)==list('ABCD') for o in orders)
    else:assert code=='28f'
    return s,_play(code,s,a)

def extra(code):
    import paths  # Cantabile II helper paths if called without session.piece().
    if code not in NOTES or code!='panes' and not code.startswith('garden'):
        raise KeyError(code)
    s=_panes() if code=='panes' else _garden(code[-3:])
    return s,_play(code,s)


def _panes():
    """Five choirs on a ground. One page illuminated from the back.

    The 25 lines gather on a D flat triad. Each singer takes a breath at
    one of three different times. The sudden low D flat from the
    five-part setting comes back in a new place.
    """
    names=['Sun','Birds','Rain','Vines','Stars']
    v=[dict(name=group+' '+str(j+1),abbr=group[:2]+str(j+1),clef='treble' if j<3 else 'bass',events=[])
       for group in names for j in range(5)]
    meta=dict(title='Five Windows',subtitle='The glass',composer='OpenAI Codex, after Fugue I by Sam and Claude',
              key='C',mode='minor',meter=[4,4],bpm=76,markers=[])
    s=dict(metadata=meta,voices=v,subject_entries=[])
    def line(i,t,music,vel=55,name=''):
        tokens=music.split()
        d=sum(float(w.partition('/')[2] or 1) for w in tokens)/2
        assert not v[i]['events'] or v[i]['events'][-1]['t']+v[i]['events'][-1]['d']<=t,(i,t,v[i]['events'][-1])
        _seq(s,i,t,t+d,music,vel)
        if name:
            s['subject_entries'].append(dict(t=t,voice=i,label=name))
            meta['markers'].append(dict(t=t,label=name))
    # Five pieces of coloured glass. Pass the same low C, A flat, F, G
    # from hand to hand. The five melodic heads come from the first book.
    head='g4/2 c5 d5 eb5/2 c5 g5 f5 eb5 d5/2 c5/3 b4'
    chord='c3/4 ab2/4 f2/4 g2/4'
    line(1,0,head,60,'Sun')
    line(4,0,chord,45)
    line(5,8,'c5 eb5 g5 ab5 g5/2 eb5/2 f5/3 eb5 d5 c5 b4 d5',59,'Birds')
    line(9,8,chord,48)
    line(7,10,'c4/3 bb3 ab3/2 c4/2 g3/4',47)
    line(10,16,'eb5/3 bb4 ab4 g4 eb4/2 ab4/2 f4/2 d4/3 g4',62,'Rain')
    line(14,16,chord,50)
    line(13,16,'g3/4 c4/4 c4/2 ab3/2 b3/4',48)
    line(16,24,'c5/5 bb4 ab4/2 ab4/2 g4/3 f4 eb4 d4',61,'Vines')
    line(19,24,chord,47)
    line(18,24,'eb3/3 f3 g3/2 c4/2 f3/2 ab3/2 g3/4',47)
    line(20,32,'g5/2 f5 eb5/2 c5/3 d5/4 b4/2 g4/2',60,'Stars')
    line(22,32,'eb4/4 c4/2 ab3/2 ab3/2 c4/2 b3/4',50)
    line(24,32,chord,50)
    # The same ground in the relative major. Each group gives one phrase
    # to a neighbour, who comes in before the previous voice can stop.
    line(0,40,'bb4/2 eb5 f5 g5/2 eb5 bb5 ab5 g5 f5/2 eb5/3 d5',62,'The neighbour')
    line(8,40,'eb3/4 c3/4 ab2/4 bb2/4',51)
    line(11,44,'c5 bb4 ab4 g4 f4 g4 ab4 bb4 g4/2 f4 g4 g4/2 eb4 f4',55)
    line(6,48,'eb5 g5 bb5 c6 eb5/2 g5/2 ab5/3 g5 f5 eb5 d5 f5',60,'Across the aisle')
    line(23,48,'eb3/4 c3/4 ab2/4 bb2/4',52)
    line(17,52,'c4/2 eb4/2 bb3/2 ab3 f3 g3/4 ab3/2 eb3/2',49)
    line(12,56,'g4/3 f4 eb4 bb3 g3/2 c4/2 ab3/2 f3/3 bb3',58,'From below')
    line(4,56,'eb3/4 c3/4 ab2/4 bb2/4',51)
    line(15,60,'eb5/4 d5 f5 d5/2 c5/2 bb4/3 ab4 g4 f4',57)
    line(9,64,'c3/4 ab2/4 f2/4 g2/4',54)
    line(21,64,'eb4/4 c4/2 eb4/2 f4/2 eb4/2 d4/4',57,'The ground in C')
    line(2,68,'c5/3 bb4 ab4/2 g4/2',56)
    line(3,72,'g3/2 c4 d4 eb4/2 c4 g4 f4 eb4 d4/2 c4/3 b3',59,'The low leap')
    line(14,72,chord,53)
    line(7,72,'eb4/3 f4 g4/2 eb4/2 ab4/2 f4/2 d4/4',50)
    # A double on the ground, then force the hinge down by a semitone.
    line(0,80,'g5/3 f5 eb5 d5 c5 bb4 ab4/2 c5 f5 d5/2 b4/2',65,'The double')
    line(6,80,'eb4/2 g4/2 c5/2 eb5/2 c5 ab4 g4 f4 g4/4',54)
    line(18,80,'c3 g3 eb3 g3 ab2 eb3 c3 eb3 f2 c3 ab2 c3 g2/2 g3/2',56)
    line(10,88,'eb5/3 c5 ab4 g4 eb4/2 ab4/2 c5/2 f5/3 g5',63,'One step higher')
    line(16,88,'g4 eb4 f4 g4 c4 eb4 f4 g4 f4/3 g4 ab4 g4 f4 eb4',55)
    line(24,88,'c2/4 ab2/4 f2/4 db3/4',54)
    line(1,96,'g4 c5 d5 eb5 f5 g5 ab5 f5',64,'The high C')
    line(19,96,'ab2/2 db3 c3 f2/4',55)
    line(12,96,'c4/2 f4/2 c4 f4 ab4/2',48)
    # The low D flat of the other setting shows through at q100. The
    # players gather in waves on one triad. Birds resolve the highest
    # D flat to C as Vines recall the name from the postlude.
    bloom=[
        ['c6/5 db6/3','-/2 f5/5','-/3 ab4/3','-/4 db4/3','-/5 f3'],
        ['-/3 ab5/3','-/2 f5/5','-/5 f4/3','-/4 ab3/3','-/2 f3/4'],
        ['-/2 f5/4','-/5 ab4/3','-/2 f4/6','-/2 db4/4','-/4 ab3/4'],
        ['-/4 db5/2','-/2 ab4/6','-/4 f4/3','-/3 ab3/4','-/4 db3/2'],
        ['-/5 f5/3','-/4 ab4/3','-/3 db4/5','-/5 f3/3','db2/8']]
    for choir,ls in enumerate(bloom):
        for j,row in enumerate(ls):
            i=5*choir+j
            line(i,100,row,68 if i==0 else 55 if i==24 else 38+((i+2)%5))
    assert sum(any(e['t']<=102.5<e['t']+e['d'] for e in p['events']) for p in v)==25
    line(6,104,'c6/2 a5/2 g5/2 e5/2 f5/2 eb5/2 d5/4',60,'Daylight')
    line(12,104,'e4/2 c4/2 e4/4 ab4/2 c5/2 g4/2 f4/2',54)
    line(17,104,'bb3/2 a3/2 c4/2 b3/2 c4/4 b3/4',50)
    line(24,104,'c3/2 f2/2 e2/2 g2/2 f2/4 g2/4',51)
    # A return in major. Listen for the E natural, then the E flat
    # immediately behind it. At the second pass only E natural remains.
    line(15,112,'c5/5 b4 a4/2 a4/2 g4/3 f4 e4 d4',58,'The vine')
    line(4,112,'c3/4 a2/4 f2/4 g2/4',49)
    line(11,112,'e4/2 eb4/2 c4/3 d4 c4/4 b3/4',49)
    line(20,120,'g5/2 f5 e5/2 c5/3 d5/4 b4/2 g4/2',56,'The light returns')
    line(9,120,'c3/4 a2/4 f2/4 g2/4',49)
    line(18,120,'e3/2 g3/2 c4/2 a3/2 a3/2 f3/2 d4/4',48)
    line(5,128,'c5 e5 g5 a5 g5/2 e5/2 f5/3 e5 d5 c5 b4 d5',51,'A turn')
    line(14,128,'c3/4 a2/4 f2/4 g2/4',47)
    line(13,128,'e3/4 c4/4 a3/2 c4/2 g3/4',49)
    line(1,136,'g4/2 c5 d5 e5/2 c5 g5 f5 e5 d5/2 c5/4',50,'At home')
    line(24,136,'c3/4 a2/4 f2/2 g2/2 c2/4',47)
    line(22,140,'a3/2 b3/2 e4/4',44)
    s['subject_entries'].sort(key=lambda e:e['t'])
    meta['markers'].sort(key=lambda e:e['t'])
    return s
