"""XXI • Quattro sol. Four even notes that cannot come home.

Lower case means the B-flat major signature, capitals A, D and G flatten
the note. Numbers after / count quavers. ~ extends the previous note.
"""
from pathlib import Path
import json, os
from math import sin,pi

def repository():
    env=os.environ.get("CLAVIER_REPO")
    if env: return Path(env)
    return next(p for p in Path(__file__).resolve().parents if (p/'tools/render_music.py').exists())

PC={'A':(8,'aes'),'a':(9,'a'),'b':(10,'bes'),'B':(11,'b'),'c':(0,'c'),
    'x':(-1,'ces'),'D':(1,'des'),'d':(2,'d'),'e':(3,'ees'),'E':(4,'e'),
    'f':(5,'f'),'G':(6,'ges'),'g':(7,'g'),'s':(6,'fis')}

def put(seq,start,row,length):
    q=start
    for tok in (row if row!='-' else '').split():
        a,_,dur=tok.partition('/')
        d=float(dur or '1')*.5
        if a=='~':
            prev=seq[-1]
            assert prev['t']+prev['d']==q,(start,row,prev)
            prev['d']+=d
        elif a!='-':
            chrom,spell=PC[a[0]]
            n=12*(int(a[1])+1)+chrom
            seq.append(dict(t=q,d=d,p=n,spell=spell,v=58))
        q+=d
    assert q==start+length or row=='-',(start,row,q-start,length)

def original(f):
    root=repository()
    src=root/'cycle/21-b-flat-major'/('fugue.json' if f else 'prelude.json')
    if not src.is_file():src=root/('21f.json' if f else '21p.json')
    return json.loads(src.read_text())

# Quattro sol. Under the same four notes let the line below change its mind.
# The first descent is a lament. The second grows into an appeal.
NEW={
 3:'g5 g5 g5 g5 f5/2 e5/2 | b4/3 g4 c5/2 b4/2 | g3/2 e4/2 a3/2 g3/2 | e3/2 c3/2 d3/2 e3/2',
 4:'d5/2 c5/2 b4 a4 b4/2 | g4 g4 g4 g4 f4/2 E4/2 | b3/2 c4/6 | g2/2 e3/2 d3/2 c3/2',
 7:'e5/2 d5 c5 d5/2 - g5 | a4/2 b4/2 f4/4 | f4/4 b3/4 | f3/2 g3/2 b2/4',
 8:'~/2 f5/2 ~/2 e5 d5 | e4/2 f4/4 g4 f4 | c4/4 b3/4 | a2/4 A2/4',
 9:'e5/3 d5 e5/2 c5/2 | b4/4 ~/2 a4/2 | b3/4 e4/4 | g2/4 G2/4',
 10:'d5/2 b4/2 a4/2 -/2 | b4/2 g4/2 f4 e4 d4 c4 | f4/2 e4/2 c4/2 b3 a3 | f2/8',
 11:'- g5 f5 e5 d5/2 c5/2 | b4/4 f4/2 e4/2 | d4/2 c4/6 | b2/4 a2/4',
 12:'~/2 d5/2 e5/3 d5 | f4/2 ~/2 g4/2 f4/2 | b3/4 ~/4 | A2/4 g2/4',
 13:'c5/2 b4 a4 b4/3 c5 | e4/2 f4/2 g4/2 e4/2 | g3/2 d4/2 b3/2 c4/2 | a2/2 b2/2 e3/2 g3/2',
 14:'d5/2 e5/2 f5/3 e5 | f4/2 g4/2 b4/3 a4 | b3/4 d4/2 c4/2 | b2/2 g2/2 f2/4',
 17:'- | b4/2 a4 g4 f4/2 e4/2 | g3 g3 g3 g3 b3/2 a3/2 | e3/2 c3/2 g2/2 f2/2',
 18:'d5/2 g5/2 f5 e5 d5 c5 | f4/2 b4/2 a4/2 g4/2 | d4/2 e4/2 c4/2 a3/2 | b2/2 g2/2 a2/2 f2/2',
 19:'b4/2 -/2 g5 g5 g5 g5 | f4/2 -/2 b4/2 a4 g4 | d4/2 -/2 e4/3 c4 | b2/2 -/2 e3/2 c3/2',
 20:'f5/3 e5 d5/3 c5 | a4/2 g4/2 f4/2 e4/2 | c4/2 b3/2 ~/2 a3/2 | f3/2 g3/2 b2/2 f2/2',
 21:'b4/4 -/2 g5/2 | d4/4 -/2 b4/2 | b3/4 -/2 e4/2 | b2/4 -/2 e3/2',
 22:'~/2 f5 e5 d5/3 c5 | ~/2 a4 g4 f4/2 e4/2 | c4/3 a3 b3/2 a3/2 | e3/2 f3/2 ~/4',
 23:'d5/8 | f4/8 | b3/8 | -',
}
def prelude():
    s=original(False)
    for i,w in enumerate(s['voices']):
        source=w['events']
        seq=[]
        for j in range(1,24):
            q=4*(j-1)
            if j in NEW:put(seq,q,NEW[j].split('|')[i].strip(),4)
            old={1:1,2:2,5:3,6:4,15:8,16:1,17:10,23:12}.get(j)
            if old and (j!=17 or i==0) and (j!=23 or i==3):
                for e in source:
                    if e['t']//4==old-1:
                        nxt=dict(e,t=q+e['t']%4)
                        if j==16 and i==2 and nxt['t']==63:
                            nxt.update(p=58,spell='bes')
                        seq.append(nxt)
        w['events']=seq
    s['subject_entries']=[dict(t=t,voice=i,label=l) for t,i,l in (
            (.5,0,'Arioso'),(8,0,'Quattro sol'),(12,1,'Echo'),(16.5,0,'Arioso on F'),
            (26,3,'Lamento'),(42,3,'Lamento'),(56,3,'Posthorn'),
            (60.5,0,'Arioso'),(64,2,'Quattro sol'),(74,0,'Quattro sol'))]
    return s

