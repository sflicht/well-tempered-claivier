"""I. The front door opens inwards.
The first bar goes out by a third and finds its way back twice.
The fugue lets the second half of the phrase wait.
"""
from pen import copy

def prelude():
    lines=copy("""
% The unaccompanied call. A thread of faster notes works backwards through it.
C2E2 D2C2 g2a2 b2C2 | .16
EDCb abCb aCba gbCE | c2e2 f2e2 f2d2 e2c2
a2C2 b2a2 e2f+2 g+2a2 | f2a2 g2f2 c2d2 e2f2
bCDE DCba gbag f+edc | g2 b2 f+2 d2 b,2 .2 d2 a,2
b,2d2 c2b,2 g2f+2 g2a2 | g,a,b,g, a,cdg b,cdg edcd
% Across to the dominant, a conversation in short pairs.
b2D2 C2b2 a2g2 f+2e2 | g,a,b,g, ecdf+ dced a,f+ag
f+2a2 g2f+2 e2g2 C2b2 | dcd f+e gad ceb,g, a,f+dg
abCD Cbag f+gaf+ gCba | f+2 a2 e2 c2 d2 f+2 e2 d2
b2a2 g2e2 f+2D2 g4 | g2f+2 e2c2 d2d,2 g,4
% The lower voice starts work again before the upper can stop.
.4 C2b2 a2g2 d2e2 | g2b2 a2g2 d2e2 f+2g2
f+2g2 e2g2 f2e2 d2c2 | dcb,g, cdec dfgc g,b,a,f,
b,2d2 c2g2 a2e2 f2d2 | g,dg,f, e,ceg face dfga
e2g2 C2D2 E2b2 C2a2 | cdec  a,cb,g, cgde a,cfd
% In the minor the ornaments retire one at a time.
g+2b2 e2g+2 a2C2 b2a2 | eb,g+b, ca,eb, cfec g+eae
b4 _2a2 g+2 a2 b2g+2 | g+2 e2 f2 d2 e2 f2 e2 e,2
a4 .4 a2C2 b2a2 | a,cb,a, ef+g+a f+2a2 g+2a2
e2f+2 g+2a2 E2D2 C2b2 | cb,a,d eb,ca, a,b,db, a,b,g+e
C2e2 f2D2 b-2a2 g2f2 | a,g,a,c dedf gdfe cg,a,d
e2g2 f2e2 d2e2 f2g2 | cdec a,cb,c f,a,g,c dfec
a2C2 b-2a2 g2f2 e2d2 | fafa, g,b-,dc b-,cda, cg,b-,g,
e2f2 g2a2 b2C2 D2b2 | cgdf eca,e g,b,a,c b,g,df
% Exchange. The bass has the first bar, the soprano the second.
C2g2 f2e2 d2c2 d2e2 | c2e2 d2c2 g,2a,2 b,2c2
C2a2 g2f2 e2g2 C2b2 | ca,df egdg cged efdg
aCba gfeg abCD EFGE | f2d2 e2c2 f2a2 g2c2
D2C2 b2a2 g2f2 e2d2 | b,2a,2 g,2f,2 e,2d,2 c,2g,2
C2E2 D2C2 g2a2 b2C2 | e2c2 f2a2 b2f2 g2a2
a2f2 g2f2 e2d2 c4 | f2d2 e2d2 g,2g,,2 c,4
""".replace('~','_'),[4,3],4,[1,1])
    return dict(title='An open door',meter=(4,4),style='singing',bpm=89,voices=lines,
      entries=[(0,0,'Call'),(4,1,'Reply'),(8,0,'In A'),(36,1,'From G'),(62,0,'In A'),(84,1,'Return'),(100,0,'Alone together')],listen=22,
      note='The first eight notes come back in the left hand. At the end a different bass lets the same tune finish its thought.',
      curves=[(0,80,46),(4,88,52),(14,91,58),(26,95,62),(34,82,51),(36,86,50),(47,93,60),
        (54,88,61),(59,78,55),(62,84,46),(74,93,61),(82,95,64),(87,85,55),(94,94,65),(99,79,46),(104,74,47),(107,58,39)])

