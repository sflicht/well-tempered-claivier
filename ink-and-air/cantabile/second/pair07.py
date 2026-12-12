"""Pair VII. In the two hands, a game of taking the other hand's note.
An eighth is one unit in the written-out parts. ~ prolongs a sound.
"""
from pathlib import Path
import os,sys,json
from fractions import Fraction
from math import sin,pi
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('CLAVIER_REPO') or next(p for p in HERE.parents if (p/'tools/render_music.py').is_file()))
sys.path.insert(0,str(ROOT/'tools'))
from render_music import tempo_points,seconds_at

pc={'e':(3,'ees'),'F':(5,'f'),'G':(7,'g'),'a':(8,'aes'),'b':(10,'bes'),
    'C':(0,'c'),'D':(2,'d'),'A':(9,'a'),'q':(1,'des'),'r':(6,'fis'),'B':(11,'b')}

# The first three signals remain unaltered. Then let the bass finish the
# obbligato to leave the tenor clear air for its first two notes.
preface=[
 {
    4: 'G5 b5/0.5 G5/0.5 a5 C5 b4/2 -/2',
    5: '-/2 G4 b4/0.5 C5/0.5 b4/2 e5/2',
    6: 'G5/3 F5/0.5 e5/0.5 C5/0.5 D5/0.25 C5/0.25 b4/0.5 D5/0.5 F5 e5/0.5 D5/0.5',
    7: 'e5/2 b4/3 a4/0.5 G4/0.5 a4 F4',
    8: 'C5/3 b4/0.5 A4/0.5 F5 e5 C5/0.5 D5/0.5 C5',
    9: 'D5/2 F5 D5/0.5 C5/0.5 b4/2 -/2',
   10: 'e5 G5/0.5 b5/0.5 C6 b5 G5/3 F5',
   11: 'e5/3 G5 a5 G5 F5/0.5 G5/0.5 e5',
   12: 'G5/2 F5/2 e5/3 F5/0.5 G5/0.5',
   13: 'a5/3 G5/0.5 F5/0.5 G5/3 F5/0.5 e5/0.5',
   14: 'F5/3 e5/0.5 D5/0.5 e5 C5/0.5 A4/0.5 F4 A4',
   15: 'b4 D5/0.5 F5/0.5 b5 F5 a5/2 -/2',
   17: 'e5/2 F5/3 e5/0.5 D5/0.5 e5 G4',
   18: 'C5/2 e5/3 D5/0.5 C5/0.5 b4 G4',
   22: 'b4/2 D5 F5 e5/2 G5/2',
   23: 'F5/3 e5/0.5 D5/0.5 F5/2 a5 F5',
   24: 'G5 F5/0.5 e5/0.5 b4 e5 C5/0.5 D5/0.25 C5/0.25 b4/0.5 D5/0.5 F5 e5/0.5 D5/0.5',
   25: 'e5/4 C5/2 a4 G4',
   26: '-/2 e4 G4/0.5 b4/0.5 a4 G4 F4 D4',
   27: 'D4/2 F4 D4 b4/3 F4',
   28: 'G4/2 e4/2 D4/2 b4 a4',
   29: 'G4/3 e4 F4/2 -/2',
   30: '-/4 D4/3 b4',
   31: '~/3 G4 F4/2 C5/2',
   32: 'b4/3 e4 F4 G4/0.5 a4/0.5 b4 C5',
   33: 'D5/2 e5/3 D5/0.5 C5/0.5 b4 G4',
   36: 'b5/2 a5 b5/0.5 a5/0.5 G5/2 e5/2',
   37: 'F5 D5/0.5 F5/0.5 b5 a5 G5/3 F5',
   38: 'e5/2 F5/2 G5/2 a5 b5',
   39: 'b5/2 G5/2 a5/3 C6',
   40: '~/4 a5 F5/0.5 e5/0.5 C5/2',
   41: 'D5 C5/0.5 b4/0.5 a4 F4 G4/2 e4/2',
 },
 {

 },
 {
    4: 'e3/2 a2/2 b2/0.5 C3/0.25 b2/0.25 a2/0.5 C3/0.5 F3 D3',
    5: 'e2/3 F2 G2/2 b2/2',
    7: 'G2/2 e3 D3/0.5 C3/0.5 D3/2 b2/2',
    8: 'A2/2 C3/2 F3/2 e3/2',
    9: 'b2/2 D3 b2 C3/0.5 D3/0.25 C3/0.25 b2/0.5 D3/0.5 F3 D3',
   10: 'e3/2 a2/2 G2/4',
   11: 'C3/2 e3/2 D3/2 b2/2',
   12: 'C3/2 D3/2 e3/2 C3/2',
   13: 'D3/4 C3/4',
   14: 'b2/4 F3/2 e3/2',
   15: 'D3/2 b2/2 F3 D3/0.5 b2/0.5 a2/2',
   17: 'e3/4 C3/2 G2/2',
   18: 'a2/2 C3/2 e3/2 G2/2',
   23: 'b2/2 F3/2 b2/2 D3/2',
   25: 'e2 G2/0.5 b2/0.5 C3 b2 C3/2 F2/2',
   26: 'G2/2 C3/2 D3/2 b2/2',
   27: 'b2/3 C3 D3/2 b2/2',
   28: 'e3/2 G2/2 b2/2 a2/2',
   29: 'C3/4 F2 D3 B2 D3',
   30: 'C3 e3/0.5 G3/0.5 C4 G3 b2/4',
   31: 'e3/4 C3/2 a2/2',
   32: 'e3/2 b2/2 C3/4',
   33: 'b2/3 C3 G2/2 e3/2',
   38: 'e3 G3/0.5 F3/0.5 D3/2 C3/2 F3/2',
   40: 'C3/2 b2/2 F2/4',
   41: 'b2/2 D3/2 e2/4',
 },
]
# The two choirs trade hands at bar 29. At bar 45 the tenor can
# finally recall the Halleluja of the prelude without interruption.
fugal=[
 {
   12: '- G5/2 F5/0.5 e5/2.5 D5/2',
   13: 'e5/3 D5/0.5 C5/2.5 B4/2',
   14: 'C5/3 D5 C5/2 B4/2',
   15: 'C5/2 D5/2 A4/2 -/2',
   31: 'G4/2 b4 D5 e5/2 D5/2',
   32: 'b4/3 D5 C5/2 b4/2',
   36: 'e5/2 D5/2 C5/2 F5/2',
   37: 'a5/3 G5/0.5 F5/0.5 D5/2 F5/2',
   39: 'G5/2 F5/2 D5 C5 -/2',
   40: '- b4 e5 D5 e5 F5 G5 F5',
   41: 'F5/2 G5 F5 e5 F5 D5 e5',
   42: 'e5 G5/0.5 b5/0.5 C6 b5 G5/3 F5',
   43: 'F5/4 G5/2 F5/2',
   44: 'e5/2 F5/2 e5/3 D5',
   45: 'e5/3 F5 C5/3 b4',
   46: '~/2 G5/2 F5/4',
   47: 'G5/3 F5 e5/3 D5',
   48: 'C5/2 e5/3 D5/3',
   49: 'e5/4 b5/2 G5 e5',
   50: 'D5/2 -/6',
 },
 {
   14: '-/4 F4/2 -/2',
   15: '-/2 F4/2 -/4',
   16: 'D5/2 b4 G4 r4/2 G4/2',
   29: '-/2 F5/1.5 e5/0.5 -/2 F5/1.5 D5/0.5',
   32: '-/4 A4/2 G4/2',
   43: 'a4/4 C5/2 a4/2',
   44: 'C5/2 a4/6',
   45: 'G4/3 F4 e4/2 D4/2',
   46: 'e4/3 F4 e4/2 C4/2',
   47: 'e4/2 b3/2 e4/2 F4/2',
   48: 'C4 D4 e4 F4 a4/4',
   49: 'G4/4 -/4',
   50: 'b4 - e5 -/5',
 },
 {
   12: 'C4/4 b3/4',
   13: 'a3/4 G3/4',
   29: 'e4 G4/0.5 b4/0.5 -/2 D4 F4/0.5 b4/0.5 -/2',
   31: 'b3/2 D4/2 C4/2 b3/2',
   36: 'C4/2 D4/2 e4/2 D4/2',
   45: 'G3/4 F3/4',
   46: 'G3/4 a3/4',
   47: 'G3/8',
   48: 'a3/2 C4/2 b3/4',
   49: 'G3/4 -/4',
   50: 'G3 -/7',
 },
 {
   10: 'a2/2 b2/3 C3 b2/2',
   11: 'C3/2 b2/2 a2/2 G2 -',
   12: '-/4 G2/2 -/2',
   13: '- B2 C3/2 -/4',
   17: 'D3/2 e3/4 F3/2',
   32: 'G2/2 b2/2 D3/2 G2/2',
   37: 'F3/2 e3 D3 b2/4',
   38: 'b2/4 b2/4',
   41: 'D3/2 e3/2 G2/2 a2/2',
   42: 'G2/2 e3/2 b2/2 C3/2',
   45: 'C3/4 a2/2 b2/2',
   46: 'e3/4 F2/2 a2/2',
   47: 'e2/2 G2/2 C3/2 b2/2',
   48: 'a2/2 F2/2 b2/4',
   49: 'e2/4 -/4',
   50: 'e2 -/7',
 },
]

