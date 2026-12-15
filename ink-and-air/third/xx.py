"""XX. What remains of the dance when the bow changes hands.

The bourree loses its major third. In the middle of the prelude you can
hear two hands making the sound of a single violin. In the fugue the
interval of a fourth, so light in the dance, becomes the start of a lament.
"""
from pen import copy

def prelude():
    # Three sixteenth-note groups. An unaccompanied line at first. The
    # open string gets left behind as the line reaches the upper register.
    u=copy("""
EaD+a EaCa baDa | .12
Caeb CaeC FDg+D | .12
ECaE DbgD CaeC | a4 b4 c4
beg+e fede caeg+ | e8 .4
aeca befe CeDe | a4 g+4 a4
EeDe Cebe aege | c4 e4 f2e2
afgf afCf Dbga | f4 d4 g4
bCDF Dgbg ECgE | g4 b4 C4
% The repeated string is now below the tune.
E4 D3C b4 | cege g,db,d g,dgd
C4 b3a g4 | aCeC gdbd ecgc
a3g f2e2 d4 | fdaf b-,dfd b-,gdg
e2g2 C4 b4 | cgeg egeg g,db,d
C2b2 a2g2 f2e2 | aeCe faCa dafa
d4 g3f e2d2 | b,gdg b,gdg cgeg
cegc egCe gCEg | c4 .4 e4
baDg+ aCef+ g+bed | d4 c4 b,4
% Fold the first sentence into the minor subdominant.
afda FDaC DaFD | d4 f4 d4
b-gdg b-ege aeC+e | g4 e4 c+4
DFED Cbag fedc | f4 e4 d4
b-agf efdc db-gf | g4 a4 b-4
aDfa dbga bEDe | f4 b,4 g+4
Ceae bdaf g+ebg+ | a4 d4 e4
a2e2 a2b2 C2b2 | ceae dfdf aCeC
a4 g+4 .4 | fdaf ebeb aeca
% The last echo is exchanged by halves of the bar.
.4 eaca Eaba | acea a4 c4
DaCa baCg+ aCba | f4 e4 c4
f3e d2f2 b2a2 | dafa b,fdf g+ebe
g+2b2 e2g+2 b2D2 | eb,ed cb,g+,b, e,b,g+,b,
CaeC DaFb EaCa | a,4 d4 c4
FbaD ECba g+fed | d4 e,4 e4
ca,b,c eabC E2D2 | a,4 c4 a4
C2b2 a8 | e4 a,8
""",[4,3],3,[1,1])
    return dict(title='The open string',meter=(3,4),bpm=96,style='running',voices=u,
        entries=[(0,0,'The bow'),(24,1,'Under the tune'),(66.5,0,'The dance of XIX')],
        curves=[(0,93,58),(9,98,62),(21,99,64),(24,94,53),(39,98,59),(47,92,51),
                (48,98,60),(57,101,65),(65,92,53),(72,95,55),(83,100,62),(88,96,66),(92,89,57),(95,72,45)],
        note='The first two bars belong to a single hand. Listen for the dance from the previous fugue as the string changes hands.')


