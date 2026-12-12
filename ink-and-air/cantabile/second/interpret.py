"""Pulse and touch for the book. Old and new materials share a clock.

Numbers in the left column are score quarters. The middle column is the
local pulse. At a new section a single step can be essential (VI, X).
Within sections aim for long curves and a live, nearly even beat.
The final fields are articulation, depth at the pedal and handovers
(start/end/voice/velocity adjustment). Voices are counted from zero.
"""
import paths,os,sys,math,json,re,copy
from pathlib import Path
from math import sin,pi
import write_coda,performance,arrangement,reading
from render_music import tempo_points,seconds_at
from collections import defaultdict
from grand import dampers
from notation import quarter

plan={
'02p':('0/66 48/67 84/68 91/66 92/42! 96/66! 116/67 126/64 128/59',.90,.46,'82/92/1/4 96/100/0/4 108/116/1/3'),
'02f':('0/89 64/91 108/90 119/86 120/88 138/88 144/79',.88,.35,'0/16/0/3 111/120/2/3 120/132/0/5'),
'03p':('0/84 45/85 48/81 72/87 90/87 96/82 126/83 138/80 144/75',.96,.76,'0/45/3/-2 48/72/2/5 96/120/0/3'),
'03f':('0/148 90/151 145/148 186/153 205/152 233/148 234/150 256/151 268/139',.84,.25,'0/20/0/3 186/204/1/4 204/234/3/2 234/260/2/4'),
'05p':('0/111 64/113 104/112 120/111 142/110 148/96 152/98 156/87',.91,.44,'32/55/1/4 80/107/1/3 120/141/0/5'),
'05f':('0/86 74/87 118/86 169/88 188/86 204/84 212/78',.90,.54,'30/62/2/4 164/188/1/3 194/204/3/5 204/212/4/5'),
'06p':('0/66 18/65 23/61 24/166! 65/169 70.5/67! 72/83! 86/79 90/168! 132/170 136.5/68! 138/83! 153/77 156/173! 162/77! 168/69 174/59',.914,.57,'0/24/0/3 24/65/2/4 72/88/3/4 138/154/1/5'),
'06f':('0/75 48/76 60/74 84/76 116/75 120/71 155/71 165/64 168/64 186/63 192/59',.95,.65,'54/66/0/4 91/105/2/3 120/137/3/5 144/158/1/4'),
'07p':('0/81 68/82 116/80 158/82 164/80 176/78 184/73',.956,.53,'16/36/1/3 102/130/1/2 148/163/1/4 164/176/2/4'),
'07f':('0/79 66/80 72/78 93/78 98/80 138/81 151/79 152/77 172/77 181/73 184/70',.917,.47,'62/69/3/4 96/121/0/3 150/168/2/3 172/182/1/4'),
'08p':('0/84 36/85 72/84 98/85 108/84 122/84 126/82',.971,.68,'0/24/0/4 36/50/2/3 75/89/1/4 96/114/0/3'),
'08f':('0/68 64/69 98/66 100/57 106/66 136/68 148/66 164/63 172/56',.967,.67,'0/16/1/3 100/138/3/4 144/158/0/4'),
'09p':('0/83 45/83 48/82 96/83 138/82 144/84 184/83 192/76 216/73',.979,.41,'48/89/1/3 96/135/2/3 144/188/3/4 193/216/0/2'),
'09f':('0/100 42/97 66/96 72/87 80/95! 116/95 126/90 128/100! 176/103 188/93 209/93 216/86 226/78 232/70',.922,.46,'42/66/2/3 80/98/1/4 184/208/3/5'),
'10p':('0/55 36/56 58/55 66/52 68/132! 122/134 132/132 140/117',.938,.58,'0/32/0/3 36/53/1/4 68/82/2/4 114/138/0/3'),
'10f':('0/94 57/95 91/94 107/91 112/94 188/97 235/94 252/96 280/96 288/89 294/84',.916,.46,'60/87/1/3 190/214/0/4 235/252/2/4 252/279/1/4'),
'12p':('0/60 23/61 31/58 40/59 48/61 57/60 64/54',.954,.60,'4/14/0/4 30/42/2/5 48/60/1/4'),
'12f':('0/73 46/74 49/72 52/75 98/75 102/72 134/73 158/72 164/67 188/66 194/60 196/65 224/66 250/64 259/61 263/55',.958,.58,'49/81/2/3 102/127/1/3 164/188/0/3 196/225/4/5 250/260/3/4'),
'14p':('0/68 34/68 68/68',.94,.43,'0/28/2/5 40/68/0/5'),
'14f':('0/99 60/101 142/103 168/96 179/99 208/108 240/111 278/112 298/110 306/104 312/98',.903,.46,'30/61/1/3 95/120/2/3 170/194/3/4 244/277/4/4 279/300/0/5'),
'15p':('0/78 24/79 49/77 66/78 78/79 90/76 96/71',.954,.63,'11/35/0/3 41/66/1/3 78/90/0/3'),
'15f':('0/78 54/79 78/79 98/78 138/79 163/78 168/77 188/77 192/78 205/76 208/70',.935,.42,'40/56/0/4 80/96/2/4 120/136/1/4 152/168/3/4'),
'16p':('0/56 12/56 16/60! 30/58 32/57 35/60 46/59 51/58 56/53 64/49',.959,.63,'0/20/2/3 26/32/0/3 40/53/1/5'),
'16f':('0/74 60/75 72/71 96/76 148/77 155/73 159/77 201/78 223/74 231/76 251/74 262/68 269/62 272/55',.937,.51,'45/60/2/4 125/147/0/4 212/226/4/4 236/259/1/3'),
'20p':('0/76 52/77 88/76 99/74 109/76 120/72',.882,.29,''),
'20f':('0/67 48/71 88/72 142/72 152/63 180/62 212/63 228/59 232/64 256/63 268/57',.892,.26,'0/12/0/3 183/207/11/3 220/232/18/4'),
'23p':('0/73 33/74 66/74 82/73 97/71 104/67',.939,.39,'0/30/2/4 65/79/1/4 93/104/0/3'),
'23f':('0/103 96/105 174/104 196/103 246/107 273/104 297/103 312/96 338/95 351/89 356/81',.91,.37,'48/80/3/3 164/182/1/4 276/296/0/4 312/335/4/4'),
'24p':('0/81 62/82 91/81 96/77 101/80 147/82 174/81 184/78 192/72',.951,.59,'0/16/1/3 54/68/2/3 120/137/0/4 163/184/2/3 184/192/0/3'),
'24f':('0/63 48/64 100/64 142/68 168/68 189/65 201/68 208/61 212/60 228/61 236/59 244/55 249/51 251/54 268/53 273/50 276/44',.932,.58,'0/12/7/4 138/165/24/2 183/191/10/3 192/199/0/3 236/244/7/3'),
'25f':('0/59 96/59',.959,.57,'0/44/0/2 51/96/1/2'),
'26f':('0/93 192/93',.916,.36,''),
'27f':('0/88 126/90 235/89 268/91 298/89 304/84',.899,.35,''),
'28f':('0/60 172/60',.937,.43,''),
'29f':('0/61 10/62 12/84! 32/92 39/91 48/78 55/64 62/60 64/54',.926,.54,'0/5/2/3 32/39/1/2 48/62/0/4'),
}

