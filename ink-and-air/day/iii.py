"""III. Two hands on one shuttle.

The two dances trade a little upward sixth. In the prelude each flight
lasts a bar. In the fugue both hands eventually fly together.
The seven sharps apply to every note unless cancelled with n. The +
sign raises a written sharp to a double sharp.
"""
from ii import parts


_P = """
% A sixth, a fall, then a gap for an answer.
. g ECbC | c2 e2 g2
D2 _ ba g | b2 g2 e2
. f Dbag | d2 b,2 e2
C2 _ agf | a2 c2 b,2
e2 C2 D2 | . c a fd f
b2 _ ga b | g2 _ efd
C3 D E F | e2 c2 g2
E2 D4 | g2 g,2 b,2
% Wind the same figure upwards to G sharp.
. g ECbC | c2 e2 g2
. a FDC D | f2 d2 f2
. b GED E | g2 e2 g2
F3 E D C | a2 d2 b,2
b2 a2 g2 | g+f a +fg b,
a2 D2 C2 | +fed+f ed
b2 E2 D2 | g+fgb ag
C3 b a g | a b C D d b,
a2 ga b+f | d2 e2 d2
g4 _ +f | g,2 b,2 d2
% The lower hand slips away with the opening.
b2 G2 D2 | . g ECbC
E2 _ D C b | C2 _ ba g
a2 D2 b2 | . d b g+fg
a2 _ +fga | +f2 d2 e2
b3 a g +f | g, a, b,c b,a,
g2 _ +fed | b,2 g,2 g,2
e3 +f g a | c2 d2 c2
b2 _ a g f | g,2 b,2 d2
% First appearance of the third lower. Two aching suspensions.
e2 cb, c d | c2 e2 a,2
e2 a2 b2 | c2 f2 e2
C4 _ b | a2 b2 +g2
_ a a3 +g | e2 f2 e2
a2 b2 E2 | a,ce a+ga
D2 _ C b a | f2 e2 d2
+g2 E2 D2 | e2 c2 b,2
C2 b2 +g a | a,2 e2 f2
% Through the minor supertonic to the subdominant.
. e C a+ga | e2 a2 f2
b2 _ agf | d2 b,2 d2
. d b g+fg | g,2 g2 d2
a3 b +C D | f2 a2 f2
+C2 D2 E F | a,2 f,2 +c2
a3 g f e | +c2 d2 +c2
f2 _ ed+c | d2 f2 f2
d2 a2 g2 | f2 de eg
f3 g a nb | a2 d2 f2
C2 _ nb ag | a2 f2 e2
a3 g f e | f2 a,2 d2
f4 e2 | a,2 d2 c2
% For a moment the hands lose sight of one another.
d2 .4 | . d b gf g
e2 g2 b2 | c2 _ b,a,g,
. g ECbC | e2 a2 e2
D2 _ ba g | b,2 d2 e2
% A closer exchange. The hand with the answer is now overhead.
. f D bag | . d b gf g
C2 _ agf | a2 _ fed
e2 C2 D2 | . c a fd f
b2 _ ga b | g2 _ efd
C3 D E F | e2 c2 g2
G2 _ F E D | c2 e2 g2
E3 D C b | c2 c2 e2
a2 _ gf e | f2 c2 d2
d2 gf e d | g,2 b,2 g,2
c6 | c6
"""