def add(seq,q,row):
    start=q
    for tok in row.split():
        name,_,d=tok.partition('/')
        length=Fraction(d or 1)/2
        if name=='~':
            x=seq[-1]
            assert x['t']+x['d']==q
            x['d']+=float(length)
        elif name!='-':
            p,spell=pc[name[0]]
            seq.append(dict(t=float(q),d=float(length),p=p+12*(int(name[1])+1),spell=spell,v=64))
        q+=length
    assert q==start+4,(row,start,q)

def score(pre):
    folder=next((ROOT/'cycle').glob('07-*'))
    scorefile=folder/( 'prelude.json'if pre else 'fugue.json')
    if not scorefile.exists():scorefile=ROOT/('07p.json' if pre else '07f.json')
    s=json.loads(scorefile.read_text())
    parts=s['voices']
    for v,edits in zip(parts,preface if pre else fugal,strict=True):
        rows=v['events'];seq=[]
        for j in range(1,47 if pre else 51):
            q=(j-1)*4
            if j in edits:
                if seq and seq[-1]['t']+seq[-1]['d']>q:seq[-1]['d']=q-seq[-1]['t']
                add(seq,q,edits[j])
            else:seq.extend(x for x in rows if q<=x['t']<q+4)
        v['events']=seq
        for x,y in zip(seq,seq[1:]):assert x['t']+x['d']<=y['t'],(v,x,y)
    m=s['metadata']
    m['edition']='cantabile'
    m['subtitle']='VII · Wachet auf' if pre else 'VII · Fuga a due cori'
    m['composer']='After Sam and Claude. Chorale by Philipp Nicolai, 1599.'
    m['tempo_text']='Con moto, cantando' if pre else 'Allegro festivo'
    s.pop('literal_bars',None)
    if pre:
        marks=[(0,'The bells'),(16,'Wachet auf'),(38,'Der Wächter'),(62,'Jerusalem'),(76,'The bells again'),
            (86,'Wohlauf'),(102,'Die Lampen'),(118,'Halleluja'),(130,'Macht euch bereit'),
            (140,'Zu der Hochzeit'),(148,'The last line'),(166,'In the mirror')]
        tempo=[(0,84),(12,84),(16,81),(36,82),(48,81),(60,83),(76,85),(86,83),(98,84),(112,81),
             (117,77),(128,77),(134,82),(148,83),(156,81),(164,79),(168,79),(176,77),(179,73),(184,71)]
    else:
        marks=[(0,'Low choir'),(16,'High choir'),(32,'Both together'),(44,'Lament'),
            (72,'One bar each'),(80,'Half a bar'),(88,'A beat'),(92,'A♭ over B♭'),(96,'The grand entrance'),
            (108,'The alto takes E♭'),(112,'The tenor answers'),(120,'Trading places'),(128,'Stretto'),
            (152,'The bells'),(156,'Wachet auf'),(168,'The bass finishes'),(178,'Halleluja'),(197,'One last E♭')]
        tempo=[(0,84),(16,84),(32,86),(44,83),(52,84),(65,85),(68,82),(72,86),(92,86),
             (96,83),(119,83),(128,85),(144,85),(150,81),(156,81),(169,80),(176,79),(182,80),(188,79),(192,76),(200,76)]
        for entry in s['subject_entries']:
            if entry['t']>=176:entry['t']+=16
        s['subject_entries']+=[dict(voice=2,t=178,label='Halleluja')]
        s['subject_entries']+=[dict(voice=2,t=112,label='Tenor in diminution'),dict(voice=1,t=197,label='One last E-flat')]
    m['tempo_map']=[[q,v,'ramp']for q,v in tempo];m['bpm']=tempo[0][1]
    m['markers']=[dict(t=q,label=t)for q,t in marks]
    s['subject_entries'].sort(key=lambda x:x['t'])
    return s