def fugue():
    s=original(True)
    vv=s['voices']
    def replace(i,q,end,row):
        seq=vv[i]['events']
        seq[:]=[e for e in seq if not q<=e['t']<end]
        for e in seq:
            if e['t']<q<e['t']+e['d']:e['d']=q-e['t']
        put(seq,q,row,end-q)
        seq.sort(key=lambda e:e['t'])

    # First hint on F, before the strangers' cracked answers.
    replace(2,80,84,'d6 d6 d6 d6 c6 b5 a5/1.5 g5/0.5')
    # The fifths draw the company progressively farther away. The
    # flecks of laughter slow into the Arioso's falling sixths. Leave
    # the augmented sixth to three players before F calls everyone back.
    replace(7,98,100,'e5/1.5 D5/0.5 b4/2')
    for q,voices in [(100,[10,12]),(108,[2,6,15]),(116,[5,7,9,12,13,15,19])]:
        for i in voices:replace(i,q,q+8,'-')
    replace(2,106,108,'A5/1.5 G5/0.5 e5/2')
    replace(7,114,116,'D5/1.5 x5/0.5 A4/2')
    replace(19,116,122,'b3/2 A3/2 G3/2 f3/2 G3/2 b3/2')
    replace(9,120,122,'D6/1.5 x6/0.5 b5/2')
    replace(9,122,124,'b5/4')
    # Take the entire crowd away on the G of Bach's bass. The turn at
    # the top hangs, incomplete. Then the voices rush in from below.
    for i in range(22):
        if i==20:continue
        comeback={0:194,1:196,2:192,3:194,4:190,6:190,7:191.5,8:193.5,
                  9:192,10:194,11:192,13:192,14:194.5,15:194,16:194,
                  17:192.5,18:190,19:192,21:190}.get(i,196)
        replace(i,188,comeback,'-')
    replace(0,190,194,'f6 e6 d6/1.5 c6/0.5 b5/2 g5/2')
    replace(7,189.5,191.5,'d4 c4/2 a3')
    # The second farewell starts as a distant octave answer. Let the
    # reprise turn into the four knocks in three different registers.
    # Three at the last attempt. The postillion answers the silence.
    replace(2,210,216,'g6 g6 g6 g6 f6/2 e6/2 d6/3 c6')
    replace(17,210,216,'b4/2 a4 g4 a4/2 g4/2 f4/4')
    replace(14,210,216,'-')
    replace(0,214,216,'-')
    replace(12,212,216,'g5 g5 g5 g5 f5/3 e5')
    replace(2,216,218,'b5/2 -/2')
    replace(12,216,224,'d5/2 -/2 g4 g4 g4 - -/8')
    # Nothing above the relay after partial four. Leave its original
    # cents and finger lengths intact, including Corno IV stepping out.
    for i,w in enumerate(vv):
        e=w['events'][-1]
        assert e['t']+e['d']==264
    entries=[e for e in s['subject_entries'] if e['t']!=188]
    for e in entries:
        if e['t']==184.5:e['label']='Arioso, interrupted at the summit'
        if e['t']==184:e['label']='Posthorn, broken off'
        if e['t']==206.5:e['label']='Arioso, the far answer'
    s['subject_entries']=sorted(entries+[dict(t=q,voice=i,label=l)for q,i,l in [
            (188,20,'Quattro sol, the missing notes'),(210,2,'Quattro sol'),
            (212,12,'Echo'),(218,12,'Three knocks'),(252,18,'Corno IV')]],key=lambda e:e['t'])
    return s

