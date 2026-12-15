"""XI • Two knocks. A dialogue in two and four voices.

A fourth, a semitone or nothing at all? The pair of Cs in the prelude
becomes the trumpet's idée fixe. Both pieces turn aside to D flat to
hear the smallest possible answer. Durations after / are in eighths
or (when unit=4) sixteenths. The source material is the third edition.
"""
import json
from pathlib import Path
from math import sin,pi
from render_music import tempo_points,seconds_at

def parse(q,text,part,beats,unit=2):
    start=q
    for c in text.split():
        token,_,span=c.partition('/')
        d=float(span or '1')/unit
        if token=='~':
            assert abs(part[-1]['t']+part[-1]['d']-q)<1e-6
            part[-1]['d']+=d
        elif token!='-':
            k=token[0]
            p=12*(1+int(token[-1]))+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[k]
            alt=token[1:-1]
            p+=dict({'#':1,'b':-1,'':0})[alt]
            name=k+{'#':'is','b':'es','':''}[alt]
            part.append(dict(t=q,d=d,p=p,spell=name,v=60))
        q+=d
    assert abs(q-start-beats)<1e-6,(text,start,q-start,beats)

def cut(line,lo,hi,words,unit=2):
    keep=[]
    for e in line:
        t,d=e['t'],e['d']
        if t>=hi-1e-6:keep.append(e)
        if t<lo-1e-6:keep.append(dict(e,d=min(d,lo-t)))
    middle=[]
    if words:parse(lo,words,middle,hi-lo,unit)
    line[:]=sorted(keep+middle, key=lambda e:e['t'])

def source(title):
    file=Path('cycle/11-f-major')/(title+'.json')
    from paths import REPO as root
    src=root/file
    obj=json.loads(src.read_text())
    return {k:obj[k] for k in ('metadata','voices','subject_entries')}

def prelude():
    a=source('prelude')
    r,l=(v['events']for v in a['voices'])
    # The lower hand interrupts a long run. No part can now finish
    # the sequence without the other's help.
    cut(r,40.5,54,
        'a5 g5 f#5 g5 a5 c6 bb5/2 -/2 d5 d5 '
        'e5/2 g5 f5 e5 d5 c5/2 -/2 a4 a4 '
        'c5/2 a5 bb5 c6 eb6 d6/2 -/2 f5 f5 '
        'bb5/2 g5 a5 bb5 d6 c6 bb5 a5 g5 f5 e5 '
        'f5/2 c6 bb5 a5 g5',4)
    cut(l,40.5,54,
        'd3 d3 d3/2 c3/2 g3 f3 g3 a3 bb3 g3 '
        'c3 c3 c3/2 bb2/2 f3 e3 f3 g3 a3 f3 '
        'a3/2 f3/2 a3/2 bb3 a3 bb3 c4 d4 bb3 '
        'g3/2 eb3/2 d3/2 e3/2 c3/4 '
        'a2 f3 a3 g3 f3 eb3',4)
    # Hang the question over a full stop. Repeating C, an octave
    # nearer, goes up only one semitone. The run becomes a song.
    cut(r,69,84,
        'e5 g5 bb5 c6/0.5 c6/0.5 -/2 '
        'c5 c5 db5/2 f5 ab5/4 gb5/0.5 f5/0.5 eb5 db5 '
        'c5 ab4 bb4 c5 db5/3 c5/0.5 bb4/0.5 ab4 bb4/2 g4')
    cut(l,69,84,
        'c3 d3 e3 f3 g3 e3 c3/2 -/4 '
        'ab3/2 gb3/2 f3 eb3 db3 c3 db3 eb3 f3 db3 '
        'f3 gb3 ab3 bb3 c4 db4 eb4 db4 c4 bb3 ab3 gb3 '
        'ab3 bb3 c4 bb3 db4 bb3 ab3 gb3 f3 eb3 db3 f3 '
        'bb3/2 ab3 gb3 f3/2 g3 f3 e3 f3 g3 e3',4)
    cut(r,84,86,'ab4 g4 f4 g4 e4 g4 c5 d5',4)
    # Cut the expected high F. Its pitch and rhythm open the fugue.
    cut(r,120,126,'')
    cut(r,118.5,120,'- c5/0.5 c5/0.5 -/1')
    cut(l,118.5,126,'')
    a['subject_entries'][4]['label']='Two Cs open into D flat'
    return a