def prelude():return score(True)
def fugue():return score(False)
# Each row assigns the first touch for this bar. In the prelude the second
# number is the tenor. In the fugue Coro I takes the last two columns.
bp=[
 (59,0,49),(58,0,48),(61,0,49),(55,0,55),
 (48,61,47),(51,62,48),(52,61,49),(54,65,51),(50,58,53),
 (58,57,47),(52,63,48),(51,64,48),(53,63,51),(53,62,48),(54,59,52),
 (60,57,49),(50,62,48),(51,61,51),(55,63,50),(61,58,51),(60,0,50),
 (54,59,50),(57,61,51),(54,61,46),(48,57,59),
 (51,55,49),(51,58,47),(48,57,48),(46,54,51),(44,55,54),
 (48,59,47),(50,55,47),(52,58,50),(56,61,52),(63,63,55),
 (55,63,52),(55,62,54),(59,65,55),(62,68,57),(58,63,53),
 (52,58,51),(54,55,46),(57,50,55),(58,50,51),(55,49,50),(49,44,44)]
bf=[
 (0,0,62,0),(0,0,60,0),(0,0,52,61),(0,0,50,59),
 (0,59,47,48),(0,57,0,0),(61,50,0,0),(60,51,0,0),
 (53,49,65,51),(60,0,57,52),(55,0,56,49),
 (56,0,55,42),(54,0,54,45),(55,51,50,61),(51,49,50,60),
 (0,60,51,52),(56,58,53,52),(57,51,53,53),
 (0,0,60,53),(59,52,0,0),(62,52,62,54),(63,54,63,54),(66,54,64,55),
 (56,53,54,51),(54,50,64,59),(60,52,0,0),(0,0,65,58),(61,57,0,0),
 (0,62,58,55),(61,48,60,52),(57,0,53,52),(53,49,62,51),
 (0,60,61,49),(64,53,61,0),(61,53,54,66),(59,52,55,64),
 (62,55,60,57),(69,57,59,62),(53,58,47,48),
 (54,49,62,51),(54,49,64,51),(54,53,64,52),(58,52,66,59),(59,53,62,54),
 (61,53,55,55),(65,54,63,56),(61,51,63,54),(55,50,58,54),
 (53,46,46,47),(45,51,41,44)]

