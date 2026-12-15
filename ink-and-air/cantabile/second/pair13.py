"""XIII in F-sharp. Aria and Fuga canonica sopra il fondamento di Goldberg.

An eighth takes one unit in this manuscript. Small letters belong to the
F-sharp major scale. E D A are natural. ~ continues the previous sound.
"""
from pathlib import Path
import os,sys,json
from copy import deepcopy
from fractions import Fraction
from math import sin,pi
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('CLAVIER_REPO') or next(p for p in HERE.parents if (p/'tools/render_music.py').is_file()))
sys.path.insert(0,str(ROOT/'tools'))
from render_music import tempo_points,seconds_at

pcs={'f':(6,'fis'),'g':(8,'gis'),'a':(10,'ais'),'b':(11,'b'),
     'c':(1,'cis'),'d':(3,'dis'),'e':(5,'eis'),'E':(4,'e'),
     'D':(2,'d'),'A':(9,'a'),'F':(7,'fisis'),'B':(12,'bis')}
# Soprano, alto, ground. First a decorated dance, then the other hand
# submits its own reading of the same song. The second cadence comes home
# an octave closer to the ground, so the fugue can begin almost inside it.
aria="""
a4/2 f5/3 g5/0.5 f5/0.25 e5/0.25 | f4/3 g4 a4 c5 | f3/4 c3/2
f5 e5 g5/3 f5/0.5 e5/0.5 | ~/2 b4/3 a4/0.5 g4/0.5 | e3/3 c3/3
d5/2 a5/3 g5/0.5 f5/0.5 | f4/2 a4/4 | d3/4 f3/2
g5/1.5 f5/0.5 e5/2 d5 c5 | c5/2 b4/2 g4/2 | c3/4 b2/2
a4/1.5 b4/0.5 c5/2 f5/2 | f4/2 a4/3 c5 | a2/4 f3/2
~ g5 b5/3 a5/0.5 g5/0.5 | d5/3 c5 d5/2 | b2/4 d3/2
c6/2 a5 g5 a5/0.25 g5/0.25 a5/0.25 g5/0.25 f5/0.5 g5/0.5 | e5/2 c5/2 b4/2 | c3/2 f3 g3 c3/2
f5/3 c5 a4 g4 | a4/3 g4 f4 e4 | f3/3 e3 f3 g3
- | a3/2 f4/3 g4/0.5 f4/0.25 e4/0.25 | f2/4 a2/2
-/2 c5/3 b4 | f4 e4 g4/3 f4/0.5 e4/0.5 | e3/2 c3/4
a4/2 d5/3 c5 | d4/2 a4/2 f4/2 | d3/4 f3/2
b4 a4 g4/3 - | e4/2 g3/2 c4/2 | c3/4 b2/2
a4/2 f5/2 E5 d5 | f4/2 c5 b4 a4 g4 | a2/4 f3/2
~/2 D5/2 c5 b4 | f4/3 D4 b3/2 | b2/4 g2/2
a4 b4 c5/2 b4/0.5 g4/0.5 a4/0.5 g4/0.5 | c4/2 e4/2 d4/0.5 e4/0.5 c4 | c3/2 g3/2 c3/2
f4/6 | c4/3 a3/3 | f2/6
"""
def append(events,q,text):
    if text=='-':return
    start=q
    for tok in text.split():
        k,_,d=tok.partition('/')
        value=Fraction(d or 1)/2
        if k=='~':
            x=events[-1]
            assert abs(x['t']+x['d']-float(q))<1e-7,(start,text,x)
            x['d']+=float(value)
        elif k!='-':
            p,spell=pcs[k[0]]
            events.append(dict(t=float(q),d=float(value),p=p+12*(int(k[1])+1),spell=spell,v=60))
        q+=value
    assert q==start+3,(start,text,q)
