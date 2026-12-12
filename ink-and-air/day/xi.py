"""XI. The children go down to the river.

Sixteenth-note units. The signature supplies B flat. A plus sign
raises the written pitch by a semitone, thus b+ means B natural.
"""
import re
from pen import copy

def ink(text,octaves,n,unit=2):
    text=re.sub(r'([bB])(\+?)',lambda m:m[1]+('' if m[2] else '-'),text)
    return copy(text,octaves,n,[unit]*len(octaves))

def prelude():
    v=ink("""
% A single open fifth in the water, falling away to a sixth.
f3e1f DCb | f6 b,dg
a3g1a Cga | fcf e4f
b3a1b gfe | d4g c4g
faC D4C | afa b4a
b3a1g a3g1f | gbg fca
g4a b+CD | e4f g4b+
E3D1C b+ag | C4e gdg
C4g e4. | cec edc
% The river sings the tune back in the dominant.
E4G C4D | c3b+,1c agf
C4b+ E4C | e3d1e gce
a3g1a b4a | f4a d4f
g3f1e C4b | egc a4g
a3g1f b4a | faf d4f
g3f1e .2eg | egc gcg
C3b1a gfe | f3e1f c4c
f4e f4. | a4g f4e
% The relative minor changes the size of the leap.
d3c+1d bag | d6 g,4e
f3e1f afd | d4d f4f
e3d1c+ d3e1f | a,ea, fda
g3f1e _2fe | b4g a4c+
f4a FDE | d4f d4g
E3D1C+ .2gf | a3f1e a,4a,
d4f e3d1c+ | f3e1d a,4a,
d4. .2ab | dfa Dfd
% A little more daylight with each ascent.
C3b1a _2bC | f4f d4a
D3C1b _2CD | g4g e4f
E3D1C _2DE | a4a f4g
F4E DCb | d4g f4g
a4. f3e1f | f3e1f d4a,
DCb a3g1a | b,dg fca
g3f1e Cba | c4g egf
a3g1f _2gf | f4a d4b,
e4g C3b1a | c4e a4d
b3a1g g4e | g4b, cgc
faC FaC | f4a, d4e
f12 | f12
""",[4,3],3)
    return dict(title='By the ford',meter=(6,8),bpm=83,style='singing',voices=v,
        entries=[(0,0,'Reed'),(24,1,'Reflection'),(48,0,'D minor'),(84,1,'At the octave'),(85.5,0,'Reed')],
        listen=29,
        curves=[(0,79,54),(9,85,57),(17,87,62),(22,78,49),(24,82,53),(31,85,58),
                (39,86,58),(47,78,46),(48,79,49),(57,84,55),(61,87,61),(68,78,52),
                (72,82,51),(80,87,64),(84,78,49),(87,82,54),(96,85,58),(102,80,53),(106,66,44)],
        note='One voice begins with a little dip and an upward leap. When it returns the left hand has already begun it three eighth notes early.')

def fugue():
    v=ink("""
% First voice. The sixth will be the leap in every entry.
.12 | f4 ef DC | .12
.12 | ba ga fd | .12
.12 | g4 _2f e4 | .12
C4 b+C AG | fe de ce | .12
FE DE Ca | a,g, f,g, a,c | .12
D4 _2C b+4 | f4 _2e g4 | .12
C4 ga bC | e4 ef ga | .12
D4 Cb ag | b4 ag fe | .12
% The bass comes in, sending the sinking thirds upwards.
a4 ga FE | c4 _2f a4 | f4 ef DC
DC bC af | f4 df .4 | ba ga fd
b4 _2a g4 | d4 _4 e4 | g4 _2f e4
aC FD Ca | c4 a4 f4 | f4 d4 a4
% Two by two
bg EC ag | d4 g4 e4 | g4 c4 c+4
a4 gf ed | f4 d4 b,4 | d4 b,4 g,4
c+4 de fg | a,4 .8 | a,4 b+,c+ de
f4 ef ge | .12 | d4 c+d b,c
ab ga fe | .12 | fg ef dc
d4 _2e1f1 g4 | .12 | b,4 _2a, g,4
f4 ef ga | d4 c+4 e4 | d4 a,4 c+4
a4 _2g f+4 | f4 _2e d4 | d4 c4 d4
% G minor. A darker answer takes the sixth.
g4 f+g ED | b,4 d4 g4 | g,4 d4 c4
Cb ab gC | e4 f+4 e4 | c4 d4 c4
a4 _2g f+4 | c4 e-4 d4 | f4 c4 d4
g4 .8 | d4 b,c de | b,4 ge dc
.12 | f4 ef DC | a,4 g,a, b,c
.12 | ba ga fd | gf ef db,
b4 _2a g4 | g4 _2f e4 | e-4 f4 cg
D4 CD FE- | f4 .8 | b4 ab DC
% B flat. The subject sings over a running bass.
GF EF DC | .12 | e-d cd b,a,
C4 _2b a4 | .12 | a,4 d4 f4
b4 fb ag | d4 d4 ce | g4 d4 fc
f4 eg f4 | a,4 c4 a,4 | f4 c4 d4
ga ba EC | e4 f4 g4 | c4 d4 c4
D4 .4 ga | b4 .8 | g,4 b,c ed
% A chase to the high water mark.
D4 ED BA | f4 ef DC | b,4 cd ga
DF EC D4 | ba ga fd | g4 c4 b,4
E-4 _2D C4 | g4 _2f e4 | c4 b,4 c4
a4 .8 | f4 eg af | f4 ce df
.12 | f4 .8 | d4 c+d b,a,
.12 | e4 ef ga | c4 cd ef
.12 | g4 fg ED | e4 de g4
E4 DE DC | Cb ab ge | a4 fg b,c
FD Ca bg | a4 f4 d4 | d4 a,4 g,4
C4 _2b a4 | e4 _2d c4 | e4 g,4 c4
C4 ga FE | a4 c2f a4 | f4 ef DC
DC bC a4 | f4 df .4 | ba ga fd
b4 _2a g4 | d4 _4 e4 | g4 _2f e4
Ca FD Ca | e4 a4 f4 | c4 d4 a,4
bg D4 DC | d4 g4 f4 | g,4 b,4 a,4
b4 _2a1g1 g4 | d4 _2c e4 | g,4 a,4 c4
a12 | f12 | f,12
""",[4,4,3],3)
    return dict(title='Across the stones',meter=(3,4),bpm=97,style='dance',voices=v,
       entries=[(0,1,'Reed'),(9,0,'Answer'),(24,2,'Below'),(45,2,'D minor'),(60,0,'G minor'),(72,1,'The sixth'),(81,0,'B flat'),(102,1,'At the top'),(120,1,'Last echo'),(132,2,'Below')],
       listen=35,
       curves=[(0,94,52),(9,98,55),(18,99,59),(24,96,57),(36,101,64),(44,94,49),
         (48,92,45),(58,98,57),(64,101,60),(69,93,50),(72,97,53),(80,98,58),
         (87,94,49),(96,100,57),(102,103,62),(109,97,51),(118,100,56),(123,104,66),
         (131,98,58),(138,101,65),(144,94,57),(147,90,53),(150,76,46)],
       note='Listen for the leap of a sixth from the prelude. When the middle voice sings it high up, the other two are already dancing.')

def build():
    return prelude(),fugue()