_F = """
% Six notes coming home after the leap.
g E D C3 b1 a | .12
g a1b1 C D b C | .12
b4 C b a g | d b a g3 +f1 e
a g1+f1 b C D b | d e1+f1 g a +f g
% The countersubject grows a tail of running notes.
a b1C1 D C b a | +f d b, e1d1 g1a1 +f1d1
b a1g1 C b a g | g +f e d1e1 +f1g1 e1b,1
a b a e1f1 g1a1 f1g1 | d4 f c c d
e d1c1 d e f d | c a, b, c a, g,
% Subject below. A new answer climbs across it.
e3 d1 b a g f | g, e d c3 b,1 a,
e f1g1 a b g e | g, a,1b,1 c d b, c
f3 g1 a b C D | d a f g1f1 e1a1 f1g1
E2 D1C1 b a g f | C4 g f1g1 e1d1 f1d1
e4 a g1a1 b1D1 C1b1 | c d1e1 f e g e
+g4 b C D b | e c +g a f e
% In the minor, the flight turns inwards.
e C b a3 +g1 f | c4 d c e d
e f1+g1 a b +g a | c d c d e a,
+g4 a b +g e | b, +g f e3 d1 c
d e1f1 +g a b +g | b, c1d1 e f d e
a1b1 C1b1 a1g1 f _ e1d1 | f4 f d a, f,
d1e1 f1g1 a1b1 C _ b1a1 | f d f a e f
% Turn the subject around. It alights an octave lower.
g4 f e d g | e1d1 c1b,1 d1c1 c b, e
a f d g e +c | f d1e1 f e c a,
d _ e f1g1 a1b1 a1g1 | f d c d f c
f1e1 d1c1 b,1a,1 b,4 c | d f g g, d c
% F sharp major. Four overlapping handfuls of sixteenths.
.1 c1 a1 g1 f1 e1 d _ e1f1 | a,2 .4 .1 d1 nb1 a1 g1 f1
g _ a1nb1 .1 c1 a1g1 f1e1 | e _ f1g1 a f a
d1e1 f1g1 a1nb1 C3 nb1 a | nb _ d c f f
g _ f e4 f | e1f1 g1a1 nb1a1 g1f1 e1d1 c1nb,1
a _ g f4 e | c1d1 e1f1 g1f1 d1e1 f1d1 c1g,1
d3 c1 b, d g b | b, b, g, b, c d
% Invert the long leap.
E g a b3 C1 D | c4 f g g f
E D1C1 b a C b | g a g f a g
C e f g3 a1 b | a4 d e c d
C b1a1 g f a g | e f e d f c
a3 g1 f e1f1 g1a1 b1C1 | f,1g,1 a,1b,1 d1c1 c _ b,1a,1
D3 C1 b a1b1 C1D1 E1D1 | b,1c1 d1e1 g1f1 f _ g1+f1
% A cadence and a single breath.
C4 b a4 +f | e1d1 c1b,1 a,1g,1 d4 d,
g4 .8 | g,4 .8
% The answer begins three eighths before the question is over.
g E D C3 b1 a | .12
g a1b1 C D b C | .6 d b a
b3 a1 g +f g1a1 b | g3 +f1 e d e1+f1 g
C2 D1C1 b d b g | a +f g g3 a1 b
f a1g1 b e f d | a +f g c d b,
e d1c1 f g a b | c4 d e f g
% The two sixths at once.
g E D C3 b1 a | e C b a3 g1 f
g a1b1 C D b C | e c1d1 e f g a
D3 C1 b a g f | b4 g f e d
e4 d c6 | c g g, c6
"""


def build():
    pre = dict(title='The shuttle',meter=(3,8),bpm=68,style='dance',
        voices=parts(_P,[4,3],6,'CDEFGAB'),
        entries=[(.25,0,'The sixth'),(6.25,1,'Below'),(12.25,0,'The climb'),
                 (27.25,1,'In G sharp'),(51.25,0,'The minor'),(75.25,1,'Together')],
        listen=51,
        note='Wait for the dash up a sixth. At first the hands take turns. Then, after a little hesitation, they make the leap together.',
        curves=[(0,65,48),(5,68,54),(8,70,52),(11,64,50),(12,68,53),
                (16,71,60),(22,68,52),(26,62,47),(27,69,53),(31,71,54),
                (37,70,53),(41,65,49),(43,64,47),(47,68,51),(50,63,47),
                (51,67,48),(56,70,57),(62,71,60),(68,64,49),(69,66,48),
                (73,68,52),(75,72,59),(80,71,60),(86,65,53),(88.5,53,44)])
    fug = dict(title='Two wings',meter=(6,8),bpm=87,style='dance',
        voices=parts(_F,[4,3],12,'CDEFGAB',2),
        entries=[(0,0,'Subject'),(6,1,'Answer'),(24,1,'Below'),
                 (42,0,'In A sharp minor'),(48,1,'Below'),
                 (72.25,0,'In F sharp'),(90,0,'Inversion'),
                 (114,0,'Return'),(118.5,1,'Echo'),(132,0,'Together'),(132,1,'Together')],
        listen=45,
        note='At bar 31 the upward sixth takes a dive. Listen for the moment when the hands rise together, each by a sixth.',
        curves=[(0,82,51),(4,87,54),(8,90,58),(15,92,63),(22,84,51),
                (24,89,57),(31,91,60),(39,87,56),(42,83,51),(47,86,55),
                (55,88,59),(61,90,58),(68,86,53),(71,78,46),(72,85,49),
                (79,90,54),(87,92,61),(90,83,54),(96,86,56),(103,90,60),
                (108,86,55),(112,72,43),(114,84,47),(117,88,51),(123,91,58),
                (130,90,61),(132,86,64),(138,80,58),(141,68,51)])
    return pre,fug
