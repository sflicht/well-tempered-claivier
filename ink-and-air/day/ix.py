"""IX. One sweep of the strings. In the little French prelude the tune
is spread between two hands. The fugue can afford to sing it in one."""
from pen import copy
import re

def parts(s,beats,sharp='cdfg'):
    """Notes spelled in the key. n cancels, # adds a sharp.
    Durations count sixteenths. The bass reads one octave lower."""
    def inflect(m):
        step,acc=m.groups()
        if acc=='n':return step
        return step+'+'*(int(step.lower() in sharp)+int(bool(acc)))
    return copy(re.sub(r'([abcdefgABCDEFG])([n#]?)',inflect,s),
                [4,4,3],beats,[1,1,1])

P=parts("""
% 1. One hand releases as the other plucks.
.3g b2E2 G3F | .2e4 g4b2 | eb,e2 g2e2 b,2g,2
E2D2 C4 b3a | g4 e2a2 f4 | c3b, a,2c2 d2b,2
g3a b2g2 C2G2 | e4 d2e4 b2 | e2g2 b,2e2 c2e2
F2E2 D2EF E4 | C2a2 b4 g2a2 | a2f2 b,4 c2f2
D3C b2a2 g3f | f2g2 d4 b,2a,2 | b3a g2f2 e2c2
e3d e2g2 b3C | b,2c2 g,2e2 d2e2 | g,2a,2 c2e2 g4
D2CD E3D C2b2 | f2a2 g4 e2d2 | b,2f,2 g,2e,2 a,2b,2
C3b a#2g2 a#4 | e4 f4 d2c2 | e2c2 d2b,2 f2f,2
b4.2b2 D3C | d2f2 b,2d2 f4 | b,2d2 g2d2 b,2a#,2
% A question in B.
b2a#b C2F2 D3E | g4 f4 b2a#2 | g,2b,2 a#,2d2 b,2f2
F2ED C2D2 A#2F2 | a#2g2 a#2d2 f4 | d2e2 f2b,2 f2d2
G3F E2D2 C2b2 | b2a#2 g4 e2d2 | e2f2 c2b,2 a#,2g,2
a#2g2 f2F2 D2C2 | f2c2 a#,2f2 f2e2 | f,2e,2 d,2a#,2 b,2f,2
b6 .6 | d3e f2d2 g2f2 | b,4 d2b,2 e2d2
% 15. Turns inward. In the relative minor the middle voice takes the tune.
.3 e g2 b2 E3D | .2 c2 b,2 e4 g2 | cg,c2 e2g,4 e,2
C2 b2 a4 g3f | e4 c2f2 d4 | a,3g, f,2a,2 b,2g,2
e3f g2e2 a2E2 | c4 b,2c4 g2 | c2e2 g,2c2 a,2c2
D2 C2 b#3a# g2 b#2 | a2f2 g2d2 e2d2 | f2d2 g,2f,2 e,2g,2
C6 .6 | e3d c2 f2 a3g | c4 a,2f,2 c4
.2c2 e2a2 C4 | .3a, c2e2 a3c | a,e,a,2 _4 _4
b4 _2a2 g2f2 | d4 .2c2 b,2a,2 | g,2b,2 d2d2 e2f2
e4 g2f2 e2d2 | c2b,2 c2d2 b#,4 | a,2g,2 .2f,2 g,2g,,2
c6 e3d c2 | e,2g,2 a,2b,2 e,2g,2 | c,4 f,2g,2 a,2e,2
% 24. Open strings. From the bass upwards in long strokes.
a4 .2 e2 a3g | e3d c2g,2 c4 | a,4 _2c2 f,2e,2
f4 .2 c2 f3e | c3b, a,2f,2 d2a,2 | f,4 _2a,2 b,,2a,,2
d4 f2C2 D2C2 | f,4 b,2d2 f4 | b,,2d,2 d2f2 b,2a,2
b4 C4 D2G2 | g4 e4 f2b2 | g,2e2 a4 f2g2
% 28. The high voice lightly displaces the original figure.
.2 g b E3 b G3 F | .2 e4 g4 b2 | eb,e2 g2e2 b,2g,2
E2D2 C4 b3a | g4 e2a2 f4 | c3b, a,2c2 d2b,2
g2 f g a2 b C D3C | e2d2 c2a,2 f4 | e2b,2 f,2a,2 b,2a,2
b3 a g2 f2 e3 d | f2e2 b,4 c2b,2 | d2a,2 e2d2 a,2e,2
e2a2 F3E D2C2 | c4 a4 f4 | a,2c2 f2a2 b,2a,2
b2 g a b3 C D2 F2 | g2e2 f2a2 f2a2 | g,4 d2a,2 b,4
E6 .2 g2 b2 | g3f e2 b,2 e2d2 | e2g2 g,2e,2 c2b,2
E12 | g12 | e,12
""",3)