def fugue():
    v=copy("""
% The fourth and the long fall. The answer begins as the last note
% of the question moves on. A turn, then a single bass, not a crowd.
.16               | e4 a2b2 C3b a2g+2     | .16
.16               | a4 e4 f2d2 e4          | .16
b4 E2F+2 G3F+ E2D+2 | g2f+2g2a2 b2a2 g2f+2 | .16
E4 b4 C2a2 b4 | g2fe d+2g2 e2f+2 g2f+2 | .16
g4 C2D2 E3D C2b2 | e2de e4 g4 e2d2 | c4 a,2b,2 c3b, a,2b,2
C2e2 f2a2 g4 _2f2 | c4 d4 e2d2 c2b,2 | a,4 d4 g,8
g2d2 C2D2 E2D2 C2b2 | b,4 e2f2 g2f2 e2d2 | e4 a,2b,2 c3b, a,2g+,2
C4 b2g+2 a4 g+4 | e4 d4 c2f2 b,4 | a,4 e,4 f,2d,2 e,4
% A little canon descends into C.
a2b2 C2a2 D2C2 b2a2 | c4 .4 f2e2 d2c2 | a,4 .4 d4 g,4
g2a2 b2g2 C2b2 a2g2 | b,2c2 d2b,2 e2d2 c2b,2 | e4 .4 a,4 f,4
f2g2 a2f2 b2a2 g2f2 | a,2b,2 c2a,2 d2c2 b,2a,2 | d4 .4 g,4 e,4
e2f2 g2e2 a2g2 f2e2 | g,2a,2 b,2g,2 c2b,2 a,2g,2 | c4 .4 f,4 c4
d4 g4 _2f2 e2d2 | b,2a,2 b,2c2 d4 c2b,2 | g,4 e,4 b,4 g,4
e6 .10 | c4 .4 g4 C2D2 | c4 c2d2 e4 a,2b,2
% Now the continuation must make a cadence in the dominant.
.8 E2D2 C2b2 | E3D C2b2 C4 g4 | c2b,2 a,2g,2 a,4 e4
F+3E D2C2 b4 _2a2 | a2g2 f+2e2 d+4 _4 | d4 .4 b,4 _4
g4 f+2e2 d+4 e2f+2 | b,4 c4 b,2a,2 g,2a,2 | e4 a,4 b,4 e,2d+,2
g4 C2b2 a2g2 f+4 | b,4 g4 c2b,2 a,2d+2 | e,4 e4 a,4 b,4
% Two voices alone in the middle, the bass takes what they leave.
e4 b2C2 D3C b2a+2 | .16 | e4 g2a2 b2a2 g2f+2
b4 f+4 g2e2 f+4 | .8 e2c2 d+4 | g2f+2 d+4 c4 b,4
g2b2 E2F2 G2E2 F2D2 | b,4 g2a2 b2g2 a2f2 | e4 .4 .8
E2C2 D2b2 C2a2 b2g2 | g2e2 f2d2 e2c2 d2b,2 | c4 .4 a,4 g,4
a4 D2E2 F3E D2C+2 | f2e2 f2g2 a2g2 f2e2 | d4 b-,2g,2 d4 d2a,2
D4 a4 b-2g2 a4 | f2ga e2c+2 d4 c+2e2 | d4 c+4 g4 e2a2
% The fall sounds in the bass under a chain of suspensions.
F4 _2E2 _2D2 _2C2 | a4 b-4 a4 g4 | d4 g4 f4 e4
_2b-2 _2a2 _2g+2 a4 | f4 e4 b,4 c4 | d4 c4 e4 a,4
C2b2 a2g+2 a4 b4 | e4 .4 c4 d4 | a,4 f,2e,2 f,4 g+,4
C4 .4 .8 | e4 a2b2 C3b a2g+2 | a,4 f2g2 a2g2 f2e2
C4 b4 a2f2 g+4 | a4 e4 f2d2 e4 | f4 g+4 d2b,2 e4
% The dance appears once in its own register. The middle voice
% climbs into the treble to take the weight of the new register.
E4 A2B2 C^3B A2G+2 | C2b2 a2g2 E3D C2b2 | a4 f2g2 a4 d2e2
A4 E4 F2D2 E4 | C4 b4 a2f2 e4 | a4 g+4 d2f2 a2g+2
C2E2 a4 b2C2 D2b2 | e2c2 d4 d2e2 f2d2 | a4 f4 g8
C4 b2a2 g+2a2 b2g+2 | e4 d2c2 b,2c2 d2b,2 | c4 d4 e8
a16                  | c16 | a,16
""",[4,4,3],4,[1,1,1])
    return dict(title='The fourth',meter=(4,4),bpm=85,style='singing',voices=v,
        entries=[(0,1,'The dance'),(8,0,'Answer'),(16,0,'In C'),(24,2,'Bass'),(54,1,'In C'),
                 (72,0,'In E'),(88,0,'In D'),(108,1,'Return'),(116,0,'The high voice')],
        note='A rising fourth, then a descent that almost gives it all back. The bass sings it just once before the lines begin slipping down in pairs.',
        curves=[(0,85,56),(9,87,61),(30,86,62),(37,90,64),(49,85,59),(52,79,53),(60,85,59),(66,89,66),
         (72,82,51),(80,87,58),(89,89,65),(97,83,63),(103,78,49),(109,86,56),(118,86,66),(127,84,61),(132,71,44)])
def build():return prelude(),fugue()
