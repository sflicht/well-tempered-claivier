"""II • The long five

The pitches in the short score have scientific octaves.
A duration after / counts sixteenths. The unmarked duration in sung
parts is a quaver. ~ joins the preceding pitch, - is a rest.
"""
from math import pi,sin
import json,re,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=Path(os.environ.get('CLAVIER_REPO') or next(p for p in HERE.parents if (p/'tools/render_music.py').exists()))
if str(REPO/'tools') not in sys.path:sys.path.insert(0,str(REPO/'tools'))
from render_music import tempo_points,seconds_at

def pitch(k):
    name,alt,octave=re.fullmatch('([a-g])([#b]*)([1-7])',k).groups()
    midi=12*(1+int(octave))+[9,11,0,2,4,5,7][ord(name)-97]+alt.count('#')-alt.count('b')
    return midi,name+'is'*alt.count('#')+'es'*alt.count('b')

def line(rows,i,q,text,span=4):
    part=rows[i]['events']
    start=q
    for n in (text or '-/'+str(span*4)).split():
        key,_,d=n.partition('/')
        d=float(d or 2)/4
        if key=='~':
            assert part and part[-1]['t']+part[-1]['d']==q
            part[-1]['d']+=d
        elif key!='-':
            p,spell=pitch(key)
            part.append(dict(t=q,d=d,p=p,spell=spell,v=56))
        q+=d
    assert start+span==q,(i,text,start,span,q-start)

def book(code):
    kind='prelude' if code=='02p' else 'fugue'
    src=next((REPO/'cycle').glob(f'02-*/{kind}.json'),REPO/f'{code}.json')
    old=json.loads(src.read_text())
    rows=[dict(name=v['name'].title(),clef=v['clef'],events=[])for v in old['voices']]
    labels=[]
    def take(a,b,at=None,omit=()):
        offset=4*((at or a)-a)
        for i,v in enumerate(old['voices']):
            if i in omit:continue
            for e in v['events']:
                if 4*a-4<=e['t']<4*b:
                    rows[i]['events'].append(dict(t=e['t']+offset,d=e['d'],p=e['p'],spell=e['spell'],v=e['v']))
        for e in old['subject_entries']:
            if 4*a-4<=e['t']<4*b:
                labels.append((e['t']+offset,e['voice'],16 if e['t']in (56,121)else 8,e['label']))
    def add(m,*parts):
        for i,part in enumerate(parts):
            if part:line(rows,i,4*m-4,part)
    def finish(levels,tempo,cues,title,direction,pedals):
        labels.sort()
        meta=old['metadata']
        meta.update(subtitle=title,tempo_text=direction,bpm=tempo[0][1],
                    tempo_map=[[q,v,'ramp'] for q,v in tempo],markers=[dict(t=q,label=l)for q,l in cues])
        meta.pop('score_tagline',None)
        s=dict(metadata=meta,voices=rows,subject_entries=[dict(t=q,voice=i,label=l) for q,i,d,l in labels])
        return s,play(s,code,levels,pedals,labels,cues)
    return rows,labels,take,add,finish