F=parts("""
% 1. First statements.
.16 | .2e2g3fe2d2c2b,2 | .16
.16 | a,4_2g,2f,2a,2b,2d2 | .16
.2b2D3Cb2a#2g2f2 | e2d2b,2a#,2g,2f,2e,2d,2 | .16
e4_2d2c2e2f2a#2 | c,2e,2f,2b,2a#,2g,2f,2e,2 | .16
b2F2_2EDE2b2C2a2 | d,2b,2d2f2g2e2a2f2 | .16
C2b2C2a2b3ag2f2 | a2g2a2f2g2d2e2d2 | .16
g2b2E3DC2b2a2g2 | e4b,4g2f2e2d2 | .2e2g3fe2d2c2b,2
f4_2g2a2C2D2b2 | c4_2b,2a,2e2d2f2 | a,4_2g,2f,2a,2b,2d2
% 9. The first three notes run through the hands.
g4.2D2C3ba2g2 | b,2e2g3fe2d2c2b,2 | e4c2b,2c2g,2a,2e,2
f2a2b3Cb2f2g2f2 | b,2c2d2e2d2c2b,2a,2 | d,2f,2b,2g,2_2a,2g,2d,2
e2g2C3ba2g2f2e2 | a,2b,2f2e2c2b,2a,2g,2 | c,2e,2a,2g,2a,2e,2d,2e,2
d2e2f2g2a#4b2C2 | f,2g,2a,2b,2c4d2e2 | b,,2e,2d,2g,2f,4d,2c,2
D2C2b2a#2b4_2a#2 | f4 g2c2 f2d2 c4 | b,,2d,2g,2f,2d,2b,,2f,2f,,2
% 14. A bright echo in B.
b2F2.4.8 | d2b2 D3C b2a#2 g2f2 | b,,2d,2b,2a#,2g,2f,2e,2d,2
.8.2b2D3C | e4_2d2c2e2f4 | c,2e,2g,2b,2a#,2g,2f,4
b2a#2g2f2e4_2d2 | b,2c2e2c2a,2g,2f,2g,2 | d,2f,2e,2d,2c,2e,2f,2b,,2
c2e2f3ag3fe2d2 | a,2g,2f,2a,2b,2a,2g,2a,2 | a,,2c,2d,2f,2e,2f,2g,2f,2
% 18. The treble remembers the full opening in C sharp minor.
e2C2E3DC2b2a2g2 | g,2g4b2a2g2f2e2 | c,2e,2c2g,2a,2e,2f,2c,2
f4_2e2d2f2g2b#2 | c2a,2f,2g,2b#,2a#,2g,2d2 | a,,2f,2d,2c,2g,2f,2e,2g,2
C2g2a2f2g4.4 | e2c2d2c2e3dc2b,2 | c,2e,2f,2a,2g,2b,2a,2g,2
.16 | a,2c2g2e2d2c2b,2a,2 | f,2a,2e2c2b,2a,2g,2f,2
.2a2C3ba2g2f2e2 | g,2c2e2g2f2e2d2c2 | e,2a,2a,2e2d2e2b,2g,2
d4_2e2f2a2b2D2 | b,4_2c2d2c2b,2g,2 | g,2b,2g,2g,2f,4g,4
% 24. The subject walks up instead of down. A contrary answer.
E4_4D2C2b2g2 | g4e2g2f2e2f2e2 | e,2b,2g,3a,b,2c2d2e2
a3gf2e2d4.4 | d2c2d2c2b,2a,2g,2a,2 | f4_2g2b,2f,2e,2c,2
.16 | b,2e2c3de2f2g2a2 | g,2c2a,2b,2c2d2e2f2
.2E2C3DE2F2G2A2 | b4_2a2g2b2D2E2 | g4 e2f2 c2d2 b,2c2
B4_2A2G2B2A2G2 | D2b2C2a2b2D2C2b2 | b,2g2a2f2g4a2e2
% 29. The top two voices drop out. No one has to play more loudly.
F2EDE4.8 | a2f2g4.8 | a2b2g2a2g2f2e2d2
.16 | .16 | c2e2g3fe2d2c2b,2
.16 | .6b,2d3cb,2a#,2 | a,4_2g,2f,2a,2b,2d2
.10E2G3F | g,2f,2e,4 _2 b,2 c2d2 | g,2d,2 c,2g,2 c2g2 e2g2
E2D2C2b2a4_2g2 | e2f2 _4 _4 e2d2 | g,2b,2a,2g,2f,2d2c2b,2
f2a2b2D2E2D2C2b2 | d2e2g2b2g2f2e2d2 | b,2c2e2b,2e2b,2c2g,2
d2f2b2a2g2f2e2d2 | g,2a,2b,2c2c2a,2g,2b,2 | b,,2d,2g,2f,2e,2d,2c,2b,,2
e8_8 | g,8_8 | e,8_8
""",4)