def prelude():
    parts=[dict(name=name,clef=clef,events=[])for name,clef in (
        ('Aria','treble'),('Alto','treble'),('Fondamento','bass'))]
    for j,line in enumerate(aria.strip().splitlines()):
        for row,part in zip(line.split('|'),parts,strict=True):
            append(part['events'],3*j,row.strip())
    keys=[(0,'Aria'),(12,'The upper turn'),(24,'One octave lower'),(36,'The borrowed notes')]
    tempo=[(0,54),(8,55),(18,55),(21,53),(24,53),(27,55),(33,56),(38,54),(42,53),(44,52),(45,49),(48,49)]
    meta=dict(title='The Well-Tempered clAIvier',subtitle='XIII · Aria in F-sharp major',
              composer='After Sam and Claude. Ground from J. S. Bach, BWV 988.',
              key='F#',mode='major',meter=[3,4],bpm=tempo[0][1],tempo_text='Sarabanda, con grazia',
              markers=[dict(t=q,label=t)for q,t in keys],tempo_map=[[q,b,'ramp']for q,b in tempo])
    return dict(voices=parts,metadata=meta,subject_entries=[dict(voice=i,t=q,label=t) for i,q,t in
        [(0,0,'The sixth'),(1,24,'One octave lower')]])

balance_p=[
 (58,45,49),(60,48,48),(62,47,51),(57,48,48),
 (58,49,52),(63,53,51),(66,51,54),(56,46,46),
 (0,56,47),(49,60,46),(52,58,48),(58,53,49),
 (63,55,50),(59,49,51),(56,51,45),(46,43,42)]
