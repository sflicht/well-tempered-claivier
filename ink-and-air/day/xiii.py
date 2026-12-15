"""XIII. Two very light lines on the sharp side of the instrument.

The keyboard is read one semitone low. In these sources f a c
sound as F sharp, A sharp, C sharp. B stands for B natural, b+
for B sharp. The default duration in the prelude is a sixteenth.
"""
import re
from pen import copy

def ink(text,beat,unit):
    text=re.sub(r'([bB])(\+?)',lambda m:m[1]+('' if m[2] else '-'),text)
    parts=copy(text,[4,3],beat,[unit,unit])
    return [[(t,d,p+1)for t,d,p in v]for v in parts]

def prelude():
    v=ink("""
% Three turns, each one a little higher.
fa gf ed | f4 cb,
ca gf ed | a,4 g,f,
df ag fe | b,4 dc
eg ba gf | c2 gc ed
fa Cb ag | d4 fe
gb DC ba | eg fe gf
aC ED Cb | f4 ag
Ca gf ed | a2 ef cb,
% The other hand has the turn.
a3 Cgf | fa gf ed
e3 agf | ca gf ed
f3 b ag | df ag fe
g3 C ba | eg ba gf
a3 D Cb | fa Cb ag
b3 C DC | gb DC ba
C2 FG ED | a2 de gb+,
C4 .2 | c2 eg gc
% An echo in C, then a sigh in the relative minor.
CE DC b+a | c4 gf
gE DC b+a | e4 gf
aC ED Cb+ | f4 ag
b+D FE DC | g2 dg b+a
E2 DC b+a | c2 fe gf
g2 fg ab+ | e2 d2 fg
D4 b+a | g2 b+2 gf
g4 .2 | c2 .4
.2 af de | d4 b,a,
f2 .2 ef | da fe c+d
g2 fg ae | b,4 f,g,
c+2 .2 ef | a,4 _2
e2 dc+ de | a,2 b+,a, b+,c+
fa ba gf | d4 ed
eg ag fe | c+4 da,
df ed c+d | b,4 a,d
a,4 .2 | c+2 a,d c+a,
d4 ef | d2 fd gd
% A longer arc. The turns converge.
ga bC DE | ef gc b,c
FG AG FE | d4 dc
EF GF ED | c4 cb,
DE FE DC | b,4 b,a,
CD ED Cb | a,4 a,g,
ag fe dc | f,2 a,2 b,a,
f2 .4 | fa gf ed
.2 ba gf | ca gf ed
ed df ag | c2 b,a, fe
fe eg ba | d2 cb, gf
gf fa Cb | e2 dc ag
ag gb FE | f2 eg bC
DC bg eg | f2 g2 c2
C4 ba | c2 ef gd
b2 ag fe | d2 fe dc
g2 .2 ce | e2 ge c2
fa gf ed | f4 cb,
cf af Ca | a,2 cb, a,2
D3 Cb a | b,4 gf
g4 fe | c2 gc dc
f4 .2 | f4 c2
a6 | f,6
""",1.5,1)
    return dict(title='The wagtail',meter=(3,8),bpm=75,style='running',voices=v,
       entries=[(0,0,'First turn'),(12,1,'Echo'),(24,0,'The dominant'),(36.5,0,'In the minor'),
                (51,0,'Above the stave'),(60,1,'Back below'),(75,0,'Return')],
       listen=36,
       curves=[(0,72,50),(6,77,54),(10,81,59),(12,74,47),(18,79,55),(21,81,60),
               (23,72,46),(24,73,52),(30,79,59),(35,67,46),(37,72,48),(41,74,53),
               (48,76,58),(50,68,44),(52,75,49),(58,79,55),(60,72,47),(63,76,51),
               (69,82,61),(73,75,52),(78,79,59),(81,71,50),(83,61,43)],
       note='The right hand runs up a scale. It takes four whole bars to come down, with a little arch on each step.')

