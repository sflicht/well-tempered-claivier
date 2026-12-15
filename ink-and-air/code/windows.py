"""Five Windows • a chaconne in five choirs.
Durations after / count eighths. The five panels have a shared harmonic
hinge. They will be superimposed after the fifth statement.
"""
import sys,os,json,math
from math import sin,cos,pi
from pathlib import Path
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path(os.getenv('CLAVIER_REPO',R.parent))/'tools'))
from render_music import tempo_points,seconds_at,temperament_offsets,create_musicxml
from editions import midi,check_xml

names=['Sun','Birds','Rain','Vines','Stars']
# Each row is a separate player, numbered from the top down within its choir.
# Sun takes the head of I. The second half of its phrase is reflected below.
panels=[
 ['79/2 84 86 88/2 84 91 | 89 88 86/2 84/3 83',
  '76/3 74 72/3 74 | 69/2 77 76 74 72 67 71',
  '67/4 69/2 67/2 | 65/3 67 69/2 67/2',
  '60/2 64/3 62 60/2 | 60/2 59/2 57 55 53 55',
  '48/6 52/2 | 53/2 50/2 45/2 43/2'],
 # Birds moves the little turn down through the desks, faster on each answer.
 ['84 88 91 93 91/2 88/2 | 89/3 88 86 84 83 86',
  '79/2 76 79 81 83 84/2 | 81 84 81 79 77/2 79/2',
  '72/3 71 69 67 64/2 | 65/2 69 72 74 72 71 67',
  '64/2 60/2 62 64 67/2 | 60 62 64/2 65/2 62/2',
  '55/4 57/3 55 | 53 57 60 59 57 55 53/2'],
 # Rain falls by interlocking thirds. The rocking figure in the lowest part
 # arrives early and turns back up towards the birds.
 ['88/3 84 81 79 76/2 | 81/2 77/2 74/3 79',
  '72 76 79/2 76 72 69 67 | 69/3 72 74 72 71/2',
  '64 67 72/3 69 67 64 | 65/2 64 62 60/2 62/2',
  '60/3 62 64/2 60/2 | 57 53 55/3 57 59 55',
  '52/2 48/3 52 55 52 | 53/4 50 48 47 43'],
 # Vines grow by suspension. Each new voice begins half a bar further down.
 ['84/5 83 81/2 | 81/2 79/3 77 76 74',
  '76/4 77 79/3 | 77/3 76 74/2 71/2',
  '67 69 71 72/5 | 72/2 71 69 67/4',
  '60/3 59 57/4 | 57 59 60 62/3 60 59',
  '48/2 52/4 53 55 | 57/2 53/3 50 55/2'],
 # Stars measures the bass in slow unequal steps under a broken posthorn.
 ['91/2 91 88/2 84/3 | 86/4 83/2 79/2',
  '79/5 76/2 72 | 77/2 81/2 74/4',
  '64/2 67/4 69/2 | 69/3 67 65/3 67',
  '55/3 52 48/4 | 53/4 50/3 47',
  '36/6 33/2 | 29/4 31/4']
]
def parse(row):
    q=0
    for cell in row.split():
        if cell=='|':
            assert q%4==0,(q,row)
            continue
        p,_,n=cell.partition('/');length=float(n or 1)/2
        if p!='-':yield q,int(p),length
        q+=length