def original(code):
    score=json.loads(performance.src(code).read_text())
    arrangement.revise(code,score,[])
    a=reading.play(performance.compile_score(code,'air'))
    if code in ['07f','11f']:
        import comedy
        comedy.notate(score,a)
    if code=='24f':
        import finale
        finale.notate(score,a)
    if code=='29f':
        for i,w in enumerate(score['voices']):w['clef']='bass' if i>=2 else 'treble'
    return score,a

def play(code,score,old):
    speeds,touch,depth,answers=plan[code]
    times=[]
    for token in speeds.split():
        q,v=map(float,token.rstrip('!').split('/'))
        times.append([q,v,'step' if token.endswith('!') else 'ramp'])
    changes=reading.marks(answers)
    m=score['metadata']
    m.update(bpm=times[0][1],tempo_map=times)
    pts=tempo_points(m)
    table={(n[9],round(n[10],4),n[2]):n for n in old['notes']}
    oldclock=old['clock']
    end=max(e['t']+e['d'] for w in score['voices'] for e in w['events'])
    clock=[round(seconds_at(i/2,pts),6)for i in range(round(2*end)+1)]
    assert abs(end-(len(clock)-1)/2)<.001
    def sec(q):return reading.seconds(clock,q)
    result=[]
    entries=score.get('subject_entries',[])
    for i,line in enumerate(score['voices']):
        themes=[e['t'] for e in entries if e['voice']==i]
        for j,e in enumerate(line['events']):
            q,p,d=e['t'],e['p'],e['d']
            row=table.get((i,round(q,4),p)) if 'ink' not in e else None
            if row:
                a,z,p,force,bend,_,_,_,_,_,_,themed,span=row
                when=reading.seconds(oldclock,q)
                finger=.56*(a-when)
                previous=(z-a)/max(.001,reading.seconds(oldclock,q+span)-when)
                gate=.59*previous+.41*touch
                if d>=1.5:gate=max(gate,.974)
                if d<.5:gate-=.023
                force=55+.91*(force-55)
                for l,r,part,add in changes:
                    if l<=q<r:
                        force+=add if i==part else -.2*max(0,add)
                if code=='08p' and i==1:force-=2
                if code=='23f' and d>=3:force+=3
                if code=='20p' and p<56:gate=.995
                if code=='15f' and 168<=q<192:force-=6
                if code=='24f' and q>=244:force-=4
            else:
                force=e['v']+1.6*sin(1.3*q+i)-2*(q%1!=0)
                gate=e.get('gate',touch)
                themed=any(0<=q-at<4 for at in themes)
                finger=.006*sin(q+i)+.004*(1-i) if i<4 else .006*sin(i)
                bend=performance.well[p%12] if code!='08p' else 0
            if code=='08p':bend=0
            if q==0 or code in ['14p','25f','26f','28f']:finger=0
            if j and line['events'][j-1]['p']==p and d<1:force-=1
            vel=max(12,min(87,round(force)))
            at=max(0,sec(q)+finger)
            duration=sec(q+d)-sec(q)
            if j+1<len(line['events']) and line['events'][j+1]['p']==p:gate=min(.92,gate)
            off=min(clock[-1],at+gate*duration)
            result.append([round(at,6),round(off,6),p,vel,round(bend,4),0,1,0,0,i,round(q,5),int(themed),round(d,5)])
    # Mark the merged note at the same instant in all its voices.
    groups=defaultdict(list)
    for n in result:groups[n[10],n[2],n[4]].append(n)
    for g in groups.values():
        strike=max(g,key=lambda n:n[3])[0]
        for n in g:n[0]=strike
    a=dict(old,edition='In tempo',end=end,notes=sorted(result),entries=entries,clock=clock,
           scoreTime=clock[-1],seconds=clock[-1]+(4 if code=='24f' else 2.8),
           room=[.175+.095*depth,2.52,-.08],cues=[(v['t'],v['label'])for v in m.get('markers',[])])
    # Leave enough space for the first downbeat of the fugue to answer.
    if code=='08p':a['seconds']=clock[-1]+.68
    a['pedal']=[[round(quarter(clock,b),5),round(quarter(clock,min(c,clock[-1])),5),min(d,depth if c<clock[-1] else .89)]
                for b,c,d in dampers(a,False) if b<clock[-1] and min(c,clock[-1])-b>.05]
    return a

# Compact writing for the new parts. Durations refer to eighths.
def insert(score,i,begin,end,music,level,gate=.98):
    events=score['voices'][i]['events']
    line=[]
    for e in events:
        if begin<=e['t']<end:continue
        if e['t']<begin<e['t']+e['d']:e['d']=begin-e['t']
        line.append(e)
    q=begin
    for token in music.split():
        name,_,l=token.partition('/')
        d=float(l or 1)*.5
        if name!='-':
            letter,acc,num=re.fullmatch('([a-g])([#b]?)([0-8])',name.rstrip('!')).groups()
            p=12*(1+int(num))+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[letter]+{'':0,'#':1,'b':-1}[acc]
            line.append(dict(t=q,d=d,p=p,spell=letter+{'':'','#':'is','b':'es'}[acc],v=level+3*name.endswith('!'),gate=gate,ink=1))
        q+=d
    assert abs(q-end)<1e-5,(i,begin,end,q,music)
    events[:]=sorted(line,key=lambda e:e['t'])
    score.pop('literal_bars',None)
def cue(s,q,text):
    m=s['metadata'].setdefault('markers',[])
    m[:]=[v for v in m if v['t']!=q]+[dict(t=q,label=text)]
    m.sort(key=lambda x:x['t'])