def play(s,code):
    m=s['metadata']
    pre=code=='13p'
    touches=balance_p if pre else balance_f
    ends=3*len(touches)
    voices=s['voices'];points=tempo_points(m)
    def stamp(q):return seconds_at(q,points)+.006*sin(2*pi*q/3)
    notes=[]
    for i,v in enumerate(voices):
        for j,n in enumerate(v['events']):
            t,p,d=n['t'],n['p'],n['d']
            bar=int(t//3)
            rel=t%3
            level=touches[bar][i];assert level,(i,n)
            if pre:
                head=bool((i==0 and t<6) or (i==1 and 24<=t<30))
                stress=2.6 if rel==1 and i<2 else 1.5 if not rel else -2.2 if rel%1 else 0
                if p>=79:stress-=(p-78)*.64
                if d<.5:stress-=2.2 if d==.25 else 4
                if t+d==24:stress-=3
                if i==0 and t in (1,25,38.25):stress+=1
                gate=.985 if i<2 else .936
                if d<.5:gate=.893
                if t+d in (12,24,45):gate=.88 if d<1 else .957
                if i==2 and t==24:gate=.965
            else:
                stress,gate,head=finger(i,n)
            lag=-.007 if i==len(voices)-1 else .006 if i==0 else .002
            lag+=.0045*sin(t*pi*.45+i)
            if head:lag-=.003
            if pre and i==0 and t in (1,7,16,18,39):lag+=.013
            if d<.25:lag+=.005
            delta=1.3*sin(t*pi/3-.2+i)+.97*sin(t*pi/9+i*.3)
            n['v']=vel=round(level+stress+delta)
            n['gate']=gate
            begin=max(0,stamp(t)+lag)
            release=begin+gate*(stamp(t+d)-stamp(t))
            notes.append([round(begin,6),round(release,6),p,vel,0,0,1,round(.17-.34*i/(len(voices)-1),3),0,i,t,int(head),d])
    clock=[round(stamp(j/2),6)for j in range(ends*2+1)]
    cues=[(a['t'],a['label'])for a in m['markers']]
    return dict(p=code,edition='cantabile',scoreTime=clock[-1],seconds=clock[-1]+3.4,room=[.216,2.23,-.09],
                notes=sorted(notes),meter=3,end=ends,clock=clock,voices=[v['name']for v in voices],cues=cues,
                composer=m['composer'],title=m['subtitle'],entries=s['subject_entries'],changes=[],pedal=pedal(pre))
def pedal(pre):
    pulses=[]
    for j in range(1,1+(len(balance_p)if pre else len(balance_f))):
        if pre:
            pivots=[0,1,2]
            if j in (1,3,4,5,6,8,9,10,11,12,13,14):pivots=[0,1.5]
            if j==16:pivots=[0]
            depth=.955 if j==16 else .81
        else:
            pivots,depth=pedal_f(j)
        q=3*(j-1)
        for start,end in zip(pivots,pivots[1:]+[3]):
            pulses.append([q+start+.022,q+end-.026,depth])
    return pulses

# The four-part cycle contains two exact canons by inversion and the two
# songs in Var.30. The new lines live outside these pairs. Keep the written
# chromatic adjustments of the old answers in G-sharp and F-sharp minor.
canon_spans=[(0,3,6,1,2),(0,12,15,1,1),(0,19,22,1,2),(0,29,33,2,1),
             (1,39,44,2,2),(1,47,50,0,2)]

# A pair can share the gesture. At the return the alto provides the
# first note of the sixth, then continues the canon below the soprano.
changes={
 0:{
     7:'a4/2 f5/3 g5/0.5 f5/0.25 e5/0.25',
     8:'g5/2 b5/4',
     9:'g5/3 f5 e5/2',
    23:'d5/2 b5/3 a5/0.5 g5/0.5',
    24:'g5/3 f5 E5 c5',
    25:'a5/2 F5/2 d5 c5',
    39:'-/2 f5/3 g5/0.5 f5/0.25 e5/0.25',
    40:'f5 e5 g5/4',
    41:'d5/2 a5/3 g5/0.5 f5/0.5',
    42:'g5/1.5 f5/0.5 e5/2 g5 e5',
    43:'f5/2 c6/4',
    44:'~/2 b5/2 g5 f5',
    45:'e5/2 g5/3 f5/0.5 e5/0.5',
    57:'-/3 f5/2 g5/0.5 f5/0.25 e5/0.25',
    58:'f5/3 g5/3',
 },
 1:{
     9:'e5/2 -/4',
    10:'a4/2 -/4',
    25:'a4/3 b4 a4 F4',
    26:'g4/2 d4/2 g4/2',
    35:'c5/2 -/2 b4/2',
    51:'c5/3 A4 b4/2',
    52:'D5/3 c5 b4/2',
 },
 2:{
    14:'-/2 c4/2 a3/2',
    15:'b3/3 a3 g3 f3',
    16:'g3/2 c4/2 b3/2',
    19:'~/3 c4 b3/2',
    20:'c4/2 a3/2 c4/2',
    23:'-/2 d4/2 g3/2',
    24:'g3/2 c4/3 b3',
    25:'-',
    51:'A3/2 f4/3 g4/0.5 f4/0.5',
    52:'~ E4 D4/2 f4/2',
    53:'e4/2 c4/2 g3/2',
 },
 3:{
     3:'f3/4 c3/2',
     4:'e3/4 c3/2',
    15:'d3/4 b2/2',
    18:'b2/3 a2 g2 f2',
    22:'d3/6',
    23:'b2/4 g2/2',
    24:'c3/4 E3/2',
    31:'e2/2 -/1.5 c2/2.5',
    32:'f2/4 a2/2',
    45:'c3/4 c2/2',
    47:'f3/4 A2/2',
    53:'c3/4 c2/2',
 },
}

def fugue():
    filename=next((ROOT/'cycle').glob('13-*/fugue.json'))
    s=json.loads(filename.read_text())
    before=deepcopy(s['voices'])
    for i,edits in changes.items():
        v=s['voices'][i]
        rows=v['events'];seq=[]
        for j in range(1,64):
            q=(j-1)*3
            if j in edits:
                if seq and seq[-1]['t']+seq[-1]['d']>q:seq[-1]['d']=q-seq[-1]['t']
                append(seq,q,edits[j])
            else:
                seq.extend(x for x in rows if q<=x['t']<q+3)
        v['events']=seq
        for x,y in zip(seq,seq[1:]):
            assert x['t']+x['d']<=y['t']+1e-7,(i,x,y)
    def span(lines,i,a,b):
        return [(n['t'],n['d'],n['p'],n['spell'])for n in lines[i]['events'] if a<=n['t']<b]
    for i,a,b,k,delay in canon_spans:
        for v,d in ((i,0),(k,delay)):
            start,end=3*(a+d-1),3*(b+d)
            assert span(before,v,start,end)==span(s['voices'],v,start,end)
    for i,a,b in [(2,161.25,174),(1,167.25,180),(3,174,186),(0,174,186)]:
        assert span(before,i,a,b)==span(s['voices'],i,a,b)
    for key in ('literal_bars',):s.pop(key,None)
    m=s['metadata']
    m.pop('score_tagline',None)
    m['edition']='cantabile'
    m['subtitle']='XIII · Fuga canonica sopra il fondamento di Goldberg'
    m['composer']='After Sam and Claude. Ground and quodlibet after J. S. Bach, BWV 988.'
    m['tempo_text']='Allegretto, leggiero'
    marks=[(0,'The ground in miniature'),(6,'Unison'),(30,'A second'),(54,'A third, in the minor'),
           (78,'A fourth, inverted'),(102,'Bass and stretto'),(114,'A fifth, inverted'),
           (138,'A sixth, in the minor'),(161.25,'Quodlibet')]
    m['markers']=[dict(t=q,label=t)for q,t in marks]
    tempi=[(0,78),(6,79),(21,80),(30,78),(45,81),(51,79),(54,76),(69,76),(75,77),
        (78,80),(96,82),(102,80),(109,79),(114,77),(126,78),(133,77),(138,70),
        (150,70),(159,68),(160.5,72),(161.25,80),(177,80),(183,77),(186,70),(189,69)]
    m['bpm']=tempi[0][1];m['tempo_map']=[[q,v,'ramp']for q,v in tempi]
    return s

balance_f=[
 (0,0,0,60),(0,0,0,57),
 (60,0,0,48),(58,0,0,47),(48,62,0,48),(50,59,0,49),
 (61,52,0,50),(60,53,0,50),(56,49,63,51),(52,44,58,48),
 (0,0,57,48),(61,0,50,49),(53,64,47,51),(55,62,47,49),
 (58,57,49,50),(61,54,51,54),(59,54,48,55),(55,50,55,51),
 (58,0,46,47),(57,0,45,47),(48,60,0,47),(49,60,0,50),
 (61,50,44,51),(58,48,50,51),(61,53,0,51),(56,52,0,49),
 (48,58,0,49),(0,61,0,51),(62,47,0,50),(53,0,64,48),
 (61,0,59,51),(56,0,62,51),(62,0,54,53),(62,0,58,53),
 (56,51,0,65),(60,51,0,64),(64,63,62,53),(56,56,54,55),
 (66,62,0,56),(63,57,0,53),(68,53,63,55),(64,54,62,55),
 (69,56,57,54),(66,56,55,56),(63,54,50,55),(57,49,52,51),
 (49,53,0,45),(0,55,47,45),(57,49,44,48),(60,48,46,48),
 (55,45,60,47),(53,49,58,45),(54,46,47,46),(47,44,47,41),
 (60,0,64,52),(57,50,63,50),(59,62,52,53),(57,61,51,50),
 (61,55,47,62),(61,53,0,61),(61,56,48,62),(58,53,50,54),
 (47,43,42,46)]
def finger(i,n):
    q,p,d=n['t'],n['p'],n['d']
    b=int(q//3)+1
    head=any(j==i and t<=q<t+l for j,t,l in entrances)
    weight=1.75 if q%3==0 else -2.2 if q%1 else .1
    if b>=55:weight=1.8 if q%1.5==0 else -1.4
    if d<.45:weight-=2
    if p>76:weight-=(p-76)*.46
    if d>=2:weight+=1
    if (i,q) in ((0,19),(0,67),(0,115),(0,121),(0,127),(2,151),(0,169)):weight+=2.6
    if d==.75:gate=.85
    elif d<.4:gate=.92
    else:gate=.946
    if head and d>=.5 and d!=.75:gate=.973
    if i==3 and d>=1:gate=.916
    if q+d in (6,30,54,78,114,138,160.5,183):gate=.88
    if b>=47 and b<54:gate=.98
    if b>=55:gate=.847 if d>=.75 else .925
    if q+d>186:gate=.934
    return weight,gate,head
def pedal_f(j):
    if j==1 or j==2:return [],0
    if j>=62:return [0],.975
    if j>=55:return [0,1.5],.62
    if j>=47:return [0,1,2],.82
    if j in (3,5,8,13,14,15,17,18,19,21,22,24,27,29,30,31,32,33,34,35,36,37,38):return [0,1,2],.62
    return [0,1,2],.75
entrances=[(3,0,6),(0,6,6),(1,12,6),(2,24,6),(0,33,6),(1,36,6),(0,54,6),(1,60,6),
  (1,78,6),(0,84,6),(2,87,6),(3,102,6),(1,114,6),(2,120,6),(1,138,6),(0,144,6),
  (2,161.25,12.75),(1,167.25,12.75),(0,162,6),(0,174,12),(3,174,12)]
def build():
    output={}
    for name,compose in [('13p',prelude),('13f',fugue)]:
        s=compose()
        output[name]=s,play(s,name)
    return output
