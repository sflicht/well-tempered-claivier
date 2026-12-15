"""VIII. A song without an accompaniment, and a fugue for three.

The first phrase of the first prelude comes back with a lowered third.
All staves are written in C minor and transposed up a minor third.
A bare note is an eighth. Suffixes count eighths, / counts sixteenths.
Apostrophes and capitals raise the octave. +, n and - mean sharp,
natural and flat. _ continues over a bar line. In the lower staff,
c starts an octave below middle C.
"""
import re

def _copy(text,beats,shift=3,minor=True):
    v=[]
    q=0
    for row in text.splitlines():
        row=row.split('%')[0].strip()
        if not row:continue
        cols=row.split('|')
        if not v:v=[[] for cell in cols]
        assert len(v)==len(cols)
        for i,cell in enumerate(cols):
            t=q
            while cell.strip():
                name,sign,octave,short,n,cell=re.match(
                  r"\s*([a-gA-G._])([+n-]?)([,']*)(/?)(\d*)(.*)",cell).groups()
                d=int(n or 1)/(4 if short else 2)
                if name=='_':
                    time,dur,p=v[i][-1]
                    assert time+dur==t
                    v[i][-1]=(time,dur+d,p)
                elif name!='.':
                    o=12*(name.isupper()+octave.count("'")-octave.count(',')-(i+1==len(v)))
                    x='c d ef g a b'.index(name.lower())
                    alter={'+':1,'-':-1,'n':0,'':-int(minor and name.lower() in 'abe')}[sign]
                    v[i].append((t,d,60+o+x+alter+shift))
                t+=d
            if t!=q+beats:raise ValueError((1+q/beats,i,row,t-q))
        q+=beats
    return v

