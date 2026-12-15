"""I • Through the twenty-four keys / The ladder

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

def movement(number,title,credits,voices,tempo,cues,labels,direction):
    meta=dict(title='The Well-Tempered clAIvier',subtitle=title,composer=credits,
              key='C',mode='major',meter=[4,4],bpm=tempo[0][1],tempo_text=direction,
              tempo_map=[[q,v,'ramp']for q,v in tempo],markers=[dict(t=q,label=t)for q,t in cues],
              piece_type='prelude'if number=='01p'else'fugue',movement_number=1)
    return dict(metadata=meta,voices=voices,
                subject_entries=[dict(t=q,voice=i,label=label)for q,i,d,label in labels])

def prelude():
    rows=[dict(name=name,clef='treble' if i<2 else 'bass',events=[])
          for i,name in enumerate(('Cantus','Figure','Tenor','Bass'))]
    pedals=[]
    levels=[]
    def fig(j,low,high=None,c='',dyn=(64,48,49,54),depth=.84):
        assert j==len(levels)+1
        levels.append(dyn)
        q=(j-1)*4
        line(rows,0,q,c)
        for off,src in [(0,low),(2,high or low)]:
            f=src.split()
            if len(f)==5:f+=f[2:]
            assert len(f)==8
            line(rows,3,q+off,f[0]+'/8',2)
            line(rows,2,q+off,'-/1 '+f[1]+'/7',2)
            line(rows,1,q+off,'-/2 '+' '.join(k+'/1'for k in f[2:]),2)
            pedals.append([q+off+.038,q+off+1.97,depth])
    def sing(j,c,f,t,b,dyn,depth=.72,changes=(0,1,2,3)):
        assert j==len(levels)+1
        levels.append(dyn)
        q=(j-1)*4
        for i,txt in enumerate((c,f,t,b)):line(rows,i,q,txt)
        for a,z in zip(changes,changes[1:]+(4,)):
            pedals.append([q+a+.028,q+z-.04,depth])
    # Borrow Bach's hands for four measures. A lower C leaves room
    # for the King's subject to be sung very close above the figuration.
    fig(1,'c4 e4 g4 c5 e5',dyn=(0,51,54,54))
    fig(2,'c4 d4 a4 d5 f5',dyn=(0,53,55,48))
    fig(3,'b3 d4 g4 d5 f5',dyn=(0,54,51,56))
    fig(4,'c4 e4 g4 c5 e5',dyn=(0,47,48,53))
    fig(5,'c3 g3 c4 eb4 g4 c4 eb4 g4','bb2 g3 c4 eb4 g4 c4 eb4 g4',
        'c5/8 eb5/8',(61,45,47,52))
    fig(6,'ab2 eb3 ab3 c4 eb4 ab3 c4 eb4','f2 db3 ab3 db4 f4 eb4 db4 ab3',
        'g5/8 ab5/8',(67,48,48,55))
    fig(7,'g2 d3 b3 f4 ab4 g4 f4 d4','c3 eb3 g3 c4 eb4 g3 c4 gb4',
        'b4/8 c5/8',(61,51,47,54))
    # The G-flat in the last note of a figure is its way to D-flat.
    fig(8,'f2 db3 ab3 db4 f4','gb2 bb2 eb3 bb3 db4 gb3 bb3 eb4',
        'db5/6 c5 bb4/4 eb5/4',(63,50,49,54))
    fig(9,'ab2 eb3 gb3 c4 eb4 ab3 c4 gb4','db3 ab3 db4 e4 g#4 c#4 e4 g#4',
        'c5/6 bb4 c#5/8',(60,46,48,55))
    fig(10,'f#2 c#3 a3 c#4 f#4','g#2 d#3 b#3 f#4 g#4 f#4 d#4 b#3',
        'a4/4 c#5/4 b#4/4 d#5/4',(60,48,50,51))
    fig(11,'c#3 e3 g#3 c#4 e4','f#2 d3 a3 d4 f#4 a3 d4 f#4',
        'e5/4 g#5/4 f#5/6 e5',(65,50,49,55))
    fig(12,'a2 g3 c#4 e4 a4 g4 e4 c#4','d3 f#3 a3 d4 f#4',
        'e5/4 d5 c#5 d5/8',(62,50,50,56))
    fig(13,'d3 f3 a3 d4 f4','g2 d3 bb3 d4 g4',
        'a4/4 d5/4 e5/4 f5/4',(62,49,50,55))
    fig(14,'a2 g3 c#4 e4 a4 g4 e4 c#4','d3 a3 d4 f4 a4 f4 d4 c4',
        'e5/4 g5/4 f5/6 e5',(65,50,46,59))
    fig(15,'bb2 f3 bb3 d4 ab4 g4 f4 d4','eb3 g3 bb3 eb4 g4',
        'd5/6 f5 eb5/8',(63,53,50,55))
    fig(16,'f2 c3 ab3 c4 f4','bb2 ab3 d4 f4 bb4 ab4 f4 d4',
        'c5/4 bb4 c5 d5/4 -/4',(58,47,46,51),.77)
    # E-flat minor. The figuration stops. It is now a voice in its
    # own right, singing the beginning of the answer in VIII.
    sing(17,'','eb4/4 bb4/4 cb5/6 bb4','gb3/8 f3/4 ab3/4','eb3/8 d3/8',(0,59,47,53))
    sing(18,'-/8 bb4/4 eb5/4','ab4 gb4 f4 eb4 gb4/4 ab4/4','-/4 ab3/4 eb4/4 c4/4',
         'db3/8 c3/8',(58,53,47,52))
    sing(19,'gb5/6 ab5 f5/4 eb5 d5','eb4/6 f4 d4/4 f4/4','gb3/4 ab3/4 ~/4 f3/4',
         'cb3/6 ab2 bb2/8',(66,52,46,53))
    sing(20,'eb5/4 db5/4 cb5/6 bb4','gb4/6 db4 eb4/8','eb4/4 bb3/4 ab3/4 f3/4',
         'gb2/8 ab2/8',(61,50,49,52))
    sing(21,'ab4/4 cb5/4 bb4/4 ab4/4','cb4/4 eb4/4 d4/4 f4/4',
         '-/4 ab3/4 f3/4 d3/4','f2/8 bb2/8',(60,47,52,54))
    sing(22,'gb4/4 f4 eb4 bb4/4 db5/4','eb4/4 db4 cb4 gb4/4 fb4/4',
         'bb3/6 gb3 eb4/4 cb4/4','eb3/8 gb2/4 ab2/4',(58,48,51,55))
    sing(23,'cb5/4 bb4 ab4 ~/4 f#4/4','eb4/4 gb4/4 e4/4 d#4/4',
         'ab3/6 b3 c#4/4 a3/4','cb3/4 eb3/4 e3/4 b2/4',(56,48,54,52))
    # E major, then E minor. Keep the tenor's last note a moment.
    fig(24,'e2 b2 g#3 b3 e4','a2 e3 a3 c#4 e4 a3 c#4 e4',
        'g#4/4 b4/4 a4/4 c#5/4',(60,43,46,51))
    fig(25,'b2 a3 d#4 f#4 a4 f#4 d#4 b3','e3 g3 b3 e4 g4 d4 b3 g4',
        'b4/6 a4 g4/4 b4/4',(59,48,49,54))
    fig(26,'a2 c3 e3 g3 c4','c3 g3 bb3 e4 g4 bb3 e4 g4',
        'c5/4 e5/4 d5/4 c5/4',(61,52,49,54))
    fig(27,'f2 c3 a3 c4 f4','f2 c3 ab3 c4 f4',
        'a4/4 c5/4 ~/6 bb4',(62,48,50,54))
    fig(28,'db3 f3 ab3 db4 f4','c3 g3 e4 bb4 g4 e4 c4 g4',
        'ab4/4 f5/4 e5/6 g5',(65,49,51,53))
    fig(29,'f2 c3 ab3 c4 f4 ab3 c4 eb4','gb2 db3 bb3 db4 gb4',
        'f5/6 eb5 gb5/8',(67,53,54,55))
    fig(30,'eb3 gb3 bb3 eb4 gb4','db3 ab3 cb4 f4 ab4 cb4 f4 ab4',
        'bb4/4 gb5/4 f5/6 eb5',(66,51,51,57))
    fig(31,'gb2 db3 bb3 db4 gb4','f#2 c#3 a3 c#4 f#4',
        'gb5/6 db5 a4/4 c#5/4',(65,51,49,55))
    fig(32,'b2 d3 g3 b3 d4','d3 a3 c4 f#4 a4 c4 f#4 a4',
        'd5/8 c5/4 f#5/4',(67,53,53,56))
    fig(33,'g2 d3 b3 d4 g4','g2 d3 bb3 d4 g4',
        'g5/6 f5 d5/6 bb4',(68,54,50,58))
    fig(34,'eb3 g3 c4 eb4 g4','ab2 c3 ab3 c4 eb4',
        'c5/4 g5/4 ab5/4 g5 f5',(71,56,53,57))
    fig(35,'db3 ab3 db4 f4 ab4','eb3 bb3 db4 g4 bb4 db4 g4 bb4',
        'f5/6 eb5 db5/4 eb5/4',(66,55,51,55))
    fig(36,'ab2 eb3 ab3 c4 eb4','g#2 d#3 b3 d#4 g#4',
         'c5/6 ab4 b4/4 d#5/4',(64,50,48,55))
    # Second threshold. Put the head of the coming fugue in the bass.
    sing(37,'e5/6 d#5 e5/6 d#5','g#4 a4 b4 a4/1 g#4/1 b4/4 a4 f#4','',
         'e3/6 f#3 g#3 e3 b3/4',(63,49,0,62))
    sing(38,'c#5/4 d#5 e5 a#4/4 b4/4','c#4 e4 f#4 g#4 c#4/4 g#4/4','',
         'a3 g#3 f#3 e3 f#3 c#3 e3/4',(61,51,0,59))
    sing(39,'c#5/4 a#4/4 b4/4 -/4','e4/4 c#4/4 d#4/4 -/4',
         'g#3/4 f##3/4 g#3/4 -/4','c#3/4 d#3/4 g#2/4 e3/4',(61,50,47,54))
    # A major. One uninterrupted song from here to B minor.
    fig(40,'a2 e3 c#4 e4 a4','d3 a3 d4 f#4 a4','e5/6 a5 ~/4 f#5 e5',(69,53,50,57))
    fig(41,'e3 b3 d4 g#4 b4 g#4 e4 d4','a2 e3 c#4 e4 a4',
        'd5/6 b4 c#5/4 e5/4',(67,53,52,58))
    fig(42,'a2 e3 c4 e4 a4','e3 b3 d4 g#4 b4 d4 g#4 b4',
        'c5/4 a5/4 g#5/6 b5',(69,55,51,57))
    fig(43,'a2 e3 c4 e4 a4 e4 c4 g4','bb2 f3 d4 f4 bb4',
        'a5/6 g5 f5/4 d5/4',(73,55,51,60))
    fig(44,'eb3 g3 bb3 eb4 g4','f3 eb4 a4 c5 f5 eb5 c5 a4',
        'eb5/4 f5 g5 a5/4 c6/4',(72,56,55,62))
    fig(45,'bb2 f3 db4 f4 bb4','gb2 db3 bb3 db4 gb4 bb3 db4 f4',
        'bb5/6 ab5 gb5/6 f5',(75,55,54,62))
    fig(46,'b2 f#3 d#4 f#4 b4','e3 g#3 b3 e4 g#4',
        'd#5/4 b5/4 g#5/6 f#5',(71,54,52,57))
    fig(47,'f#3 c#4 e4 a#4 c#5 a#4 e4 g#4','b2 f#3 d4 f#4 b4',
         'e5/4 f#5/4 d5/4 f#5/4',(67,54,50,55))
    fig(48,'g2 d3 b3 d4 g4','f#2 e3 a#3 c#4 f#4 e4 c#4 a#3',
        'b4/4 d5/4 c#5/4 e5/4',(60,48,49,51))
    # A single note is all that separates the far shore from home.
    sing(49,'d5/6 c#5 b4/4 -/4','f#4/4 e4/4 d4/4 g4/4','b3/4 g3/4 b3/8',
         'b2/4 e3/4 b2/4 g2/4',(59,48,47,50))
    sing(50,'-/12 g4/4','f4/6 e4 d4/4 -/4','~/8 ~/4 -/4','~/8 ~/4 -/4',(52,50,43,46))
    fig(51,'c3 e3 g3 c4 e4','c3 g3 c4 e4 g4',
        'c5/6 d5 e5/4 c5/4',(62,44,45,48))
    fig(52,'f2 c3 ab3 c4 f4','e2 c3 g3 c4 e4',
        'ab5/8 g5/8',(71,44,45,54))
    fig(53,'d2 a2 d3 a3 f4 d4 a3 f3','g2 d3 g3 b3 f4 e4 d4 b3',
        'f5/4 e5 d5 ~/4 c5 b4',(61,44,46,51))
    fig(54,'a2 e3 a3 c4 e4','e2 g2 c3 e3 g3','c5/6 b4 a4/4 g4/4',(56,45,43,53))
    sing(55,'f4/4 ab4/6 g4 f4/4','d4/4 c4/4 b3/4 d4/4','a3/4 f3/4 d3/4 g3/4',
        'd3/4 f2/4 g2/8',(59,51,48,52))
    sing(56,'e4/4 d4/4 c4/8','c4/4 b3/4 g3/8','g3/4 f3/4 e3/8','g2/8 c2/8',
        (55,47,42,47),.95,(0,1,2))
    return rows,levels,pedals

def play(s,code,levels,pedals,entries,cues):
    from render_music import temperament_offsets
    offsets=temperament_offsets('bach-lehman')
    n=len(levels)*4
    points=tempo_points(s['metadata'])
    def time(q):
        return seconds_at(q,points)+.005*sin(q*pi)-.003*sin(pi*q/2)
    notes=[]
    pre=code=='01p'
    for i,row in enumerate(s['voices']):
        seq=row['events']
        for j,e in enumerate(seq):
            q,d,p=e['t'],e['d'],e['p']
            m=int(q//4)+1
            lead=any(part==i and t<=q<t+span for t,part,span,label in entries)
            base=levels[m-1][i]
            assert base>0,(i,q,p)
            last=j==len(seq)-1 or q+d<seq[j+1]['t']
            prev=p if j==0 else seq[j-1]['p']
            if pre:
                inner=i==1 and d==.25
                if inner:
                    accent=[1,0,-2,0,1,-2,0,-3][round(q*4)%8]
                    gate=.97 if q%2<1.75 else .87
                else:
                    accent=(1 if q%2==0 else -1 if q%1==0 else -3)
                    gate=1.003 if i in (0,1) else .965
                if i==0 and p>=79:accent-=2
                if i==0 and q in [20,73,172,204,217]:accent+=3
                if i==3 and q in [64,66,68,70,72]:accent+=1
                if q%4>=3.5 and not inner:accent-=1.5
                lag=[.008,.002,-.003,-.008][i]
                if i==0 and q in [16,24,72,156,204,217]:lag+=.013
                if q in [196,222]:lag*=1.6
                if i==3 and q<16:accent-=1
                if not inner and last:gate=.93
            else:
                accent=(1.6 if q%2==0 else .6 if q%1==0 else -2)
                if d<=.25:accent-=1
                if lead:accent+=2.5
                gate=.96 if d<=.25 else .927
                if abs(p-prev)>=6:gate=.86
                if d>=1:gate=.954
                if last:gate=.85
                if 70<=q<91 or 144<=q<155 or 172<=q:gate=.987 if d<=.75 else .958
                if 192<=q<194 and i==1:accent-=7
                if 144<=q<148 and i==1:accent-=2
                if 148<=q<152 and i==0:accent+=2
                if 163<=q<172 and i==0:accent+=1.5
                lag=[.003,-.005][i]
            accent+=1.15*sin(pi*(q/2-.27*i))+.72*sin(pi*q/10+i)
            if abs(p-prev)>6:accent+=1
            if j+1<len(seq) and seq[j+1]['p']==p:gate=min(gate,.89)
            lag+=.004*sin(q*1.51+i)
            t=max(0,time(q)+lag)
            off=t+gate*(time(q+d)-time(q))
            vel=round(base+accent)
            e['v']=vel;e['gate']=gate
            notes.append([round(t,6),round(off,6),p,vel,offsets[p%12],0,1,0,0,i,q,int(lead),d])
    return dict(p=code,edition='cantabile',scoreTime=time(n),seconds=time(n)+3.8,
                ring=[20,72,176,204]if pre else [],room=[.215,2.22,-.12]if pre else [.169,1.9,-.08],
                meter=4,notes=sorted(notes),voices=[v['name']for v in s['voices']],end=n,pedal=pedals,
                clock=[round(time(k/2),6)for k in range(2*n+1)],entries=s['subject_entries'],cues=cues,changes=[],
                title=s['metadata']['subtitle'],composer=s['metadata']['composer'])

def first():
    rows,levels,pedals=prelude()
    tempo=[(0,74),(12,76),(16,73),(28,77),(52,78),(60,76),(64,71),(72,72),(83,74),
           (90,71),(92,76),(108,78),(124,80),(140,79),(144,75),(154,73),(156,77),(172,80),
           (184,77),(192,73),(198,69),(200,74),(208,73),(216,72),(220,68),(222,61),(224,55)]
    cues=[(0,'The borrowed hands'),(16,'The king'),(64,'E-flat minor'),(92,'The wheel turns'),
          (144,'A tune below'),(156,'One breath'),(192,'B to C'),(199,'An extra step')]
    labels=[(16,0,12,'The Royal Theme'),(64,1,6,'From VIII'),(144,3,4,'The leap below'),(199,0,10,'The extra step')]
    s=movement('01p','Prelude I in C major · Through the twenty-four keys',
               'After Sam and Claude. Opening from J. S. Bach, BWV 846. Royal Theme from BWV 1079 and a memory of BWV 853.',
               rows,tempo,cues,labels,'Andante, sempre misurato')
    return s,play(s,'01p',levels,pedals,labels,cues)

def second():
    """Keep the eight stretto pairs themselves as the pillars of the fugue.
    Between the pillars write a new answer to the question posed in the prelude.
    Source addresses stay fixed even where the answer takes extra measures.
    """
    src=REPO/'cycle/01-c-major/fugue.json'
    if not src.exists():src=REPO/'01f.json'
    old=json.loads(src.read_text())
    rows=[dict(name='Treble',clef='treble',events=[]),dict(name='Bass',clef='bass',events=[])]
    end=0
    def take(start,stop,octaves=(0,0),replace=None):
        nonlocal end
        for i,v in enumerate(old['voices']):
            if replace and replace[i] is not None:
                line(rows,i,end,replace[i],stop-start)
                continue
            for n in v['events']:
                if start<=n['t']<stop:
                    x={k:n[k]for k in ['t','d','p','v','spell']}
                    x['p']+=12*octaves[i]
                    x['d']=min(x['d'],stop-x['t'])
                    x['t']+=end-start
                    rows[i]['events'].append(x)
        end+=stop-start
    def add(q,s,b):
        nonlocal end
        line(rows,0,end,s,q);line(rows,1,end,b,q)
        end+=q
    take(0,4)
    # Give the busy answer two long notes of its own.
    take(4,12,replace=(None,'a3/4 g3 f3 e3/4 a3 b3/4 e3 f3 g3/1 f3/1 c3 d3 b2 c3'))
    take(12,16)
    take(16,24,replace=('e5/4 d5 a4 b4/4 e5 d5/4 b4 c5 d5/1 c5/1 g4 a4 f#4 g4',None))
    # A minor at the first overlap.
    add(3.5,'c5/3 b4/1 a4/4 ~/2 g#4/4','e3 c3 f3 d3 e3 b2 e2')
    take(27.5,40)
    take(40,43.5,replace=('c5/4 b4/4 g4 a4 f#4',None))
    take(43.5,56)
    take(56,59.5,replace=(None,'g3 c3 a2 d3 d4 b3 a3'))
    take(59.5,70.5)
    # First interruption. The sixteenth-note turns keep running underneath
    # the suspensions. The treble gets one beat further with each attempt.
    add(1.5,'g5 f5 e5','e3 d3 c3')
    add(4,'~/4 d5/8 c5/4','f3/1 g3/1 a3/1 g3/1 bb3 f3 e3/1 f3/1 g3/1 f3/1 a3 e3')
    add(4,'~/4 bb4/8 a4/4','d3/1 e3/1 f3/1 e3/1 g3 d3 c3/1 d3/1 e3/1 d3/1 f3 c3')
    add(4,'~/4 g4/4 c5/3 bb4/1 a4 g4','bb2 d3 e3/1 d3/1 c3/1 bb2/1 a2/4 f3 e3')
    add(4,'f4 a4 d5/3 c5/1 bb4/4 g4/4','d3/4 bb2/4 g2/4 bb2/4')
    add(3.5,'a4/4 e5 c#5 d5/1 e5/1 d5/1 c#5/1 -','c#3 e3 a2 g2 f2 e2 a2')
    assert end==91.5
    take(83.5,94)
    add(3.5,'f5/3 e5/1 d5 c5 bb4 g4 c5','d3 f3 bb2 a2 g2 e3/4')
    take(97.5,108)
    add(3.5,'-/2 c5/1 b4/1 a4/1 g4/1 f4 a4 d5 c5','~/2 e3/4 d3 c3 b2 a2')
    take(111.5,121)
    add(4.5,'a5/1 g5/1 f#5/1 e5/1 f#5 d5 b4 d5 c5 a4 c5',
        'd3/4 d4 b3 g3/1 a3/1 b3/1 g3/1 f#3 d3 a3')
    take(125.5,132)
    take(132,133.5,replace=(None,'d4 e4 b3'))
    # Second interruption. Let the borrowed bass in the prelude grow
    # an altered sixth. Its echo in the treble puts the ladder in C minor.
    add(2.5,'g5/4 e5 c5 g4','e3 c3 g2 c3 g2')
    add(4,'eb5/6 d5 c5/4 b4/4','c3/3 d3/1 eb3 c3 ab3/4 g3/4')
    add(4,'c5/3 d5/1 eb5 c5 ab5/4 g5/4','eb3 c3 g3 eb3 f3/4 eb3/4')
    add(4,'f5/6 eb5 d5/4 ~/4','d3/4 bb2/4 g2/4 b2/4')
    add(4,'g4/4 c5/3 d5/1 e5 c5 f5/4','c3/4 e3/4 g3 a3 d3/4')
    add(3.5,'~/4 e5/3 f5/1 d5 e5 f5','b2 d3 c3/3 d3/1 b2 c3 a2')
    assert end==163.5
    # On the last rung, invert the answer directly under the call.
    take(143.5,152,octaves=(-1,0))
    # The borrowed subject returns once the ascent has stopped.
    take(152,156,octaves=(-1,0))
    add(4,'~/3 f5/1 e5/1 d5/1 c5/1 b4/1 c5/4 e5/4','c3/6 d3 e3/4 c3/4')
    add(4,'f5/6 eb5 d5/4 c5/4','ab3/4 g3/4 f3 ab3 g3 c3')
    add(4,'b4/3 a4/1 g4/4 a4 b4 c5/3 d5/1','g2/4 b2/4 c3 d3 e3/4')
    add(4,'e5/4 d5/4 ~/4 c5 b4','g3 a3/1 g3/1 f3/1 e3/1 d3/1 c3/1 b2/4 g2/4')
    # One quiet last arpeggio on the original C. The two voices
    # release the semitone in opposite directions before the cadence.
    add(4,'c5/4 g4 c5/3 d5/1 e5 c5 g5/2','c3/1 e3/1 g3/1 c4/1 e4/1 c4/1 g3/1 e3/1 a3 e3 f3 d3')
    add(4,'~/2 f5/1 e5/1 d5/1 c5/1 d5 g4 a4/1 b4/1 c5/1 b4/1 e5','e3/4 f3/4 e3 d3 c3/4')
    add(4,'f5 g5 ab5/6 g5 f5/4','a2 c3 f3/4 ~/2 e3 d3 b2')
    add(4,'e5/4 d5/4 c5/8','g2/8 c3/8')
    assert end==208,end
    levels=[
      (56,54),(61,48),(59,50),(52,53),(50,61),(49,59),(57,53),
      (61,53),(59,59),(51,60),(51,55),(48,57),(59,55),(59,50),(55,51),
      (49,61),(60,55),(57,52),(50,52),(53,50),(54,48),(57,51),(57,49),
      (63,54),(60,60),(56,60),(48,61),(58,57),(61,54),(58,51),
      (61,59),(62,58),(60,54),(64,58),(67,60),(65,59),
      (57,56),(53,60),(64,50),(55,51),(60,53),(63,59),(66,62),
      (58,50),(55,58),(62,60),(54,54),(54,50),(57,49),(60,49),(59,53),(54,49)]
    assert len(levels)*4==end
    tempo=[(0,109),(16,112),(27.5,111),(55,114),(69,112),(73,108),(89,107),
           (92,112),(119,115),(134,116),(141,114),(144,106),(152,107),(160,112),
           (164,114),(171,109),(176,107),(186,106),(192,107),(199,107),(204,101),(206,89),(208,81)]
    cues=[(0,'Bach, interrupted'),(27.5,'Eight eighths apart'),(43.5,'Seven'),(59.5,'Six'),
          (70.5,'The first interruption'),(91.5,'Five'),(105.5,'Four'),(119.5,'Three'),
          (133.5,'Two'),(144,'The other sixth'),(163.5,'One'),(172,'The old tune returns'),
          (192,'One last time')]
    entries=[]
    for n in old['subject_entries']:
        q=n['t']
        if q>152:continue
        entries.append((q+(20 if q>=143.5 else 8 if q>=83.5 else 0),n['voice'],7.5,n['label']))
    entries.extend([(143.5,1,4.5,'In the minor'),(147.5,0,4.5,'The altered sixth'),
                    (172.5,0,4,'Bach'),(175,1,9,'The larger leap'),(193,0,8,'At last')])
    pedals=[[q+.02,q+1-.02,.70]for q in list(range(72,90))+list(range(144,156))+list(range(176,192))+list(range(192,194))+list(range(200,206))]
    pedals.append([206.02,207.98,.98])
    s=movement('01f','Fugue I in C major · The ladder',
               'After Sam and Claude, Scala strettarum. The first few notes of J. S. Bach, BWV 846, return near the end.',
               rows,tempo,cues,entries,'Allegro, con garbo')
    return s,play(s,'01f',levels,pedals,entries,cues)

def build():
    return {'01p':first(),'01f':second()}