def score():
    voices=[dict(name=name+' '+num,clef=('treble' if j<3 else 'bass'),events=[])
            for name in names for j,num in enumerate(['I','II','III','IV','V'])]
    entries=[]
    def put(i,q,p,d,v=62):
        voices[i]['events'].append(dict(t=q,p=p,d=d,v=v))
    def line(i,q,row,v=62,label=None):
        if label: entries.append(dict(t=q,voice=i,label=label))
        for x,p,d in parse(row):put(i,q+x,p,d,v)
    # Five questions in the same space. Overhanging answers connect the keys.
    line(1,0,'67/2 72 74 76/2 72 79 | 77 76 74/2 72/4',68,'The leap from I')
    line(4,2,'48/4 50/4 52/4',54)
    line(5,4,'81 84 88 89 88/2 84/2 | 86 84 82 79 77/2 74/2',63,'The turn')
    line(8,5,'60/3 64 67/2 65/2 64/2 62/2',54)
    line(11,8,'74/3 70 67 65 62/2 | 67/2 63/2 60/4',68,'A borrowed tear')
    line(14,8,'46/2 50/3 46 43/2 | 39/4 41/4',53)
    line(16,12,'70/4 72 74/3 | 72/3 70 69/2 67/2',65,'The suspension')
    line(17,12,'63 65 67 68/5 | 67/2 65 64 62/4',51)
    line(20,16,'79/2 79 76/2 72/3 | 74/4 67/4',58,'The call')
    line(24,16,'36/4 38/4 | 31/8',61)
    line(23,18,'55/3 53 52/2 50/2',49)
    # Individual panels begin in major or minor. Overlapping statements
    # take their final accidentals from the succession of scales below.
    plain={};minor={4:3,9:8,11:10};dorian={4:3,11:10}
    flat={2:1,4:3,9:8,11:10};openf={11:10}
    def paint(c,start,colour,level,bar=0,length=8,back=False):
        for j,row in enumerate(panels[c]):
            i=5*c+j
            cells=list(parse(row));assert cells[-1][0]+cells[-1][-1]==8
            if back:cells=[(8-t-d,p,d) for t,p,d in reversed(cells)]
            for t,p,d in cells:
                x=max(t,bar);y=min(t+d,bar+length)
                if x>=y:continue
                # Dark panels answer the light ones in C minor. Retain
                # the leading tone in the last beat on the dominant.
                pc=p%12
                pitch=p-pc+colour.get(pc,pc)
                if pc==11 and x>=7 and colour is not flat:pitch=p
                put(i,start+x-bar,pitch,y-x,level+(6 if j==[0,2,1,3,4][c] else -2))
        entries.append(dict(t=start,voice=5*c+[0,2,1,3,4][c],label=names[c]+(' reversed' if back else '')))
    for c in range(5):
        paint(c,20+8*c,[plain,plain,minor,minor,plain][c],61)
    # The chaconne changes direction at the hinge. Pairs of opposite panels
    # meet, and one panel goes by in reverse against the other.
    for k,(c,h,colour) in enumerate([(0,4,plain),(1,3,openf),(2,0,dorian),(3,2,minor),(4,1,plain)]):
        paint(c,60+4*k,colour,61,4*(k%2),4)
        paint(h,60+4*k,colour,52,4*(k%2),4,k in (1,2))
    # Four full revolutions. The inner panels start going backwards one
    # after another. The five are reunited as the major third returns.
    for k,colour in enumerate([plain,dorian,flat,plain]):
        for c in range(5):
            paint(c,80+k*8,colour,56,back=(c,k) in [(2,1),(1,2),(2,2),(3,2)])
    # One pulse. The roof drops one step at a time while chords change hands.
    for j,(q,chord) in enumerate([(112,[84,79,76,72,67,64,60,55,48,36]),
                                   (114,[83,79,74,71,67,62,59,55,43,31]),
                                   (116,[81,76,72,69,64,60,57,52,45,33]),
                                   (118,[79,77,74,71,67,62,59,55,43,31])]):
        for v,p in enumerate(chord):
            i=5*((v+j)%5)+v//2
            put(i,q,p,2,[64,62,59,55][j])
    line(0,120,'91 88 84/2 81/3 79 | 77/2 81/2 74/4',59,'Falling light')
    line(24,120,'36/6 40/2 | 41/4 43/4 | 45/4 43/4 | 41/4 40/4',56)
    line(6,122,'72 76 79 81 79/2 76/2 | 77/3 76 74 72 71 74',54,'The turn, lower')
    line(12,124,'69/3 65 62 60 59/2 | 60/2 64/2 67/4',58,'One last tear')
    line(18,126,'55 57 59 60/5 | 60/2 59 57 55/4',60,'The vine answers')
    line(21,128,'76/2 76 72/2 67/3 | 69/4 67/2 64/2',61,'Home')
    line(19,130,'50/4 53/4 48/4 43/4 36/4',50)
    line(1,132,'67/2 72 74 76/2 72 79 | 77 76 74/2 72/3 71 | 72/8',58,'The leap')
    line(23,132,'53/4 52/4 | 50/4 55/4 | 48/8',51)
    line(15,136,'81/4 79 77 74/2 | 76/8',48)
    line(11,138,'74 72 71 67 72/4',45)
    line(5,140,'88/2 86 84 91/4',37)
    line(24,140,'36/8',44)
    # Scales for the combined panels, in two-beat harmonic spans. Each
    # pitch is the destination of one of C D E F G A B, in that order.
    # Use a separate route for the bass of Stars. Held notes make suspensions.
    lattice={
        'C': (0,2,4,7,7,9,12),    'G': (-1,2,2,5,7,9,11),
        'a': (0,2,4,4,7,9,12),    'F': (0,2,5,5,7,9,12),
        'c': (0,3,3,5,7,10,10),   'b': (0,2,5,5,7,10,10),
        'A': (0,3,3,5,8,8,10),    'D': (-2,1,3,5,8,10,13),
        'E': (0,3,3,5,7,10,12),   'd': (0,2,5,5,7,9,12),
    }
    # Write out the five pair exchanges and four revolutions. D-flat
    # replaces the old dominant in the penultimate revolution.
    fields='CaFG'+'ccbb'+'CG'+'CaFG'+'cEbb'+'AADD'+'aFdG'
    assert len(fields)==26
    bass=[36,33,29,31,36,39,34,34,32,32,37,37,33,29,38,31]
    for i,voice in enumerate(voices):
        prev=None
        for n in voice['events']:
            q=n['t'];p=n['p']
            if not 60<=q<112:continue
            if i==24 and q>=80:
                n['p']=bass[int((q-80)//2)]
                if q%8==0 and n['d']==3:
                    n['d']=2
                continue
            x=(0,1,2,2,2,3,3,4,5,5,6,6)[p%12]
            key=fields[int((q-60)//2)]
            scale=lattice[key];y=p//12*12+scale[x]
            if i==0 and 80<=q<84:y=p
            if i==10 and 100<=q<104 and p%12==0:y=p
            if i==23 and q%8==7.5 and q>=80:y=55 if key=='G' else 53
            if i%5==4 and y<48 and i!=24:y+=12
            # At a turn, take a neighbour if the new scale has collapsed
            # two adjacent notes of a moving voice onto the same key.
            if prev and prev[0]!=p and prev[1]==y and prev[2]==q and i!=0:
                choices=[o+z for z in scale for o in [p//12*12-12,p//12*12,p//12*12+12]
                         if 0<(o+z-y)*(p-prev[0]) and abs(o+z-y)<=4]
                if choices:y=min(choices,key=lambda v:abs(y-v))
            prev=(p,y,q+n['d']);n['p']=y
    for n in voices[24]['events']:
        if 80<=n['t']<112 and n['t']%8==3:
            n['t']-=1;n['d']=2
    # Allow the seventh over D-flat to be heard in the glass, and clear
    # the neighbouring C in the other choirs. The Vines suspension resolves
    # in the middle player. At the end each wind releases in its own time.
    for i,edits in [
        (16,{46.5:75}), (19,{47.5:51}), (18,{46:60,48:63}),
        (15,{47:80}), (6,{125:77}), (12,{127:55}),
        (19,{138:31}),(11,{139:69,139.5:67,140:64}),
        (23,{132:57}),(18,{130:60}),(20,{100:87}),
        (1,{106:81})
    ]:
        for n in voices[i]['events']:
            if n['t'] in edits:n['p']=edits[n['t']]
    for i,v in enumerate(voices):
        seq=v['events']
        for a,b in zip(seq,seq[1:]):assert a['t']+a['d']<=b['t'],(i,a,b)
    marks=[(0,'Five questions')]+[(20+8*i,n)for i,n in enumerate(names)]+[(60,'In pairs'),(80,'Twenty-five'),(88,'The turn'),(96,'Three mirrors'),(104,'Light'),(112,'One pulse'),(120,'Descent'),(132,'The first leap')]
    tempo=[[0,74],[12,84,'ramp'],[19.5,57,'ramp'],[20,82],[28,94],[36,79],[44,75],[52,72],[59,63,'ramp'],[60,87],[74,94,'ramp'],[79.5,65,'ramp'],[80,81],[96,90,'ramp'],[104,83,'ramp'],[110,72,'ramp'],[112,56,'ramp'],[120,82],[130,78,'ramp'],[136,67,'ramp'],[140,52,'ramp'],[144,39,'ramp']]
    m=dict(title='Five Windows',subtitle='Chaconne for five choirs of five',composer='New music for Ink & Air, after the opening of I by Sam and Claude',key='C',mode='major',meter=[4,4],bpm=74,tempo_map=tempo,markers=[dict(t=t,label=s) for t,s in marks])
    return dict(metadata=m,voices=voices,subject_entries=sorted(entries,key=lambda e:e['t']))
def performance(s):
    meta=s['metadata'];points=tempo_points(meta)
    def time(q):return seconds_at(q,points)+.027*sin(q*pi/2)-.013*sin(q*pi)
    # left to right, each ensemble has its own internal seating
    pan=[-.39,.67,-.71,.36,0]
    stops=[[5,1,0,1,0],[5,3,5,3,4],[11,3,11,4,3],[6,6,0,6,6],[11,0,5,0,1]]
    temper=temperament_offsets('bach-lehman');entries=s['subject_entries']
    hit=[]
    for i,v in enumerate(s['voices']):
        c,j=divmod(i,5)
        for n in v['events']:
            q,p,d=n['t'],n['p'],n['d'];vel=n['v']
            inst=stops[c][j];side=pan[c]+.071*(j-2)
            lag=.012*sin(27*i+q)+.006*(j-2)
            shade=[-.2,.04,-.18,-.23,-.31][c]
            head=int(any(e['voice']==i and 0<=q-e['t']<4 for e in entries))
            vel+=3*(q%2==0)-3*(q%1!=0)+2*sin(.51*q+i)+2*head
            amp=1
            if q<20:amp=1.05
            if 60<=q<80:amp=.84
            if 80<=q<112:
                # A different section takes the foreground every four beats.
                # Follow one player within it. The other staves continue sotto voce.
                focus=[0,1,2,4,3,2,0,4][int((q-80)//4)]
                solo=[0,2,1,0,3,0,1,4][int((q-80)//4)]
                amp=.23+.08*sin(pi*(q-80)/8+1.43*c)**2
                if c==focus:amp=.60 if j!=solo else 1.48
                if i==24:amp=max(.68,amp)
                if i==4:amp=max(.39,amp)
                amp*=.97+.23*max(0,min(1,(q-96)/14))
                if q>=104:amp+=.17*(q-104)/8
                if j==0 and c!=focus:amp*=.76
            if 112<=q<120:amp=.73
            if q>=120:amp=.94
            if q>=140 and i==1:amp=.73
            if inst==11:amp*=.87 if p<85 else .65
            if inst in (3,4):amp*=.83
            if 96<=q<100 and i==10:amp*=1.42
            if p<42:amp*=.76
            gate=.928 if d<1 else .983
            if inst in [11,3,4]:gate*=.81
            if q>=140:gate={1:.64,5:.97,11:.77,15:.78,23:.92,24:.865}[i]
            # In the last chord let the fifth open and the third settle.
            cent=temper[p%12] if q<140 else {0:0,4:-13.686,7:1.955}.get(p%12,temper[p%12])
            t=max(0,time(q)+lag)
            hit.append([round(t,5),round(t+(time(q+d)-time(q))*gate,5),p,round(vel),cent,128+inst,round(amp,5),round(side,3),shade,i,q,head,d])
    return dict(p='31f',edition='air',scoreTime=time(144),seconds=time(144)+4,room=[.31,3.28,-.09],meter=4,notes=sorted(hit),voices=[v['name'] for v in s['voices']],end=144,clock=[round(time(i/2),5) for i in range(289)],entries=entries,cues=[[x['t'],x['label']] for x in meta['markers']],changes=[],title=meta['title'],composer=meta['composer'])
def build():
    s=score();a=performance(s);out=R/'air'
    for fmt in ['midi','notation']:(out/fmt).mkdir(parents=True,exist_ok=True)
    (out/'31f.json').write_text(json.dumps(a,ensure_ascii=False,separators=(',',':')))
    midi(a,out/'midi/31f.mid')
    to=out/'notation/31f.musicxml'
    create_musicxml(s,to);check_xml(a,to)
    print('Five Windows',len(a['notes']),a['seconds'])
if __name__=='__main__':build()
