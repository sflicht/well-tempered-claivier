"""XVI. A ground changes hands. Five descending semitones fill in the
fourth from G to D. The fugue asks the bass to sing it once more."""
from pen import copy

def prelude():
    v=copy("""
% Four slow steps to the bar over a bass walking in halves.
.4 g3 a1 D4 C4 | b-,4 d4 _8 | g,8 f+,8
b-3 a1 _4 g4 c4 | d4 c4 _4 g,4 | f,8 e,8
e-4 g3 a1 b-4 f+4 | c8 d8 | e-,8 d,8
g8 _1 f+2 g1 a4 | e-4 c4 a,4 d4 | c,8 d,8
% The dotted figures leave the upper hand.
g4 d6 e- d4 | b-,3 c1 b-,4 a,3 g,1 a,4 | g,8 f+,8
d4 f4 g e g4 | b-,3 a,1 c4 _3 d1 e4 | f,8 e,8
g4 e-3 g1 f+3 g1 a4 | c3 d1 c4 a,3 b-,1 d4 | e-,8 d,8
C4 a g f+4 a4 | e-3 d1 e-4 d3 c1 d4 | c,8 d,8
% The ground climbs a fourth inside the chord.
b- D C b- C g a b- | d8 e-8 | g,4 b-,4 e-4 g,4
C D C b- a g a b- | e8 f8 | a,4 c4 f,4 d4
a D C a b- D C b- | f+8 g8 | d4 a4 g4 e-4
D C D E- D4 a4 | a8 f+8 | d4 _4 d8
% Escape into the relative major. The dotted rhythm gives way.
g4 b- g b- C D4 | d4 g, f, g,4 d4 | g,8 g,4 f,4
C D E- D _2 C b- a | f8 b-4 f4 | a,8 g,4 d4
g a b- C D4 G4 | e- f g a b-4 _2 g | e-4 g4 b-,4 e-4
F3 D1 C a b-4 a4 | b-4 a g f4 e-4 | d4 f4 d4 f,4
% An aria on B flat.
b-4 D3 C1 a4 C3 b-1 | d6 g f4 c4 | b-,8 a,8
a4 b-3 a1 g4 e-4 | f4 d4 e-4 c4 | f,8 e-,8
d3 e-1 f4 g3 a1 b-4 | b-,4 d4 b-,4 d4 | b-,8 g,8
a6 g f+4 .4 | c4 b-,4 d6 c | f+,4 g,4 d,8
% The high voice has sprung free. Bring the steps back below it.
b- D C b- a D C4 | d e- d4 _8 | g,8 f+,8
b- a f a e g C b- | d4 a,4 c e g e | f,8 e,8
C D E- C b- a g f+ | g8 d8 | e-,8 d,8
g e- d e- d8 | g,4 c4 a,8 | c,8 d,8
% After the caesura the ground takes half the time.
.4 f+3 g1 a4 .4 | b-,4 a,4 d4 c4 | g,4 f+,4 f,4 e,4
g6 f+ g6 e- | b-,4 d4 e-4 c4 | e-,4 d,4 c,8
d4 b-3 a1 g4 f+4 | b-,4 d4 b-,4 a,4 | d,16
g16 | b-,16 | g,,16
""",[4,4,3],4,[2,2,2])
    return dict(title='The moving ground',voices=v,meter=(4,4),bpm=71,style='grave',
        entries=[(0,2,'G to D'),(16,2,'Again'),(32,1,'Inside'),(48,0,'In B flat'),(80,2,'Return'),(96,2,'Half the time')],
        listen=9,note='The bass takes five half steps down from G to D. After two descents it runs backwards in the middle voice. Now D climbs to G.',
        curves=[(0,67,51),(6,69,55),(14,66,50),(16,71,58),(26,73,61),(32,70,54),(41,75,59),(47,68,48),(50,76,60),(61,78,65),(64,70,54),(72,68,51),(79,59,43),(83,74,63),(92,69,61),(95,54,48),(98,64,47),(102,68,54),(105,61,50),(108,48,38)])