def play(s,code,levels,pedals,entries,cues):
    from render_music import temperament_offsets
    cents=temperament_offsets('bach-lehman')
    n=len(levels)*4
    points=tempo_points(s['metadata'])
    def time(q):
        return seconds_at(q,points)+.004*sin(pi*q)-.002*sin(pi*q/2)
    notes=[]
    pre=code=='02p'
    for i,row in enumerate(s['voices']):
        seq=row['events']
        for j,e in enumerate(seq):
            q,d,p=e['t'],e['d'],e['p']
            m=int(q//4)+1
            lead=any(part==i and t<=q<t+span for t,part,span,label in entries)
            base=levels[m-1][i]
            prev=p if j==0 else seq[j-1]['p']
            last=j==len(seq)-1 or q+d<seq[j+1]['t']
            accent=1.4 if q%2==0 else .5 if q%1==0 else -1.6
            gate=.973 if d<.5 else .926
            if pre and i==0 and q<88:
                group=round(q*4)
                beat=(group-80)%3==0 if 20<=q<44 else (group-192)%5==0 if 48<=q<72 else group%8 in (0,3) if q>=72 else group%4==0
                accent=7 if beat else -4.5
                if 28<=q<40 and beat:accent+=4
                if beat:gate=1.01
            elif pre and q<92:
                if i==1 and 48<=q<72:gate=.998
                elif i==1:gate=.83 if q<48 else .94
                else:accent=-7+2*sin(pi*q)
            else:
                if abs(p-prev)>=6:gate=.88
                if lead:accent+=2
                if d<.5:accent-=1.8
                if d>=1:gate=.979
                if d==1.25:accent+=1.4;gate=.999
                if last:gate=.87
                if pre and d==.25 and q%1==0:accent+=3
            if j+1<len(seq) and seq[j+1]['p']==p:gate=min(gate,.87)
            accent+=1.4*sin(pi*(q/2-.28*i))+.89*sin(pi*q/9+i)
            lag=(.006-.006*i)+.003*sin(q*1.51+i)
            t=max(0,time(q)+lag)
            off=t+gate*(time(q+d)-time(q))
            vel=round(base+accent)
            e['v']=vel;e['gate']=gate
            notes.append([round(t,6),round(off,6),p,vel,cents[p%12],0,1,0,0,i,q,int(lead),d])
    return dict(p=code,edition='cantabile',scoreTime=time(n),seconds=time(n)+3.8,
                ring=[88]if pre else [],room=[.173,1.98,-.11],meter=4,notes=sorted(notes),
                voices=[v['name']for v in s['voices']],end=n,pedal=pedals,
                clock=[round(time(k/2),6)for k in range(2*n+1)],entries=s['subject_entries'],cues=cues,changes=[],
                title=s['metadata']['subtitle'],composer=s['metadata']['composer'])

def first():
    rows,labels,take,add,finish=book('02p')
    take(1,12)
    take(13,18,omit=(1,))
    # The lower part stops reiterating octaves. Five sixteenths become a long step.
    add(13,None,'db3/5 bb2/5 g2/5 eb3/1')
    add(14,None,'~/4 ab2/5 c3/5 bb2')
    add(15,None,'~/3 g2/5 e2/5 c3/3')
    add(16,None,'~/2 f3/5 ab3/5 f3/4')
    add(17,None,'~/1 eb3/5 db3/5 bb2/5')
    add(18,None,'ab2/5 d3/5 c3/5 ab2/1')
    take(19,24)
    # The head remains suspended after the lightning scale, the tail answers below.
    add(25,'eb5/6 d5 c5/4 b4/4','c3/4 eb3 g3 ab3/4 g3/4')
    add(26,'c5/4 g4 eb4 f4 g4 ab4 b4','eb3/4 c3/4 ab2/4 d3/4')
    add(27,'g4/5 ab4/5 g4/5 f4/1','eb3 g3 c4 f3 ab3 eb3 g3 bb3')
    add(28,'~/4 eb4/5 d4/3 c4/4','ab3 f3 g3 c3 g2 b2 c3 eb3')
    def flow(notes):
        return ' '.join(k+'/1'for k in notes.split())
    add(29,'-/4 c5/4 b4 d5 g4 eb5',flow('c3 g3 eb3 g3 ab3 f3 d3 f3 g3 d3 f3 d3 eb3 c3 g2 c3'))
    add(30,'g4 f5 eb5/1 d5/1 c5/1 d5/1 eb5 d5/1 c5/1 b4 c5','b2/1 d3/1 f3/1 g3/1 c3/4 ab3/4 g3/4')
    add(31,flow('ab4 c5 f5 eb5 d5 c5 b4 d5 g4 c5 eb5 d5 c5 b4 a4 c5'),'f3/4 g3/4 eb3/4 f#3/4')
    add(32,flow('b4 d5 g5 f5 eb5 d5 c5 eb5 a4 c5 f5 eb5 d5 c5 b4 d5'),'g3/4 c3/4 f3/4 b2/4')
    add(33,'g5/5 ab5/5 g5/5 f5/1',flow('c3 eb3 g3 c4 eb4 f3 ab3 c4 ab3 f3 eb3 g3 c4 g3 eb3 c3'))
    add(34,'~/4 eb5/5 d5/3 c5/4',flow('db3 f3 ab3 db4 g3 c4 g3 eb3 g2 d3 b2 g2 ab2 eb3 c3 ab2'))
    add(35,flow('c5 ab4 f4 ab4 db5 ab4 f4 ab4 eb5 c5 g4 eb4 d4 f4 b4 d5'),'f2/4 db3/4 g2/8')
    add(36,'eb5/4 d5/4 c5/4 g4/4','c3 g3 b3 g3 eb3 g3 c3 eb3')
    add(37,'~/4 f4/4 eb4/4 d4/4','ab2/4 f2/4 g2/8')
    add(38,'c4/4 eb4/4 g4/8','c2/16')
    labels.extend([(28,0,7,'The fugue in threes'),(48,1,8,'A line in fives'),(92,0,4,'The question'),
                   (104,0,6,'The long five'),(113,0,7,'The answer'),(128,0,6,'The long five')])
    levels=[(56,48),(57,47),(60,51),(61,52),(55,46),(52,45),(55,48),(59,46),
            (60,48),(56,46),(60,49),(56,48),(52,56),(55,56),(58,59),(60,60),
            (62,60),(65,60),(60,54),(61,55),(64,58),(68,59),(69,64),(54,43),
            (55,48),(50,43),(55,44),(51,43),(52,43),(58,46),(57,54),(61,58),
            (65,53),(62,54),(61,58),(53,45),(48,43),(45,44)]
    tempo=[(0,71),(20,73),(39,74),(44,71),(48,72),(72,75),(87,76),(90,74),(92,66),
           (100,67),(108,69),(116,72),(124,74),(132,73),(140,69),(148,65),(152,56)]
    cues=[(0,'Four'),(20,'Three'),(28,'Hidden tune'),(48,'Five'),(72,'Two rhythms on G'),(88,'Presto'),
          (92,'A question'),(104,'Five as song'),(112,'Underneath'),(128,'An octave higher'),(140,'The open door')]
    pedals=[[q+.04,q+.92,.56]for q in range(92,112)]+[[148.08,151.84,.89]]
    return finish(levels,tempo,cues,'Prelude II in C minor · The long five','Andante mosso',pedals)

def second():
    rows,labels,take,add,finish=book('02f')
    take(1,8)
    # A second counterpoint for the couplet of the prelude. Let it come to
    # repose before the subsequent sequence carries us to E-flat.
    add(9,'g5/5 ab5/5 g5/5 f5/1','eb4 g4 c5 f4 ab4 eb4 g4 bb4','c3/4 ~/1 f3/5 eb3/4 d3')
    add(10,'~/4 eb5/5 d5/3 c5/4','ab4 f4 g4 c4 g3 b3 c4 eb4','d3/4 c3/4 -/8')
    add(11,'bb4/4 ab4 bb4 c5/4 bb4 ab4','f4/1 g4/1 ab4/1 f4/1 d4 f4 eb4/1 f4/1 g4/1 eb4/1 d4 f4','d3/4 bb2/4 eb3/4 bb2/4')
    add(12,'g4 bb4 c5 eb5 d5/1 eb5/1 f5/1 d5/1 bb4 d5','eb4/4 ab4/4 f4 d4/1 f4/1 ab4 f4','eb3/4 c3/4 bb2/8')
    take(11,18,13)
    # Drop through the G of the augmentation. The five-step answer goes
    # below both other parts. In the middle a G minor becomes C minor.
    add(21,'bb4 d5/1 c5/1 bb4 eb5 c5 d5 bb4/1 c5/1 d5','g4/4 f4 eb4/4 bb3/4 g3','g2/5 ab2/5 g2/5 f2/1')
    add(22,'c5/4 g4/1 ab4/1 bb4/1 g4/1 c5 b4 c5/4','ab3/4 c4/4 g3 d4 eb4/4','~/4 eb2/5 d2/3 c2/4')
    add(23,'-/4 g4/4 c5/4 bb4 g4','eb4/1 f4/1 g4/1 f4/1 eb4/4 ab3/1 bb3/1 c4/1 d4/1 e4/4','c3/4 bb2/4 ab2/4 g2/4')
    add(24,'ab4 c5 db5 eb5 db5/4 c5 bb4','f4 eb4 db4/1 eb4/1 f4/1 ab4/1 g4 f4 e4 g3','f2/4 bb2/4 g2/4 c3/4')
    take(21,24,25)
    # Three against five again. A singing line of fives rises between the
    # hands. Move its contour up a fourth before the three-voice stretto.
    add(29,'c5/3 eb5/3 d5/3 c5/3 f5/3 eb5/1','ab3/5 bb3/5 ab3/5 g3/1','f2/4 ~/1 g2/5 f2/5 c3/1')
    add(30,'~/2 d5/3 eb5/3 f5/3 d5/3 eb5','~/4 c4/5 b3/3 c4/4','~/2 b2 c3 eb3 g3/4 g2 c3')
    add(31,'f5/3 ab5/3 f5/3 eb5/3 ab5/3 g5/1','c4/5 db4/5 c4/5 bb3/1','ab2/4 f2/4 bb2 ab2/4 f2')
    add(32,'~/2 f5 eb5 d5 c5/1 eb5/1 f5/1 ab5/1 b5/1 c6/1 d6/1 b5/1','~/2 ab3/4 f4/2 c4/4 f4/4','eb2/4 c3 b2 f2/4 g2/4')
    take(27,30,33)
    take(31,33,37,omit=(0,))
    add(37,'c5/4 ab4 d5 c5/1 d5/1 eb5/1 c5/1 d5/4')
    add(38,'c5 f5 g5/4 ~/2 eb5 f5/4')
    add(39,'b4/4 c5 d5 eb5 g5 f5 ab5')
    # Bach's entry lands in A-flat. The earlier five interrupts the cadence
    # once more, falling a long way to the Picardy third.
    take(34,34,40,omit=(0,1))
    add(40,'f5 d5 c5/4 eb5/4 f5/4','ab4 g4 eb4/1 f4/1 ab4/1 bb4/1 c5 ab4 b4/4')
    add(41,'g5/5 ab5/5 g5/5 f5/1','c5/4 b4 c5 d5 eb5/4 c5','eb2/4 d2 f2/4 c2 eb2/4')
    add(42,'~/4 eb5/5 d5/3 c5/4','ab4 f4 g4 c4 b3 g3 c4 eb4','d2/4 c2/4 g2/4 ab2/4')
    add(43,'db5/4 c5/4 b4 d5 g4 f5','f4 ab4 eb4/4 d4/4 b3/4','f2/4 g2/4 ~/8')
    add(44,'e5/16','c4/4 g4/12','c2/16')
    def retune(i,q,name):
        e=next(a for a in rows[i]['events'] if a['t']==q)
        e['p'],e['spell']=pitch(name)
    retune(0,11.25,'bb4')
    retune(0,27.5,'d5')
    retune(0,27.75,'b4')
    retune(2,51.5,'c4')
    retune(2,55.5,'f3')
    retune(2,106,'eb3')
    retune(1,109.75,'g4')
    retune(2,143.25,'b2')
    labels.extend([(32,0,7,'From the prelude'),(80,2,7,'The five goes below'),
                   (112,1,7,'Five against three'),(160,0,7,'The last five')])
    levels=[(63,0,0),(60,0,0),(51,59,0),(50,59,0),(56,52,0),(57,52,0),
            (54,50,62),(57,51,59),(54,48,44),(50,44,42),(53,50,50),(56,51,49),
            (60,49,49),(58,50,48),(54,51,50),(56,51,53),(54,54,61),(55,57,61),
            (61,55,58),(58,52,57),(53,47,54),(49,44,51),(49,53,49),(55,51,54),
            (59,51,52),(57,49,51),(60,53,59),(59,52,59),(54,57,50),(56,56,53),
            (60,59,55),(63,58,60),(64,55,65),(62,62,65),(62,61,59),(64,57,61),
            (51,47,64),(49,51,65),(53,49,66),(55,51,62),(59,52,58),(51,46,49),
            (55,46,51),(52,45,48)]
    tempo=[(0,84),(24,86),(32,82),(41,84),(54,86),(64,83),(80,81),(96,85),(112,86),
           (128,87),(139,84),(142,80),(144,82),(156,81),(164,79),(171,75),(176,66)]
    cues=[(0,'Question'),(8,'Mirror'),(24,'Bass'),(32,'The prelude returns'),(48,'E-flat'),
          (64,'Twice as long'),(80,'Below'),(96,'Mirror trio'),(104,'Stretto'),(112,'Three against five'),
          (128,'All three'),(140,'D-flat'),(145,'Bach'),(160,'The last five'),(172,'C major')]
    return finish(levels,tempo,cues,'Fugue II in C minor · The answer','Allegro moderato',[[172.07,175.91,.93]])

def build():
    return {'02p':first(),'02f':second()}
