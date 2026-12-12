"""XXI. Four Gs. A high, nearly stationary point and its moving shadow.
The two players turn the page together. The figure that barely moved
becomes the germ of the chase, and exchanges hands at the octave."""
from pen import copy

def prelude():
    v=copy("""
% First the two high parts breathe together. Their last step diverges.
.4 D3E- F4 E-2D2 C4 D4 | .4 f3g a4 g2f2 f4 f4 | b-4 d4 f4 g4 a4 b-4
G8 _2F2 E-2D2 C2b-2 a4 | b-8 a2g2 g2f2 e-2d2 c4 | e-4 g4 c4 c2d2 f,8
b-4 f4 .4 D4 E-3D C2b-2 | d4 b-,3c d4 f4 g3f e-2d2 | b-,4 d4 f4 b-4 g4 a2b-2
a4 _2g2 f8 .8 | c4 _2b-,2 a,4 b-,2c2 d3e- f4 | f8 d4 g4 b-4 a4
% Four high Gs, over E flat, C, B flat and G.
G4 .2G2 G4 .2G2 F2E-2 D2C2 | b-4 a4 g4 d4 f4 b-4 | e-4 c4 e-4 g4 a4 b-4
D4 _2C2 b-4 a4 g8 | f4 _2e-2 d4 c4 b-,2a,2 b-,4 | b-4 a4 g4 a4 e-4 g4
a3b- C4 _2b-2 a2g2 f4 e4 | c3d e4 g2f2 e2d2 c4 g,4 | f4 e4 d4 c4 a,4 c4
f8 .4 a3b- C2D2 E4 | a,2g,2 a,2b-,2 c4 f4 e2d2 g4 | f,4 c4 f4 d4 c4 c4
% G minor. Move the calls down, leaving the high line free.
D4 _2C2 b-2C2 D2C2 b-4 a4 | g4 .2g2 g4 .2g2 d4 d4 | b-,4 e-4 g4 b-2e-2 g4 f+4
E-4 _2D2 C2b-2 a4 b-8 | g4 f4 g2d2 e-2c2 d2c2 d4 | g4 b-4 e-4 f4 b-,4 d4
c4 g4 _2f2 e-2d2 e-4 f4 | e-4 b-,4 b-,4 g,4 g,4 a,4 | c4 e-,4 d,4 c,4 c4 f,4
g4 a4 b-4 C4 D2C2 b-2a2 | b-,4 c4 d4 f4 f2e-2 d2c2 | e-4 c4 b-,4 a4 b-2a2 b-2f2
% The entire choir reduced to a single part. Then it comes back.
b-3a g2f2 e-2d2 c2b-,2 a,2b-,2 c2d2 | .24 | .24
e-4 _2d2 c4 f4 _2e-2 d4 | g,4 b-,4 a,4 c4 a,4 b-,4 | e-,4 g,4 f4 a,4 f,4 b-,4
G4 .2G2 G4 .2G2 F2E-2 D2C2 | b-4 a4 g4 f4 a4 _2g2 | e-4 c4 e-4 b-4 c4 f4
D2E-2 F4 b-2C2 D4 C4 b-4 | f2g2 a4 d2e-2 f4 f4 d4 | b-4 f4 g4 b-4 a4 b-4
a2g2 f2e-2 d2c2 b-,2a,2 b-,4 c4 | c2b-,2 a,2g,2 f,2e-,2 d,4 g,4 a,4 | f4 c4 d4 b-,4 g,4 f,4
d4 f4 b-16 | b-,4 c4 d16 | b-,4 a,4 b-,16
""",[4,4,3],6,[1,1,1])
    return dict(title='The still point',meter=(3,2),bpm=81,style='singing',voices=v,
        entries=[(1,0,'Two breaths'),(24,0,'Four calls'),(48,1,'The echo'),(72,0,'The lone chorister'),(84,0,'Return')],
        curves=[(0,80,55),(9,84,61),(20,80,53),(25,83,58),(41,82,61),(50,78,54),
                (62,84,63),(72,76,49),(79,80,54),(86,85,64),(95,84,58),(104,74,51)],
        note='Count four Gs in the high voice. At their next appearance someone is singing above them.')