def fugue():
    v=copy("""
% 1. The other hand begins in D minor.
g3 a1 D C4 b- | .12 | .12
a g f+ g4 d | .12 | .12
e- c d f+ g a | .12 | .12
b-3 C1 F E4 D | d3 e1 a g4 f | .12
C+ D g f4 g | e d c+ d4 a, | .12
f e f e4 g | b-, g, a, c+ d e | .12
a4 . a3 g1 e- | f4 e d4 c | .12
d f g e- d f | b-, a, b-, c b-, a, | .12
% 9. The answer becomes a bass.
b-3 a1 f+ g4 b- | d3 c1 a, c4 d | g,3 a,1 d c4 b-,
C4 a b- g f+ | e- d c b-,4 a, | a, g, f+, g,4 d,
g f+ g a4 f+ | c a, b-, d e- c | e-, c, d, f+, g, a,
d3 e-1 f g4 a | b-,4 c e-4 d | b-,4 a, g,4 f,
% 13. Through B flat. The short note on the second beat changes hands.
b-4 f g f e- | f3 d1 e- d4 c | d4 c b-,4 a,
d e- f g a b- | b-,4 c e-4 d | b-,4 a, g,4 f,
C4 b- a4 g | f e- d c d e- | f,4 d, f,4 a,
f4 .8 | d3 e-1 f g4 e- | b-,4 c e-4 c
.12 | b-,3 c1 f e-4 d | d3 e-1 b-, c4 g,
.12 | c b-, a, b-,4 f, | a, g, f, g,4 d,
.12 | g, e-, f, a, b-, c | e-, c, d, f, g, a,
.6 g4 b- | d4 c b-,4 c | b-,4 a, g,4 a,
% 21. The upward leap falls back on itself.
D3 C1 g a4 b- | b-, e- d c4 d | b-, c b-, a, g, f,
C D E- D4 C | e-4 f g4 e- | c4 d e-4 f
b- D C a b- a | d4 e- f4 d | g4 c d4 f,
g4 f e-4 g | b-,4 a, g, a, b-, | g,4 e-, c,4 e-,
% 25. In the subdominant the parts turn together.
C3 D1 G F4 E- | g3 f1 e- f4 g | e-3 b-,1 e- d4 c
D C b C4 g | f e- d e-4 d | b, c g, c4 b-,
a- f g b C D | c b, c d e- f | f, d, e-, g, c b,
E-4 D C4 b | g4 f e-4 d | c4 b, c4 f,
C4 .8 | e- f g g+ g f | g+,4 f, g+,4 b-,
g3 f1 e- f4 e- | e-4 d c4 b-, | c4 b-, g+,4 g,
b-4 a g4 f+ | d4 c b-,4 a, | b-,4 c g,4 d,
g4 a b-4 g | g, b-, c b-, d e- | b-,4 g, d4 b-,
% 33. A narrow double entry and the break.
a3 b-1 a b-4 a | f4 e g4 e | d3 e1 a g4 f
g3 a1 D C4 b- | c b-, a, f+4 d | e- b-, c d4 b-,
a g f+ g4 d | c4 d e-4 b-, | c b-, a, g,4 b-,
e- c d f+4 . | a,4 b-, d4 . | c a, g, d,4 .
% 37. The ground. Six whole bars under the soprano.
g3 a1 D C4 b- | d6 e-4 g | g,12
a g f+ a4 d | d4 c a,6 | f+,12
d f a b-4 a | a,4 c d4 f | f,12
g4 a g4 c | c10 g, | e,12
C4 b- C g c | g e- c e-4 g, | e-,12
d4 f+ a4 f+ | f+,4 a, d4 c | d,12
% 43. The last cadence waits one bar.
b-4 a g4 f | d4 b-, c4 d | g,4 f, e-,4 d,
g a b- C4 b- | e- f g a4 g | c,4 d, e-,4 c,
a4 g f+4 a | f+4 d _4 c | d,12
b-4 a g4 _ | d4 f e-4 c | g,4 f, c,4 e-,
f+4 g a4 f+ | d4 a, d4 c | d,12
g12 | b,12 | g,,12
""",[4,4,3],3,[2,2,2])
    return dict(title='What the ground remembers',meter=(6,8),bpm=92,style='singing',voices=v,listen=37,
      entries=[(0,0,'Subject'),(9,1,'Answer'),(24,2,'In the bass'),(48,1,'B flat'),(60,0,'Inversion'),
               (72,0,'In C'),(96,2,'From below'),(99,0,'Above'),(108,2,'Ground'),(108,0,'Subject')],
      note='The opening rhythm of the prelude has become a dance. The bass finds its old six notes under the dance, one per bar.',
      curves=[(0,84,47),(9,90,54),(22,93,60),(30,96,65),(37,89,53),(44,93,61),(48,82,47),
       (53,89,54),(61,93,59),(67,98,64),(72,86,54),(82,91,59),(89,85,52),(95,96,60),(102,99,64),
       (107,74,47),(109,82,50),(116,87,59),(124,84,58),(129,91,64),(134,93,67),(138,80,53),(141,62,40)])
def build():return prelude(),fugue()