_F="""
.8 | c3 e d2 c2 | .8
.8 | g,3 an, bn,2 c2 | .8
.8 | f3 e d c bn,2 | .8
g3 b a2 g2 | c2 e d f2 e2 | .8
d3 en f+2 g2 | b,2 an, g, an,2 b,2 | .8
C3 b a g f+2 | e2 a, g, c2 d2 | .8
g2 f/ e/ f d2 e f | b,2 an,2 b, an, g, d | .8
g2 a/ g/ f e2 d2 | bn,2 c2 g, an, bn,2 | .8
e2 a g f2 e2 | c2 c2 a,2 g,2 | c3 e d2 c2
d3 f d2 e2 | b,2 g, c g,2 c2 | g,3 an, bn,2 c2
a3 g f e d2 | c2 f b,2 c g,2 | f3 e d c bn,2
e2 d c .4 | g,2 f, e, f,2 d,2 | c4 a,2 b,2
% In the relative major
e3 g f2 e2 | g,2 a, b, b,2 g,2 | e2 c g, d2 e2
b,3 c d2 e2 | g,2 f, g, f,2 b,2 | g, a, b, e, b, a, g,2
a3 g f e d2 | c3 b,2 c a,2 | f, a, f, g, d c b,2
e2 d/ c/ d c2 d2 | g,2 f,2 e,2 f,2 | e,2 .6
% The catch in the bass turns upside down
b,3 g, a,2 b,2 | .8 | g,3 e, f,2 g,2
e2 d e f2 e2 | .8 | c3 b, a,2 g,2
f3 g a2 f2 | .8 | d3 e f g a2
g2 .6 | e3 g f2 e2 | e2 c b, d2 c2
.8 | b,3 c d2 e2 | g, a, b, e, b,2 g,2
c3 b, d c b,2 | a,3 g, f, e, d,2 | f,2 c g, b,4
b,2 g3 f e2 | g,2 b,3 a, g,2 | e,2 e2 .4
f2 e d c2 b,2 | a,2 g, f, e,2 d,2 | .8
% The darker third
c2 a3 g f2 | e,2 c3 b, a,2 | a, c f2 .4
g2 f e f3 e | b,2 a, g, a,3 g, | g, b,2 c f, a,2 c
d-2 b,2 c4 | b,2 g,2 en,2 g,2 | b,2 .2 c4
% The subdominant
a3 f g2 a2 | c2 a, c b,2 c2 | f,3 a, g,2 f,2
g2 .6 | en3 f g2 a2 | c3 d en2 f2
.8 | d-3 c b, a, g,2 | b,3 a, g, f, en,2
a,2 a3 g f2 |  .2 c3 b, a,2 | f,2 f3 .3
e2 f g a3 g | g,2 a, b, c3 b, | c2 .6
f2 e d e2 .2 | a,2 g, f, c2 .2 | f,2 b,2 c2 bn,2
% Two different lengths for the same phrase
C6 E2 | .8 | c4 e2 c2
D4 C4 | .8 | b,2 g, b, a,2 c2
g6 an2 | c3 e d3 c | e2 c2 bn, an,/ g,/ f,2
bn4 C4 | g,2 d2 e2 c2 | g,2 bn,2 e2 a,2
a3 g f4 | f3 e d c bn,2 | f2 a, c d/ b,/ a, g,2
e2 g a g2 f2 | c2 d c d2 bn,2 | c2 bn, c g,4
en8 | c8 | c,8
"""
_P="""
.2 g c'3 _ b/ a/ g a3 | c g e c e g a g e f e f
g3 _ f/ e/ d e3 d3 | e d c c a, b, c d e f e d
e3 .2 g c'3 _ b/ a/ g | c e g e f g a g a e d e
f2 a b3 _ a/ g/ f g3 | d f c g d b, d b, d e d c
a3 g/ f/ e d e3 d3 | f a f e a, b, c g, a, b, f, b,
e3 .9 | e3 _ d/ c/ b, c3 _ b,/ a,/ g,
.2 f b3 _ a/ g/ f g3 | d3 e d b, d b, d e d c
c'2 b a g f g/ a/ g2 f3 | a, c e f e d e c e b, d b,
g6 _2 f/ e/ d3 | e g b g f e e c a, b, d b,
e2 d c3 _ b,/ a,/ g, a,3 | c a, b, a, c a, f, g, e, f, a, c
b,3 e3 _ d/ c/ b, c3 | g, b, g, a, c a, g, a, g, e, c e,
f3 _ e/ d/ c d3 c3 | a, c d f g e b, d b, c e c
d3 g2 f e2 d c3 | g bn, d e bn, d c e f e d c
bn,3 .2 g c'3 _ b/ a/ g | g, d g g, an, bn, e c e c d e
a3 _ g/ f/ e f3 _ e/ d/ c | f c f f d c d b, d d c a,
d2 e f3 _ e/ d/ c bn,3 | g, d c b, a, b, d g, e, g, d, g,
c12 | c12
"""
def build():
    p=dict(title='At the crossing',meter=(12,8),bpm=56,style='singing',voices=_copy(_P,6),
        entries=[(1,0,'The call'),(30,1,'From below'),(80.5,0,'The call')],listen=6,
        curves=[(0,53,46),(8,57,55),(14,56,52),(20,59,56),(27,53,48),
            (30,50,45),(35,53,43),(39,56,51),(43,58,57),(50,55,50),(54,51,46),
            (63,55,53),(70,59,56),(77,56,51),(79,52,49),(84,53,52),(89,58,55),
            (93,51,49),(96,42,39)],
        note='The upper line breaks off just long enough for the bass to sing its falling phrase. The two hands meet on a bare octave.')
    f=dict(title='The distance home',meter=(4,4),bpm=67,style='grave',voices=_copy(_F,4),
        entries=[(0,1,'Subject'),(12,0,'Answer'),(32,2,'Bass'),(48,0,'Relative major'),
             (64,2,'Inversion'),(76,1,'The lower voice'),(108,2,'Subdominant'),
             (132,0,'Augmentation'),(140,1,'At the old pace')],
        listen=34,
        curves=[(0,65,48),(7,68,52),(11,64,49),(12,66,53),(23,69,55),(29,65,48),
            (32,63,56),(40,67,60),(47,66,52),(48,70,54),(55,71,58),(63,62,49),
            (64,65,47),(74,68,55),(81,69,57),(88,65,51),(96,68,57),(103,72,63),
            (107,64,51),(108,65,53),(114,62,48),(119,60,44),(126,66,52),(131,57,41),
            (132,60,48),(140,65,55),(144,68,61),(149,64,60),(153,59,53),(156,47,41)],
        note='The first eight notes remember C major with a darkened third. At bar 34 the treble takes twice as long over them. Halfway through, the middle voice tries to catch up.')
    assert [p for _,_,p in f['voices'][1][:8]]==[63,66,65,63,58,60,62,63]
    assert [(132+2*q,2*d,p+12) for q,d,p in f['voices'][1][:8]]==[e for e in f['voices'][0] if 132<=e[0]<148]
    return p,f
