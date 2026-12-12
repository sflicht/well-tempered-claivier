"""X. Two sixes. A little running dance gives its first six notes to
the gigue. In the gigue they turn out to be the middle of the subject.
They once belonged to a lute.

The letters are read in E minor. # sharpens and n cancels. Durations
count sixteenths. The left hand reads an octave below the right.
"""
from pen import copy
import re

def duet(s,beats):
    def inflect(m):
        step,acc=m.groups()
        if acc=='n':return step
        return step+'+'*(int(step.lower()=='f')+int(bool(acc)))
    return copy(re.sub(r'([abcdefgABCDEFG])([n#]?)',inflect,s),
                [4,3],beats,[1,1])

P=duet("""
% 1. The long fall, now in a single bar.
G F E D C b | .6
a2 C b a g | f g a e f e
f2 a b a g | d2 a,2 c2
D#3 E F D# | b,2 d# b, a, b,
E2 b a g f | g,2 .2 e2
g2 E D C b | e g e g a g
C2 g f e d | c2 .2 a,2
e2 C b a g | c e c e f e
% 9. The short step underneath.
a2 f e d c | f2 .2 b,2
d2 b a g f | b, d b, d e d
g b a g f e | e2 c2 a,2
d f e d c b, | b,2 g,2 e,2
c3 d e f | a,2 f,2 g,2
g d e f g a | b,2 c2 b,2
b2 a g f2 | g,2 c2 d2
g4 .2 | g f e d c b,
% 17. The hands have changed places.
e4 c2 | c2 a, g, e, a,
d4 c2 | f,2 b, g, a, e,
b,3 c d b, | g,2 b, a, f, g,
g4 .2 | b,2 g e d b,
.2 E D C b | c2 c b, a, g,
a2 .2 f2 | f, a, b, c d b,
g2 b a g f | e2 g2 b,2
e g f e d c | c2 a,2 d2
% 25. One sharp leads on to another.
b,2 g f e d | g,4 .2
c e d c b, a, | a,2 b,2 d2
b,2 g f e d | g,2 b,2 e,2
c#3 d e f | a,2 e2 a,2
f4 .2 | d2 e d c# b,
e2 d c# b, a#, | c#2 a#,2 f,2
b,2 f e d c# | b,,2 d,2 f,2
d2 b a# b C# | b,3 c# d e
D C# b a# g# f | f4 e2
e2 g f e d | c#2 b,2 f,2
c#4 _2 | f, c# d c# b, a#,
b,4 .2 | b,2 d c# b, a#,
% 37. A chain of pairs and an unexpected rest.
.2 g2 a2 | b, d c b, f, d,
b2 .2 G2 | g, b, a, g, f, e,
C b a g f a | a,2 c2 d2
D C b a g b | b,2 d2 e2
E D C b a D | c2 e2 f2
F E D C b D | d2 f2 g2
G4 _2 | e2 g f e d#
.2 G F E D | e f e d c b,
% 45. A complete fall at the top and then an answer below.
C b a g f e | a,2 f,2 a,2
d# f a g f e | b,2 f2 b,2
d#2 b a g f | b,2 c2 b,2
g f e d c b, | e2 .2 e2
a, c d e f g | a,2 .2 d2
a4 _2 | f g f e f d#
g3 a f2 | e b, c2 b,2
e6 | e,6
""",1.5)