def write_pedal(pre):
    strokes=[]
    for j in range(1,47 if pre else 51):
        if pre:
            if j in (1,2,3,4,16,20,21,25,43,44):continue
            stops=[0,2] if j in (5,7,9,17,18,23,27,28,29,30,31,32,40,41,42) else [0,1,2,3]
            depth=.84 if j in (30,31,32,42,45) else .61
            if j==46:stops,depth=[0],.95
        else:
            if j<9 or 18<=j<=23 or 25<=j<=34 or j>=49:continue
            stops=[0,2] if j in (12,13,24,37,43,44)else [0,1,2,3]
            depth=.86 if j in (12,13,24,43,44) else .65
        q=4*(j-1)
        for left,right in zip(stops,stops[1:]+[4]):strokes.append([q+left+.018,q+right-.03,depth])
    return strokes

def expression(i,q,d,pre):
    bar=int(q//4+1);r=q%4
    emph=1.85 if r==0 else .4 if r==2 else -.7 if r%1==0 else -2.7
    lag=[.004,.009,-.002,-.007][i]
    if d<=.25:emph-=2
    if pre:
        gate=.945 if i==0 else .991 if i==1 else .881
        if d<=.25:gate=.916
        if i==1:
            lag=.003
            if d>=3:emph+=1.5
            if q in (23,26,34,44,51,58,91,107):emph-=2
            if q in (16,38,62,86,102,118,156):emph+=1.5
            if q in (23,26,91,107,162):gate=.93
        if i==0 and 5<=bar<=9 and q%2==1:emph+=1
        if i==0 and 11<=bar<=14:gate=.988
        if i==0 and bar in (26,27):gate=.78
        if i==2 and 42<=bar<=44:gate=.83
        if q+d in (16,38,62,76,118,164) and i!=1:gate=.83
    else:
        gate=.92 if i>=2 else .842
        if 19<=bar<=23:
            gate=.84-.13*(q-72)/20 if i>=2 else .74-.15*(q-72)/20
            lag-=.01*(q-72)/20
        if bar in (12,13,24):gate=.991
        if bar in (25,27):
            gate=.918 if d>=.5 else .72
            if q in (99.75,107.75):gate=.61
        if bar in (26,28):
            gate=.63 if d>=.5 else .715
            if q==108:lag+=.019;gate=.39;emph+=2
        if bar==29:
            gate=.59 if i==2 else .86
            if i==2:emph+=1
        if bar==30:gate=.66
        if 31<=bar<=32:gate=.90 if i==0 else .75
        if 33<=bar<=38:gate=.904
        if i==2 and 40<=bar<=48:gate=.985
        if q==197:lag=.031;emph+=3;gate=.41
        if q in (192,196):gate=.87 if q==192 else .57
    if d>=2 and pre and i==0:gate=.987
    return emph,lag,gate

def perform(s,pre):
    balance=bp if pre else bf
    length=len(balance)*4
    meta=s['metadata']
    pts=tempo_points(meta)
    def moment(t):return seconds_at(t,pts)+.006*sin(t*pi/2)
    notes=[]
    for i,v in enumerate(s['voices']):
        line=v['events']
        for n in line:
            q,p,d=n['t'],n['p'],n['d']
            base=balance[int(q//4)][i]
            assert base,(v['name'],q,p)
            stress,lag,gate=expression(i,q,d,pre)
            if p>77:stress-=.31*(p-77)
            lead=any(e['voice']==i and e['t']<=q<e['t']+(4 if pre else 8)for e in s['subject_entries'])
            if pre and i==1:lead=True
            if pre and i==2:lag-=.005
            n['v']=round(base+stress+sin(.74*q-.1*i)+.97*sin(.35*q+.54*i))
            n['gate']=gate
            t=max(0,moment(q)+lag+.003*sin(1.3*q+i))
            off=t+(moment(q+d)-moment(q))*gate
            notes.append([round(t,6),round(off,6),p,n['v'],0,0,1,[.18,0,-.18][i] if pre else [.20,.10,-.10,-.20][i],0,i,q,int(lead),d])
    clock=[round(moment(t/2),6)for t in range(2*length+1)]
    return dict(p='07p' if pre else '07f',edition='cantabile',scoreTime=clock[-1],seconds=clock[-1]+3.3,room=[.218,2.5,-.08],
        notes=sorted(notes),meter=4,end=length,clock=clock,voices=[v['name'] for v in s['voices']],
        composer=meta['composer'],title=meta['subtitle'],entries=s['subject_entries'],changes=[],pedal=write_pedal(pre),
        cues=[(x['t'],x['label'])for x in meta['markers']])
def build():
    results={}
    for name,pre in [('07p',True),('07f',False)]:
        s=score(pre)
        results[name]=s,perform(s,pre)
    return results