def fugue():
    voices=copy("""
% 1. The opening call in longer notes. The answering fifth is a fourth.
.16 | c4 e d c4 g, a, | .16
.16 | b, c d e f4 e d | .16
g4 b a g4 c d | c b,1 a,1 g, d e4 a, b, | .16
e f+ g a b4 a g | c a, b, c d1 c1 b,1 c1 d b, | .16
f+ g a b a g f+ g | d b, d f+ e c d b, | .16
a4 g6 f d e | c a, b, c d4 b, c | .16
% 7. The bottom voice.
E4 C b a4 g f | g e g f e4 d c | c4 e d c4 g, a,
g a b C a4 g f | d e f g f4 c b, | b, c d e f4 e d
e g C b a g f g | c4 e f e4 d e | c e c d a, c d c
D6 C b4 .4 | f4 e d g4 .4 | f g a f+ g e d c
% 11. From the fifth. The upper voice goes on through its own cadence.
G4 B A G4 D E | .4 b C g4 a b | b, c d c b, e f+ g
F+ G A B C^4 B A | a4 C D C4 D a | d e f+ g e4 d c
G4 .12 | b g e f+ g6 f | g, a, g, f+, e, c, d,4
.4 D C b4 C b | g e f e d4 f d | b, c d e g4 a f
% 15. A minor. Four bars with the soprano silent.
C4 .12 | e4 a g+ a4 c d | a,4 c b, a,4 e, f+,
.16 | e4 d c b,4 a, g+, | g+, a, b, c d4 f, e,
.16 | a,4 c b, a,4 e, f+, | f,4 e, d, c,4 _ d,
.16 | g+, a, b, c d4 c b, | e, f+, g+, a, b,4 a, g+,
% 19. The soprano steals the cadence.
a4 C b a4 e f+ | a, g+, a, b, c4 b, a, | c4 a, g+, a,4 g+, c
g+ a b C D4 C b | b, c d e f4 e d | e4 d c b,4 e g+,
C4 .12 | e6 d c4 g e | a, e, f, g, a,4 b, c
% 22. Reaching for F.
.4 D6 C D E | f e f d e4 g4 | d f d b-, g, a, b-, c
F4 A G F4 C D | f g a4 f4 e d | a,4 c4 a, g, a, b-,
E F G A B-4 A G | c4 d c e4 f d | c d e f g4 f e
A4 .4 D4 E D | c4 f e f4 e f | f e d c b-,4 c a,
E4 D6 C E D | e4 f d e6 a, | g, c d b-, g, a, c b,
% 27. Three entries climbing in whole steps.
E4 G F E4 b C | g,4 .12 | c d c d g, a, g, e
D E F G A4 G F | f4 a g f4 c d | d f d e f4 e d
E F G F A4 G F | e a g a C4 b a | c4 b, a, f, d, g, a,
G4 B A G4 C D | g4 d c e4 f d | b,4 d f e4 a, b,
E D F G A4 F D | c g a4 C4 a f | c b, a, g, f, g, a, b,
% 32. The prelude in the palm of the upper hand.
C E D C g a b C | e f g a e4 d c | c a, b, a, c4 g, a,
.4 F D C4 D b | f6 e f4 d4 | f, e, d, g, a, g, f, d,
C4 E D C4 g a | .4 g f e4 d f | a,4 c d e4 b, d
b C D E F4 E D | d4 g4 f4 c f | g f b, c d4 e g,
C4 D C b4 a g | e4 d e d4 c b, | c4 f e g,4 a, b,
a4 D F E4 D4 | c4 f a g4 f4 | f,4 d,4 g,4 g,,4
C16 | e16 | c,16
""",[4,4,3],4,[2,2,2])
    return dict(title='The whole step',meter=(4,4),bpm=92,voices=voices,style='singing',
        entries=[(0,1,'Call'),(8,0,'Answer'),(24,2,'Bass'),(40,0,'In G'),(56,2,'The low voice'),(64,1,'In A'),(72,0,'Above'),(88,0,'In F'),(104,0,'In E'),(108,1,'In F'),(116,0,'In G'),(124,0,'Eight notes'),(132,0,'Return')],
        curves=[(0,88,48),(10,93,56),(21,91,54),(30,96,63),(39,84,52),(43,94,60),(56,93,54),(61,86,49),(65,90,54),(75,94,63),(83,82,48),(88,91,56),(97,95,59),(103,87,52),(109,97,62),(120,95,66),(125,91,57),(130,84,47),(136,88,53),(141,90,59),(146,77,51),(150,57,45)],listen=32,
        note='The fugue has stretched out the first four notes of the book. Listen for the moment when all eight fit into a single bar again.')
def build():return prelude(),fugue()