def build():
    pre=dict(title='One sweep',meter=(3,4),bpm=77,style='singing',voices=P,
        entries=[(0,2,'The fourth string'),(2,0,'From G sharp'),(42,2,'In C sharp minor'),
                 (54,1,'The inner voice'),(69,0,'From A'),(82,0,'Return')],
        note='The strings sound from low to high. When the sweep returns in C sharp minor, the little finger has a shorter way to climb.',
        listen=15,curves=[(0,72,52),(4,78,60),(9,81,64),(15,76,52),(20,79,61),(23,71,50),
                 (25,76,55),(32,82,66),(36,76,61),(39,69,51),(42,72,47),(48,77,52),(52,81,60),
                 (54,72,50),(58,76,45),(63,78,54),(67,70,44),(70,75,56),(76,82,64),
                 (80,74,54),(81,70,51),(84,78,61),(90,82,64),(97,75,58),(99,71,46),(102,60,41)])
    fug=dict(title='All on one string',meter=(4,4),bpm=83,style='singing',voices=F,
        entries=[(.5,1,'Subject'),(8.5,0,'Answer'),(24.5,2,'Bass'),(32.5,1,'The head'),
            (52.5,1,'B major'),(68.5,0,'C sharp minor'),(84.5,0,'A major'),
            (92.5,2,'Inversion'),(100.5,1,'Inversion'),(104.5,0,'Inversion'),
            (116.5,2,'Alone'),(121.5,1,'Stretto'),(126.5,0,'Stretto')],
        note='The answer starts five beats after the solitary bass. Five beats later the top voice enters. Keep listening to the bass as the others catch up.',
        listen=30,curves=[(0,79,54),(6,82,59),(10,83,56),(16,87,62),(22,84,52),
                (24,78,62),(30,83,61),(36,88,66),(46,86,58),(51,74,47),(53,79,50),(58,81,54),
                (63,85,56),(68,77,57),(74,83,61),(78,80,55),(83,84,51),(88,83,63),(92,77,54),
                (96,80,60),(100,83,61),(106,89,67),(111,84,68),(114,75,53),(116,79,45),
                (122,81,52),(128,86,65),(134,87,67),(137,80,60),(139,71,54),(140,65,44)])
    return pre,fug