def fugue():
    a=source('fugue')
    t,f,o,b=(v['events']for v in a['voices'])
    # The little duo after D minor tries to interchange the subject
    # without the trumpet. Nobody can agree whose turn it is.
    cut(o,104,112,
        'a4/2 c5 c5 f5/2 f5 f5 eb5/4 c5/2 -/2 '
        'd5/2 f4 f4 bb4/2 bb4 bb4 d5/2 c5 bb4 a4 g4 f4 e4',4)
    cut(f,104,112,
        'f5/4 -/4 -/2 a5 a5 c6/2 bb5 a5 '
        'f5/4 -/4 g5/4 -/4',4)
    # The bass prompts the next entry (from Ink and Air).
    cut(b,119.5,120,'f3 f3',4)
    # Rehearse a gentler correction. The flute, who knew the prelude,
    # gives a different answer. The trumpet still cannot manage it.
    cut(t,192,204,'-/7 c6/0.5 c6/0.5 -/16')
    cut(f,192,204,
        'f5/2 a5/0.5 g5/0.5 f5 eb5/2 -/2 '
        'c5 c5 db5/2 f5 ab5/3 gb5/0.5 f5/0.5 eb5 db5 c5 '
        'e5/2 g5 c6')
    cut(o,192,204,
        'f4/3 a4 g4/2 ab4 gb4 '
        'eb4 gb4 f4/2 db4/3 f4 bb3/2 f4 ab4 '
        'bb4/2 g4 e4')
    cut(b,192,204,
        'd3/2 a2 a2 d3/2 f3/2 c3 bb2 c3 eb3 ab2/4 '
        'ab3/2 eb3/2 db3 c3 db3 eb3 f3 eb3 f3 ab3 '
        'f3 eb3 db3 f3 eb3 f3 gb3 eb3 f3/3 eb3 '
        'c3/2 g2/2 e2/2 c2/2',4)
    a['subject_entries'].append(dict(voice=1,t=196,label='The other answer in D flat'))
    # In the Air ending the violino appears to be the teacher.
    # The trumpet has the last word, sotto voce.
    for line in (f,o,b):cut(line,228.75,232,'')
    cut(t,227,232,'c6 c6 -/14 c6 c6 f5/2',4)
    cut(b,229.5,232,'c3 c3 f2/3 -/5',4)
    for i,q in ((3,229.5),(0,231)):
        a['subject_entries'].append(dict(voice=i,t=q,label='C C F'))
    a['subject_entries'].sort(key=lambda m:m['t'])
    return a