def fugue():
    # A two-part fugue. They have to give one another room to speak.
    # The four repeated notes recur a fourth below in the tonal answer.
    v=copy("""
G2G2 G2G2 F2DE- F2b-2 | .16
E-2CD E-2a2 D2b-a b-2C2 | .16
D2C2 b-2a2 e-2cd e-2c2 | D2D2 D2D2 C2ab- C2f2
g2e-f g2c2 f2dc d2e-2 | b-2ga b-2e2 a2fe f2g2
f2ga b-2D2 C2b-a b-2C2 | a2gf+ gab-C a2d2 g2a2
D2Cb- a2g2 f2ga b-2D2 | b-2CD F2E-2 D2ef g2b-,2
G2F2 E-2D2 C2DE- F2C2 | e-2d2 c2b-,2 a,2b-,c d2a,2
D2b-2 a2g2 f2eg f2a2 | b-,2d2 c2e-2 d2c2 a,2f2
% Calls in the left hand. The answer has changed its tail.
b-4 _2a2 a2b-C C2d2 | g2g2 g2g2 f2de- f2b-,2
g2e-f g2c2 f2dc d2e-2 | e-2cd e-2a,2 d2b-,a, b-,2c2
f2g2 a2b-2 C2ab- C2D2 | d2e-2 f2d2 a,2f,2 e-2d2
E-2DC D2b-2 a2fg a2b-2 | c2de- f2g2 f2e-d c2b-,2
C2b-a b-2a2 g2ag fe-dc | a,2f,2 d2f2 e-2c2 a,2b-,2
d2f2 b-4 F2F2 F2F2 | b-,2d2 gdce- d2c2 a,2b-,2
E-2CD E-2a2 D2b-C D2g2 | c4 .4 b-,2ga b-2e-2
C2a2 D2C2 b-2a2 g2f+2 | a2f+2 b-2a2 g2f+2 e-2d2
% A door opens in the relative minor.
g2b-a f+2da b-2a2 g2b-2 | g4 .4 g2g2 g2g2
a2f+2 a2D2 C2b-a g2f+2 | f2de- f2b-,2 e-2cd e-2a,2
f+2dg g2e-2 f2de f+2a2 | d2b-,a, b-,2c2 d2b-,a, d2c2
g2dc b-,2a,2 g,2b-,d g2a2 | g,4 d2c2 b-,2d2 e-2f+2
b-2ag a2f+2 d2ef+ g2d2 | g2b-,2 c2d2 b-,2c2 e-2b-,2
e-4 _2d2 c2e-2 g2b-2 | c2g,2 a,2b-,2 e-,2g,2 c2d2
a2c2 f+2a2 g2b-2 a2g2 | f+,2a,2 d2f+2 e-2d2 c2b-,2
f+2d2 e-2c2 d4 .4 | a,2b-,2 c2a,2 b-,2a,2 g,2f+,2
% The four notes return in mirror. The alto climbs past the hand
% that calls. Both voices give up a bar, one after the other.
g,2g,2 g,2g,2 a,2cb-, a,2d2 | .16
b-,2dc b-,2e-2 d2e-d c2b-,2 | .4 g,2g,2 g,2g,2 a,2cb-,
c2fa g2f2 f2g2 e-2c2 | a,2d2 b-,2dc b-,2e-2 c2e-d
a,2g,2 f,2d2 g2f2 e-2d2 | c2b-,2 a,2f,2 e-,2d,2 c,2d,2
c2de- f2g2 a2b-C D2E-2 | a,2b-,2 .4 f,2g,a, b-,2c2
F2DC D2b-2 E-2C2 a2f2 | d2b-,a, b-,2d2 g2e-2 c2a,2
b-2g2 c2e-2 a2f2 b-2d2 | g,2b-,2 e-,2g,2 f,2a,2 d,2f,2
g4 _2f2 e-2f2 g2e-2 | e-,2g,2 a,2b-,2 c2d2 e-2c2
D2D2 D2D2 C2ab- C2f2 | b-,2d2 f2d2 a,2f,2 a,2c2
b-2ga b-2e2 a2fe f2g2 | d2e-f g2c2 f2dc d2b-,2
a2fd c2b-,2 a,2b-,c d2e-2 | f2d2 e-2d2 c2b-,a, b-,2c2
f4 .4 G2G2 G2G2 | a,2gf e-dcb-, e-2d2 c2b-,2
F2DE- F2b-2 E-2CD E-2a2 | b-,4 .4 c2a,b-, c2f,2
D2b-a b-2C2 D2E-2 F2D2 | b-,2gf g2a2 b-2c2 d2b-,2
G2F2 E-2D2 C2b-a b-2g2 | e-2d2 c2b-,2 a,2g,f, g,2e-2
a2b-C D2E-2 F2D2 E-2a2 | f2a,2 b-,2c2 d2b-,2 g,2f,2
b-2d2 f2a2 b-8 | b-,2f,2 d,2f,2 b-,8
""",[4,3],4,[1,1])
    return dict(title='The answering hill',meter=(4,4),bpm=111,style='dance',voices=v,
         entries=[(0,0,'Call'),(8,1,'Answer'),(32,1,'Exchange'),(54,0,'From F'),
                  (66,1,'From below'),(96,0,'Inversion'),(101,1,'Echo'),(128,0,'Answer'),(142,0,'Return')],
         note='Two players are enough. After the first cadence in G minor, the voice that leapt down to B flat leaps up instead.',
         curves=[(0,107,59),(13,112,63),(28,109,57),(32,111,63),(50,116,67),(59,108,57),(65,112,62),
           (79,111,62),(92,105,50),(96,104,47),(104,109,53),(119,114,64),(128,110,58),(146,115,67),(155,110,63),(162,94,52)])
def build():return prelude(),fugue()