def fugue():
    v=ink("""
% The first seven notes, stretched to a dance in two.
f a g1 f1 e d c | .12
f4 a D1 C1 b1 a1 g1 f1 | .12
e g b a1 g1 f d | .12
g5 f1 e1 f1 g C | .12
E4 F1 E1 D4 E | C E D1 C1 b+ a g
G1 F1 E4 F4 E | C4 E A1 G1 F1 E1 D1 C1
D1 C1 b+4 C4 E | b+ D F E1 D1 C a
b+4 a g f g | D5 C1 b+1 C1 D b+
% Falling thirds dissolve in the other hand.
E4 . C b+ a | C g e c4 f1 d1
b+ a1 g1 f e4 d | g4 d c g, b+,
e g f1 e1 d c b+, | c4 d b+, c d
g e d1 c1 b+, a, g, | c4 f d f e
a,4 . f e1 d1 c | f4 a d e f
d g b1 a1 g f e | b,4 d b,a, c+
% D minor, two calls.
d f e1 d1 c+ b+, a, | d4 c+ a,4 f,
d4 f b1 a1 g1 f1 e1 d1 | b,4 d g4 f
c+ e g f1 e1 d a, | a,4 e d4 f,
e5 d1 c+1 d1 e c+ | a, e1 d1 c+ a,4 b,
e4 g1 f1 e4 c | a, c e1 d1 c b+, a,
f4 e d a, c | a,4 c f1 e1 d1 c1 b+,1 a,1
d4 b+, a, c f | g, b+, d c1 b+,1 a, d
d4 c _2 b+, e | b+,5 a,1 g+,1 a,1 b+, g+,
% Two shadows. The arabesque goes up instead of down.
a4 .4 a g | a,4 c f4 b
f d e1 f1 g a b | . f c e1 g1 f g
C a b1 C1 D E F | a4 D g c d
G E F1 G1 A B C^ | e4 a d4 e
F a g1 f1 e C a | d4 b, c4 f
g4 . b a g1 e1 | e g b g4 e
e c d1 e1 f g a | . e c d1 f1 e f
b4 a g f e | g4 d b, f g
% A darker call, a reply in B flat.
g b a1 g1 f+ e d | g4 d a,4 b,
g4 b E-1 D1 C1 b1 a1 g1 | c4 g c4 b,
f+ a C b1 a1 g e- | d4 a g4 c
d5 g1 f+1 g1 a f+ | d4 b, a,4 d
g4 . f d f | b, d c1 b,1 a, g, f,
g4 a b4 g | b,4 d g1 f1 e1 d1 c1 b,1
C1 a1 g4 a4 g | a, c e d1 c1 b, g,
a4 g a4 C | c5 b,1 a,1 b,1 c a,
% The octaves turn out to be a mirage.
b4 a g4 f | b, d f e c a,
e1 d1 c d f1 e1 c f | c4 b, a,4 d
g1 f1 e g a1 g1 f a | e4 c f4 d
b1 a1 g a C1 b1 a C | g4 f a4 f
D4 C b4 a | b, f e g4 f
g4 . e f g | c4 b, a,4 c
% The bass has the last complete entry.
a4 e1 d1 c4 e | f a g1 f1 e d c
a1 g1 f4 b4 a | f4 a D1 C1 b1 a1 g1 f1
g4 . C4 D | e g b a1 g1 f d
b4 a g4 C | g5 f1 e1 f1 g e
a4 f1 a1 C f a | f4 d a,4 d
D1 C1 b1 a1 g6 e | b, d e c g c
f12 | f,12
""",3,2)
    return dict(title='In flight',meter=(6,8),bpm=97,style='dance',voices=v,
        entries=[(0,0,'The first turn'),(12,1,'Answer'),(42,0,'The minor'),(54,1,'Lower'),
                 (69,0,'Upward'),(90,0,'In the shade'),(102,1,'B major'),(132,1,'Below')],
        listen=45,
        curves=[(0,92,50),(9,97,55),(12,94,49),(21,99,59),(29,101,62),(34,96,53),
           (41,91,48),(48,97,54),(54,94,50),(62,98,57),(66,89,46),(72,98,53),
           (78,103,61),(87,94,50),(90,92,47),(99,98,59),(104,96,53),(112,100,57),
           (116,95,48),(125,104,62),(129,99,52),(132,96,56),(140,102,63),(147,97,56),(150,81,44)],
        note='The first seven notes of the prelude now take a whole bar. The bass has the last uninterrupted flight.')

def build():
    return prelude(),fugue()