def play(key,s):
    vv=s['voices']
    heads=s['subject_entries']
    pre=key=='11p'
    meta=s['metadata']
    credit=meta['composer']
    if pre:
        title='Prelude XI in F major · Two knocks'
        cues=[(0,'A fourth'),(30,'D minor'),(40.5,'Trading places'),(69,'A question'),(72,'A semitone'),(90,'The answer below'),(99,'Stretto'),(119,'Who is there?')]
        tempo=[(0,102),(28,104),(30,101),(51,105),(66,104),(71,99),(82,99),(91,104),(106,106),(117,102)]
        end=120
        meta['tempo_text']='Allegretto giocoso'
    else:
        title='Fugue XI in F major · The last lesson'
        cues=[(0,'Four soloists'),(32,'Tutti'),(64,'A beat apart'),(80,'Without trumpet'),(104,'Whose turn?'),(119.5,'The violin prompts the flute'),(136,'Canon'),(148,'Three Cs'),(168,'The wrong entry'),(173.5,'A correction'),(196,'A semitone, as before'),(204,'Stretto'),(216,'C at last'),(227,'Only two'),(229.5,'The last lesson')]
        tempo=[(0,104),(38,106),(40,103),(70,106),(79,102),(93,103),(98,106),(119,104),(134,107),(147,102),(165,103),(171,101),(177,104),(191,103),(195,99),(202,100),(207,105),(222,107),(228,101),(232,100)]
        end=232
    meta.update(subtitle=title,bpm=tempo[0][1],tempo_map=[[q,r,'ramp']for q,r in tempo],
                markers=[dict(t=t,label=l)for t,l in cues])
    pts=tempo_points(meta)
    def time(q):return seconds_at(q,pts)+.005*sin(q*2*pi/(3 if pre else 4))
    pedal=[]
    notes=[]
    for i,w in enumerate(vv):
        line=w['events']
        for j,n in enumerate(line):
            q,p,d=n['t'],n['p'],n['d']
            head=any(i==e['voice'] and e['t']<=q<e['t']+(8.5 if pre else 3.5 if 148<=e['t']<176 else 7.75) for e in heads)
            following=line[j+1] if j+1<len(line) else dict(t=end+1,p=0)
            assert following['t']>=q+d
            gate=.916 if d<=.25 else .86
            if following['t']>q+d:gate=.773
            if p==following['p']:gate=.705
            if pre:
                level=[56,53][i]
                if head:level+=7
                if q%1.5==0:level+=3
                if head and d==.25:level-=2
                if head and d>=1:level+=3
                if not head and d==.25:level-=3
                if d==.5:gate=min(.78,gate)
                if 30<=q<39:level-=5
                if 40.5<=q<54:
                    level+=5 if i==int((q-40.5)%3>=1.5) else -2
                if 63<=q<70.5:level+=5
                if 72<=q<84:
                    level-=9
                    if q>=73:gate=.986 if i==0 else .937
                if 84<=q<90:level+=q-89
                if q>=99:level+=3
                if 108<=q<119:level+=3
                if q>=119:level=44
                lag=[.006,-.003][i]
            else:
                level=[57,55,54,52][i]
                lag=[.005,.008,-.001,-.004][i]
                if head:level+=7
                if q%1==0:level+=2
                if 32<=q<40 or 64<=q<72:level+=4
                if 80<=q<88:level-=4
                if 104<=q<112 and i==2:level+=7
                if 112<=q<120:level+=8
                if 148<=q<168:
                    if i==0:level=67-(q-151)*.7
                    elif not head:level-=5
                if 168<=q<172:level+=6 if i==0 else -2
                if 172<=q<176:level=61 if i==3 else 49
                if 192<=q<202:
                    level-=10 if i!=1 else 8
                    if q>=197:gate=.97
                if 204<=q<216:level+=4
                if 216<=q<227:level+=7 if i!=3 else 0
                if q>=227:
                    if i==0:level=49
                    else:level=66
                    gate=.68
                    if q>=231:level-=4
            lag+=.003*sin(1.5*q+i)
            t=max(0,time(q)+lag)
            off=t+(time(q+d)-time(q))*gate
            level+=1.8*sin(q*.6+i)+1.3*sin(q*.24-i)+1.4*sin(q*1.5)
            if q%1>.01 and not pre:level-=2.4
            if d<=.25:level-=1
            if p>79:level-=1
            if j>0 and p-line[j-1]['p']>=5:level+=2
            n['v']=v=round(level)
            n['gate']=gate
            notes.append([round(t,6),round(off,6),p,v,0,0,1,[.25,-.19,.0,.0][i] if pre else [.25,.06,-.11,-.25][i],0,i,q,int(head),d])
    duration=time(end)
    a=dict(p=key,edition='cantabile',scoreTime=duration,seconds=duration+(1.05 if pre else 1.65),
           room=[.166,1.91,-.09],meter=6 if pre else 4,notes=sorted(notes),voices=[v['name']for v in vv],
           end=end,pedal=pedal,clock=[round(time(i*.5),6)for i in range(2*end+1)],
           entries=heads,cues=cues,changes=[],title=title,composer=credit)
    return s,a

def build():
    return {'11p':play('11p',prelude()),'11f':play('11f',fugue())}
