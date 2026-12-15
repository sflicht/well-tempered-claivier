"""XII. A lament with a missing step.

The minor third, the sixth and the seventh are flat by default,
as is B. A plus sign raises a flat degree by one semitone.
Time is measured in quarters, written durations in sixteenths.
"""
import re
from pen import copy

def ink(text,beats):
    text=re.sub(r'([abdeABDE])(\+?)',lambda m:m[1]+('' if m[2] else '-'),text)
    return copy(text,[4,4,3],beats,[2]*3)

def prelude():
    v=ink("""
% A falling bass in six steps. The tune begins late.
.4 a4 _2g | c4 _2b, a,4 | f12
g4 _2c e+4 | c4 _2g, c4 | e+12
C4 _2b g4 | c4 _2g, c4 | e12
b4 _2a b4 | f8 _4 | d+12
_2a _2g f4 | f4 _4 d2. | d12
g4 _2f e+4 | e+4 c4 _4 | c12
f4 .8 | a,4 c4 _2b, | f4 fe eg
.4 e4 _2d | c4 b,4 a,4 | a4 g4 f4
c4 _2d e4 | a,4 _2g, a,4 | a,4 b,4 c4
f4 _2e d4 | a,4 _2g, f,4 | d4 e4 b,4
e4 _2f e4 | c4 _2d c4 | a,4 b,4 c4
g4 _2f e4 | b,4 _2a, g,4 | e4 d4 e4
a4 e4 .4 | c4 cb, a,c | a,4 c4 f4
.4 b4 _2a | d4 _4 b,4 | b,4 d4 e4
g4 _2b a4 | e4 _2d c4 | e4 b,4 c4
D4 _2C b4 | f4 _2g f4 | b,4 e4 d4
a4 _2g g4 | c4 _4 e4 | f4 e+4 e4
b4 _2a _4 | f4 _4 _4 | d+4 d4 c4
_2g _2f e+4 | _2e+ _2c _4 | c8 c4
f12 | a,12 | f,12
""",3)
    return dict(title='The second beat',meter=(3,4),bpm=47,style='grave',voices=v,
          entries=[(0,2,'Six steps'),(1,0,'Voice'),(19,1,'Inside'),(40,0,'Higher'),(48,2,'The quick descent')],
          listen=17,
          curves=[(0,46,42),(4,45,45),(7,47,50),(10,50,57),(13,46,52),(17,43,40),
             (19,48,46),(22,46,49),(28,51,55),(33,46,48),(36,44,42),(39,49,47),(44,51,55),
             (46,48,60),(48,46,53),(52,48,58),(55,42,47),(57,36,37)],
          note='The six steps of the bass take six whole bars. When they return the last time, a single beat will have to do for each.')

def fugue():
    v=ink("""
% The first phrase takes a sixth to climb, a lifetime to come back.
f8 g4 a C | .16 | .16
D6 C b4 a4 | .16 | .16
g a f6 e+ f4 | .16 | .16
e4 ga b4 E4 | c8 d+4 eg | .16
C6 b a4 g4 | a6 g f4 e4 | .16
bC a6 g e4 | d+e c6 b+,c4 | .16
.4 e4 f4 gb | g,6 a, c4 e4 | c8 a,4 g,4
Da fe f6d | d6 b, c4 b,4 | f,6 g, a,4 b,4
a8 g4 CE | c6d e4 fe | f8 g4 aC
F6 E D4 C4 | a8 f4 a4 | D6 C b4 a4
b C a6 g a4 | e4 d8 c4 | g a f6 e+ f4
D6 b a4 g4 | f6 d c4 b,4 | b,8 c4 e4
% Ab major.
a8 b4 C E | c4 f e e4 c4 | a,4 d c e g a4
F6 E D4 C4 | a6 g f4 e4 | d4 e4 b,4 c4
b C a6 g a4 | e4 c6 b, c4 | e4 f4 e4 a,4
.4 DC ba gf | .4 fe dc b,a, | .16
e4 ba gf ed | c4 dc b,a, g,f, | .16
c4 .12 | a,8 .8 | a,8 b,4 ce
.16 | ad fc b,f, g,a, | f6 e d4 c4
.8 Cb a4 | de c6 e c4 | b,c a,6 g, a,4
% The descent of the prelude, beneath a half-remembered phrase.
a4 g4 _4 b4 | c8 _4 f4 | f4 e+4 e4 d+4
_2a _2g _4 _4 | f4 e+4 c4 _4 | d4 c4 e+4 c4
ag g6 e+ f4 | c4 _8 a,4 | f4 e4 c4 f4
.4 a4 b4 C4 | .4 fe d4 c4 | f6 c d4 e4
E6D C4 b4 | g6f c4 e4 | c4 b,4 a,4 g,4
a4 .4 C6a | c4 fg af ec | f,4 dc f4 c4
% The first return, in the middle.
b4 ab C4 DF | f8 g4 aC | d8 e4 f4
F6 E D4 C4 | D6 C b4 a4 | d4 a,4 b,4 c4
bC a6 g a4 | ga f6 e+ f4 | e4 d4 c4 f4
a4 g4 f6e+ | c6 b, _2a, c4 | f4 e4 d4 c4
f8 g4 aC | a,4 cd e4 fe | f6d c4 a,4
D6 C b4 a4 | g6 e e4 c4 | b,4 c4 g,4 f,4
ga f6 e+ f4 | c4 a,4 c4 a,4 | c4 d4 c4 d4
f12 e+4 | c6 a, b,4 c4 | a,8 d4 c4
f16 | a+,16 | f,16
""",4)
    return dict(title='One step more',meter=(2,2),bpm=71,style='grave',voices=v,
       entries=[(0,0,'The sixth'),(12,1,'Answer'),(32,2,'Below'),(48,0,'A flat'),(80,2,'Six steps'),(104,1,'Inside'),(120,0,'At the top')],
       listen=21,
       curves=[(0,69,46),(7,71,53),(12,68,47),(21,74,55),(31,71,52),(36,73,57),(41,77,63),(46,70,53),
           (48,72,51),(54,75,57),(59,70,48),(64,74,53),(69,75,52),(76,67,41),(80,65,45),
           (89,71,54),(95,73,59),(101,74,57),(104,71,52),(113,73,62),(118,70,53),(124,73,65),
           (129,70,61),(134,64,53),(136,55,42)],
       note='The bass remembers the prelude. Listen for six steps down by semitones while the highest voice tries to rise.')

def build():
    return prelude(),fugue()