FT=[(0,80),(20,83),(32,81),(45,83),(52,72),(66,72),(78,77),(84,78),
    (111,82),(116,77),(130,82),(138,79),(141,71),(144,83),(160,85),
    (164,78),(176,82),(185,78),(188,71),(190,74),(194,78),(198,66),
    (205,65),(210,64),(216,60),(225,68),(236,74),(244,63),(252,60),(260,54)]
PT=[(0,55),(10,56),(16,54),(21,57),(26,53),(37,52),(44,55),(53,57),
    (56,51),(60,56),(68,56),(72,52),(76,53),(80,49),(84,49),(88,45)]
P_MARKS=[(0,'The friends'),(8,'Four Gs'),(16,'The answer on F'),
         (26,'Two descents'),(56,'The coach'),(64,'Four Gs in the tenor'),
         (74,'Once more'),(83,'One G')]
TOUCH=[
 (61,53,46,50),(63,55,46,51),(60,53,49,51),(57,60,46,51),
 (65,57,49,53),(62,55,48,50),(57,53,48,50),(62,54,50,55),
 (64,57,53,56),(57,57,52,51),(64,55,50,55),(68,58,54,57),
 (66,57,54,56),(69,60,55,55),(60,55,52,60),(60,53,46,48),
 (56,51,62,49),(63,56,52,50),(57,49,46,48),(57,52,47,48),
 (53,48,46,45),(55,48,46,45),(48,45,44,51)]
