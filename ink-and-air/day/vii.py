"""VII. The fête. The oboes and kettledrums are left to the imagination.
The staves are written in C major and played a minor third higher.
Read the note values as in viii.py.
"""
from viii import _copy

_P="""
c3 f e/ d/ e c2 | .8 | c2 e/ f/ a2 g e c
d/3 e/ f/3 g/ a3 g | .8 | f/3 g/ a/3 b/ a2 d e
f/ e/ d/ c/ b, a, b,3 d | .8 | a/ g/ f/ e/ d c d3 b,
c3 g f/ e/ d/ c/ b, a, | .8 | c3 e d/ c/ b,/ a,/ g, f,
g,2 .2 e3 g |  .4 c3 e | e,3 a, c4
d3 g f+/ e/ f+ d2 | g,2 b,2 a,3 f+, | b,2 g,2 d4
g2 f+/ e/ d/ c/ b,3 a, | .8 | g, b, d f+ g d g, f+,
g,2 .2 g/3 f+/ e/3 d/ | .8 | g,3 b, b,/ c/ b,/ a,/ g, f+,
% Through the garden gate
c/3 b,/ a,/3 g,/ f+,2 .2 | .8 | e,/3 d,/ c,/3 b,,/ d,3 d
g3 e c2 d/ e/ d/ c/ | .8 | b,3 c a,3 f+,
b,/3 c/ d/3 e/ f+3 g | .8 | g,3 b, a,2 d b,
a3 g f+ e f+ a | .8 | f+3 e d2 a,2
g2 d2 .4 | .8 | b,3 g d/ c/ d b,2
.4 g3 a | .8 | c3 f e/ d/ e c2
g+2 b a2 g+ a c' | .8 | e2 g+ a f e c c
b/3 a/ g+/3 a/ e3 d | .8 | d3 b, c a, c g+,
c3 e f/ e/ d/ c/ b-, a, | .8 | a,3 c d a, g, f,
% The first phrase returns in three parts
a,3 c b-,/ a,/ b-, g,2 | .8 | f,2 f, e, d,2 e, g,
c3 f e/ d/ e c2 | e,2 a,2 g,2 e,2 | a,2 f,2 c4
d/3 e/ f2 a2 g2 | b,2 d2 c2 b,2 | g,2 d2 f2 g2
f/ e/ d/ c/ b, a, b,3 d | a,2 g, e, g,2 f,2 | d2 e c g,4
e3 g f/ e/ d/ c/ d/ e/ f/ g/ | c3 b, a,2 b,2 | c2 e2 f2 d/ g/ g
a2 g/ f/ e/ d/ c f d b, | c2 b,2 a,2 g,2 | f2 g2 c d g,2
c8 | e,8 | c,8
"""
_F="""
.8 | c3 f e d e c | .8
.8 | a3 g f e d c | .8
.8 | b, g, c2 d/ e/ f/ d/ g2 | .8
g3 c' b a b g | e2 d e d c d b, | .8
e'3 d' c' b a g | c2 b,2 a, g, f+, e, | .8
f+ d g2 a/ b/ c'/ b/ d'2 | d, b, e2 d2 b,2 | .8
c' b a g f+ a d' c' | e d c b, a, c d e | .8
b/ a/ g/ f+/ g/ a/ b/ c'/ d'2 d2 | g e b, g, b,2 .2 | .8
% The low voice at last
e3 a g f g e | c4 c a, g, c | c3 f e d e c
f3 g a g f e | c3 b, c2 a, c | a3 g f e d c
d g e2 f2 d2 | g,2 g, c a,2 b,2 | b, g, c2 d/ e/ f/ d/ g2
a g f e d f g d | c2 d g, b,2 g, f, | f2 d c g,4
% The bass carries the quarter notes into the relative minor
c2 b, c d e f g | e, g, g, e, f, g, a, b, | c2 .6
a2 g/ f/ e/ d/ e2 d c | c2 g,2 c2 b, a, | .8
b,3 e d c d b, | g+,2 . c b, a, f, g+, | .8
c2 g+ a b c' a f | a,2 e f g+ e f d | .8
e3 f e d e c | c2 c b, c g+, a, e, | a,3 d c b, c a,
c2 .6 | a,3 g+, f, e, d, c, | f3 e d c b, a,
.8 | e, c, c2 d/ e/ f/ d/ e2 | g+, e, a,2 b,/ c/ d/ b,/ e2
% The second half opens with only the low parts
.8 | d3 g f e f d | b, g, b, e d c d b,
g3 f e d c b, | b,3 a, g, f, e, d, | .8
c2 g3 f e d | e,2 .6 | c2 b, g, e a, c b,
f2 e/ d/ c/ b,/ c d e f | a,2 .6 | d2 c2 a, b, c d
% After the bass entry in F the two hands are free
a3 d' c' b- c' a | .8 | f3 b- a g a f
f'3 e' d' c' b- a | .8 | d'3 c' b- a g f
g e a2 b-2 c'2 | .8 | e c f2 g/ a/ b-/ g/ c'2
d' c' b- a g f g a | .8 | b- a g f c d e f
g3 f e2 d2 | .8 | e/ f/ g/ a/ b/ c'/ d'/ a/ g2 b,2
% A stretto. The answer comes before the end of the question.
c3 f e d e c | .8 | a,2 f, a, g, f, g, a,
a3 g f e f g | c3 e d c d e | .8
b d' c'2 d'/ e'/ f'/ d'/ g2 | g,2 c2 b, a, b, g, | .8
c'3 b a g f+ e | e3 d c b, a, g, | .8
e3 a g f g e | g,2 c2 c a, g, c | c3 f e d e c
c'3 b a g f e | e3 g c2 a, c | a3 g f e d c
d g e2 f2 d2 | g,2 g, c a,2 b,2 | b, g, c2 d/ e/ f/ d/ g2
a g f e d c b,2 | c2 a, e, f, a, d,2 | f e d c d a, g,2
c8 | e,8 | c,8
"""
def build():
    p=dict(title='At the gate',meter=(4,4),bpm=69,style='grave',voices=_copy(_P,4,3,False),
        entries=[(0,0,'Invitation'),(52,2,'The answer from below'),(72,0,'The company')],
        listen=14,curves=[(0,65,62),(5,67,65),(10,72,64),(16,65,57),
            (20,68,59),(27,72,63),(32,69,55),(35,65,50),(37,70,57),
            (45,72,65),(49,62,50),(52,66,56),(59,72,59),(64,68,54),
            (69,65,52),(72,64,62),(76,68,64),(83,72,68),(88,68,63),
            (91,57,55),(92,53,51)],
        note='Listen for the opening phrase in the bass while the upper hand takes a breath. On the third invitation all three voices meet at the gate.')
    f=dict(title='The fête',meter=(2,2),bpm=96,style='dance',voices=_copy(_F,4,3,False),
        entries=[(0,1,'Invitation'),(12,0,'In B flat'),(32,2,'In the bass'),
            (56,0,'First phrase'),(64,2,'Relative minor'),(76,1,'Inside'),
            (92,2,'In A flat'),(112,0,'Return'),(120,1,'Close pursuit'),
            (128,2,'All three')],
        listen=24,curves=[(0,91,55),(7,95,58),(11,92,57),(13,97,62),
            (21,99,64),(30,96,58),(32,92,59),(39,97,64),(44,99,61),
            (50,93,52),(55,91,49),(58,94,54),(66,96,58),(72,93,52),
            (75,88,48),(79,93,50),(87,98,56),(92,94,56),(98,100,63),
            (108,101,64),(111,96,55),(113,93,57),(120,98,61),
            (125,102,65),(128,96,65),(135,99,68),(141,95,63),(144,77,53)],
        note='The fugue opens with the first bar of the prelude. In bar 24 the outside voices sing it together, a tenth apart.')
    assert [n[2] for n in p["voices"][0][:6]]==[n[2] for n in f["voices"][1][:6]]
    return p,f