F=duet("""
% 1. One long upstroke and a quick return.
e3fgab4a2 | .12
gfedcb,e3fge | .12
d#2b,2d#2.6 | .6b,3c#de
d2f2g2f2d4 | f4e2dc#b,a,g,f,
d3efdc#2d2c#2 | b,3c#db,a#,2f,2a#,2
db,c#defg2fedc# | b,2e2c#2e2.2f,2
% 7. A running catch.
b,2dcb,a,g,2b,a,g,f, | g,4.2e,4.2
e,2.4c2efed | c2edcb,a,4.2
b,2gfedc2edcb, | g,2b,2g,2e,2g,2e,2
a,db,a,g,f,g,4b,2 | f,2g,2a,2b,2c2b,2
% 11. The right hand takes the subject in G.
g3abCD4C2 | g,2b,2d2g2f2a2
bagfedg3abg | g2b,2g2e2c2e2
f2d2f2g2b2D2 | d2b,2d2g,3a,b,c
F2D2A2G2E2F2 | d4c2b,a,g,f,e,d,
b2g2d2a,3b,df | g,3a,b,g,f,2d,2f,2
a2C2b2agfedc | d,2e,2g,2f,2a,2b,2
% 17. The dance turns towards the bright side.
b,dgfedc2a2b2 | g,3a,cg,a,2f,2g,2
a2f2e2d2.4 | f,2a,2a,,2d,2a,g,f,e,
.6D3C#EG | d,f,e,d,c#,b,,d,2f,2e,2
A4G2FEDC#Da | d,2f,2b,2d2b,2f,2
D3EFDC#2a2C#2 | f2g2b,2a,2c#2e2
D4.2.6 | defgabCbagfe
% 23. A small echo in the other hand.
.2gabgCbagfa | d2e2g2a2f2d2
DCbagbEDCbgb | b,2g,2b,2c2e2b,2
F2E2D2C2a2b2 | d2 c2b,2 a,2 f,2g,2
g2f2e2d#6 | e,2a,2g,2b,a,g,f,e,f,
% 27. The subject turns over in A minor.
e4.2.6 | e,2g,2d2c2b,2a,2
E3DCba4b2 | c2g,2e,2a,2c2d2
CDEFnGAE3DCE | a,2c2d2c2g,2a,2
Fn2A2Fn2E2.4 | d2fn2d2a3gfne
.2abCba2C2a2 | d4e2fngabCD
fn3efned2f4 | a3gfnab2d2b,2
e2CbCgf2.4 | c4e2dcb,a,g,a,
e2.4.2e2d2 | c2a,g,f,e,a,2c2g,2
% 35. Two moulds for the same descent.
c2a2g2f2d2e2 | a,3b,ca,d,2f,2g,2
d#2fed#eb,4.2 | b,2a,2f,2g,2d,2e,2
.2efgab2a2D2 | c,3d,e,f,g,4f,2
C2b2a2gfecdb, | e,d,c,b,,c,g,,c,2e,2g,2
a,2d2f2e3fga | f,2b,2f,2g,4f,2
b2g2f4d#2b,2 | e,2g,2a,2b,2f,2d#,2
% 41. The hands exchange the running catch an octave apart.
e4.2g4.2 | e,2g,f,e,d,c,2e,d,c,b,,
a2cb,a,g,f,4e,2 | a,,2.2d,2f,2d,b,,c,g,,
b,4.2e2d2f2 | g,2edcb,c2b,da,b,
g4f2d2g2a2 | e,g,f,e,d,c,b,,4a,,2
% 45. A last race, a head start of three dotted beats.
.6.2e2d#2 | b,,2b,a,g,f,e,2g,2b,,2
e2.4.6 | e,3f,g,a,b,4a,2
b,2c2d2g3abC | g,f,e,d,c,b,,e,3f,g,e,
D4C2bagfed | g,,2b,,2a,,2e,2g,2b,2
g3abgf2d2f2 | e2c2b,2a,2b,2d2
e2gfedc2edcb, | g,2b,2c2a,2g,2e,2
% 51. The bass asks the question one last time.
a,2g,2f,2g,4f,2 | a,2b,2a,2b,2e,2d#,2
g,2ed#efg4a2 | e,3f,g,a,b,4a,2
b2g4CDCbag | g,f,e,d,c,b,,e,3f,g,e,
f3ed#c#b,2e2f2 | d#,2b,,2d#,2e,2g,2a,2
e3fged#2f2d#2 | c2a,2c2b,4b,,2
e12 | e,12
""",3)

def build():
    pre=dict(title='The loose thread',meter=(3,8),bpm=66,style='running',voices=P,
        entries=[(0,0,'The fall'),(22.5,1,'The fall below'),(30.5,0,'The clipped fall'),
                (46.5,0,'Towards B minor'),(57,0,'The rising sequence'),(65,0,'Over the bar')],
        note='The right hand needs one bar to fall from G to B. The left hand steals all six notes in the very bar where the tune seems ready to stop.',
        listen=16,curves=[(0,63,59),(4,67,57),(8,69,62),(13,71,66),(18,65,58),(22,59,50),
            (23,65,54),(27,66,52),(31,71,63),(36,67,56),(40,64,53),(44,68,59),(49,70,64),(51,62,57),
            (53,59,47),(55,61,50),(57,67,58),(61,70,64),(63,64,66),(64,57,50),(65,65,55),(70,71,63),
            (73,66,58),(75,59,51),(76.5,51,45)])
    fug=dict(title='The running knot',meter=(6,8),bpm=93,style='dance',voices=F,
        entries=[(0,0,'Subject'),(7.5,1,'Answer'),(18,0,'The catch'),(30,0,'G major'),
                (37.5,1,'Echo'),(55.5,0,'D major'),(81,0,'Inversion'),(88.5,1,'Inversion'),
                (108,1,'From C'),(120,1,'The catch below'),(135,1,'Home'),
                (139.5,0,'Stretto'),(153,1,'Last word')],
        note='The six notes from the prelude lie inside the tune. In the middle of the gigue they go uphill, first in the right hand and then in the left.',
        listen=28,curves=[(0,88,56),(4,94,63),(7,89,54),(11,93,58),(17,96,62),(21,97,64),
            (27,90,52),(30,91,56),(36,95,61),(41,98,66),(47,94,59),(52,86,50),(56,92,53),
            (62,97,63),(65,90,56),(68,94,59),(73,99,69),(77,86,53),(80,79,43),
            (81,88,51),(87,91,56),(90,92,59),(97,96,61),(103,92,57),(107,88,47),
            (111,94,53),(116,97,61),(120,90,57),(125,97,64),(130,99,67),(134,85,53),
            (136,89,50),(141,96,59),(145,99,65),(150,94,56),(154,93,58),(159,97,64),
            (162,88,58),(164,76,52),(165,67,49)])
    return pre,fug