def perform(f,s):
    from render_music import tempo_points,seconds_at
    if f:
        from performance import compile_score
        from reading import play
        # Preserve the voice-by-voice shaping of the three expositions.
        old=play(compile_score('21f','air'))
        keys={(n[9],n[10],n[2]):n for n in old['notes']}
    m=s['metadata']
    end=264 if f else 92
    m.pop('score_tagline',None)
    m.pop('edition',None)
    if not f:
        m['markers']=[dict(t=q,label=l) for q,l in P_MARKS]
        m['subtitle']='Prelude XXI in B-flat major · Arioso, Quattro sol'
    else:
        m['markers']+=[dict(t=100,label='The laughter subsides')]
        m['markers']+=[dict(t=188,label='The missing notes'),dict(t=210,label='Four, four, three')]
        m['markers'].sort(key=lambda e:e['t'])
    m['tempo_map']=[[q,b,'ramp']for q,b in (FT if f else PT)]
    m['bpm']=m['tempo_map'][0][1]
    pts=tempo_points(m)
    def t(q):return seconds_at(q,pts)+.005*sin(pi*q/2)
    notes=[]
    for i,w in enumerate(s['voices']):
        seq=w['events']
        for j,e in enumerate(seq):
            q,d,p=e['t'],e['d'],e['p']
            e['bar']=1+int(q//4)
            if j:assert seq[j-1]['t']+seq[j-1]['d']<=q,(i,q,seq[j-1])
            lead=1.4*sin(q*.7+i)+1.2*sin(q*.36-i*.5)
            offset=.003*sin(q+i)
            gate=.983
            if f:
                n=keys.get((i,q,p))
                accent=bool(n and n[11])
                v=n[3] if n else 56+lead
                gate=.965 if accent or w['name'].startswith('Amico') else .888
                if n:
                    gate=(n[1]-n[0])/(seconds_at(q+d,pts)-seconds_at(q,pts))
                    gate=max(.77,min(.991,gate))
                if i==2 and 80<=q<84:v=62-.9*(q-80);gate=.78
                if 98<=q<124:
                    v-=.45*(q-98)
                    if i in (7,2) and 6<=(q-84)%8:v=57+lead-.50*(q-98);gate=.985
                    if i==9 and q>=120:v=58+lead;gate=.995
                    if q>=122 and i==11:v=61-.7*(q-122)
                if 182<=q<188:
                    if i==20:v=72+lead;gate=.859
                    elif i==0:v=64+lead
                    else:v-=3
                if 188<=q<190:
                    if i==20:v=[70,65,68,71][int(2*(q-188))];gate=.775;accent=True
                    else:v=47
                if 190<=q<196:
                    if i==0:v=64+lead
                    if i==20:v=72+lead
                    elif i not in (0,10,6):v-=2
                if q>=198 and d>=10:gate=1
                if 198<=q<210 and d<10:
                    v=lead+({12:60,7:54,6:47,2:57,17:50}.get(i,51))
                    gate=.997
                if 210<=q<220 and i in (2,12,17):
                    if i==2:v=59-(q-210)*1.8+lead
                    if i==17:v=48+lead
                    if i==12:v=57-(q-212)*1.3+lead
                    gate=.994
                    if p%12==7:gate=.751;accent=True
                    if q>=218:v+=6
                if 216<=q<245 and (i!=12 or q>=230):
                    v=54-.40*(q-216)+2.8*sin((q-217)*pi/8)
                    if d<2:v+={0:2,.5:4,.75:-2}[q%1];gate=.866
                if q>=252:gate=.787 if d<=.5 else .998
            else:
                v=TOUCH[int(q//4)][i]+lead
                v+=2 if q%2==0 else 0 if q%1==0 else -1.5 if q%.5==0 else -2.4
                offset+=[.006,.004,-.003,-.007][i]
                accent=(i==0 or q in (12,26,56,64) or i==3 and 56<=q<60)
                if i==0 and q in (3.75,19.75,27.5,63.75,83):v+=3
                if i==3 and q>=88:v-=1.8*(q-88)
                if i==3 and 56<=q<60:gate=.719 if d<1 else .897
                if i==3 and d==.5 and q<24:gate=.886
                if i<3 and d<.5:gate=.99
                if (i,q//2) in ((0,4),(1,6),(2,32),(0,37)):
                    v+=[1,-2,0,3][int((q%2)*2)]
                    gate=.791;accent=True
                if q+d in (8,16,24,40,58,73,82):gate=.892
            v=round(v)
            e.update(v=v,gate=gate)
            pan=(.5-i/(len(s['voices'])-1))*.37
            onset=max(0,t(q)+offset)
            off=min(t(end),onset+gate*(t(q+d)-t(q)))
            notes.append([round(onset,6),round(off,6),p,v,e.get('cents',0),0,1,pan,0,i,q,int(accent),d])
    pedal=[]
    for q in range(end):
        if f:
            if q>=216 or q in (187,188,189):continue
            if q<198 and q%2:continue
            depth=.50 if q<198 else .758
        else:
            depth=.79 if q>=24 else .62
            if 56<=q<60 or q in (73,82):continue
        pedal.append([q+.03,q+.90,depth])
    return dict(p='21f' if f else '21p',edition='cantabile',scoreTime=t(end),seconds=t(end)+3.7,
            ring=[],room=[.208,2.4,-.07],meter=4,notes=sorted(notes),
            voices=[w['name'] for w in s['voices']],end=end,pedal=pedal,
            clock=[round(t(x/2),6) for x in range(end*2+1)],entries=s['subject_entries'],
            cues=[(e['t'],e['label'])for e in m['markers']],changes=[],
            title=m['subtitle'],composer=m['composer'])

def build():
    out={}
    for f,s in enumerate((prelude(),fugue())):
        a=perform(f,s)
        out[a['p']]=s,a
    return out
