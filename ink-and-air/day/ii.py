"""II. Keep striking the lower neighbour until it catches.

Each bar has one column for each part, treble first. A letter is a
sixteenth unless followed by a length. The key signature applies afresh
to each note. + or - raises or lowers one step chromatically, n removes
the accidental. The upper case starts a further octave up. A comma takes
the note down an octave, an apostrophe lifts it. A dot rests, _ sustains.
"""
import re


def parts(score, octaves, length, signature='eba', unit=1):
    lines = [[] for _ in octaves]
    key = {x.lower(): -1 if x.islower() else 1 for x in signature}
    words = re.compile("([+n-]?)([a-gA-G._])([,']*)([0-9]*)")
    bar = 0
    for row in score.splitlines():
        row = row.partition('%')[0].strip()
        if not row:
            continue
        for col, part, base in zip(row.split('|'), lines, octaves, strict=True):
            time = bar*length
            compact = ''.join(col.split())
            tokens = words.findall(compact)
            assert ''.join(''.join(t) for t in tokens)==compact, col
            for sign,x,octave,digits in tokens:
                n = int(digits or unit)
                if x == '_':
                    t,d,p = part[-1]
                    assert t+d == time/4, col
                    part[-1] = (t,d+n/4,p)
                elif x != '.':
                    alter = key.get(x.lower(),0)
                    alter = dict(n=0).get(sign,alter + (sign=='+') - (sign=='-'))
                    pc = 'c d ef g a b'.index(x.lower()) + alter
                    octv = base + x.isupper() - octave.count(',') + octave.count("'")
                    part.append((time/4,n/4,12*(octv+1)+pc))
                time += n
            assert time == (bar+1)*length,(bar+1,col,time-bar*length,length)
        bar += 1
    return lines


_P = """
% On the last blow the spark jumps to the other hand.
C2nbC DGFE DCnbC | c4 nb,2c2 f2g2
E2DC bCDb g2fg | c2ef g2b2 e4
a2ga bDCb agfd | f4 d2e2 f2b,2
g2fg aCba gfed | e4 f4 g2g,2
e2g2 f2a2 f2g2 | c2nb,c dgfe dcnb,c
c2e2 f2d2 b2g2 | e2dc b,cd b, g,2f,g,
e2f2 g2a2 g2e2 | c2b,d eb,cd edcb,
d2c2 d4 .2d2 | b,2a,2 b,2c2 d2+f2
% Turn towards the dominant. The figure is taken up a fifth higher.
D2CD Eb na g +fgna+f | b2nag c4 d4
g2b2 C2na2 b2na2 | g2+fg naDCb gna+fd
b2nag +fgna+f nag+fg | g2d4 na,2 d4
na2+fg b2g2 C2D2 | +f2 db, g2b2 na2g2
E2DC bnag C na2g+f | c4 d2ne2 +f2d2
g4 _2+f2 g4 | b,2c2 d2d,2 g,2na,b,
% A slower descent under the surface. E flat.
g4 _2f2 e2f2 | efgb a b d e c d b,a,
g2fg a4 _2g2 | b,cd e fgae f d e c
f2gf g2a2 b2C2 | dcb,d efgf gfe c
D2CD E b DC b agf | b,2b2 g2f2 g2b2
g2b2 E2C2 D2b2 | e2de gbag fede
E2DC b2g2 e2gb | g4 e2b,2 c2e2
C2b a gafe ne2fg | a,4 c2d2 c4
a2gf ne2c2 f2a2 | f2nef gfne c d b,c f
% Down to F minor. Two more attempts to light the first bar.
C2ba bDCb agfe | a2f2 g2e2 f2c2
d2ef g2 f2 ne2dc | b,4 e2d2 c2nc2
f2nef gCba gfnef | a,4 e2f2 b,2c2
a2gf efg e c2b,c | f4 g2c2 a,4
d2cd efga bDCb | b,4 c2e2 g2e2
C2ED Cb a g f2ef | a2b2 a2c2 d2c2
g2fe dcnb,c d2ef | b,2c2 f,2d,2 g,4
e2dc g2G2 _2F2 | c2de efgb CDEF
% The two hands fall past each other and are left a single octave apart.
E2DC nbCDE FGAB | G2F2 D2g2 a2b2
C'4 .4 .2d2 | e2fg abCD E2b2
e2fg afed cgfe | g4 f2g2 c2e2
d2ef geab nb2nag | f4 e2f2 g2g,2
% Sixteenth notes give way to the fugue's first three blows.
C2nbC G4 _2F2 | e2df g2e2 nb2d2
E2DC nb2na2 g2fg | c4 g2f2 e2b,2
C2nbC DGFE DCnbC | e2g,2 nb,2c2 f,2g,2
E2DC b2a2 g2fe | c2d2 e2f2 g2a2
d2gf edcb, c2d2 | b4 g2a2 e2f2
e2d2 c8 | g2g,2 c8
"""

_F = """
% C minor. In the answer the leap to the fifth becomes a fourth.
.16 | c nb, c4 g3 f1 e d | .16
.16 | e c a g f e d4 | .16
g +f g4 C3 b1 na g | e d b,4 na, g, +f, ne, | .16
b g E D C b na4 | d, b, g4 na g +f4 | .16
b2 na1g1 na b C D E4 | g d +f d ne +f g4 | .16
D2 C1b1 C a g f e d | b g a f e d c nb, | .16
% The bass states the subject in its own register.
e d e4 E3 D1 C nb | g,4 c4 b,4 g f | c nb, c4 g3 f1 e d
C g a b a g f4 | e4 c b, c4 nb,4 | e c a g f e d4
% A chain of falling fourths takes off from the last pair of notes.
g3 a1 g f e d e g | e4 d nb, c4 b,4 | c4 g4 a4 e4
f3 g1 f e d c d f | d4 c a, b,4 f,4 | b,4 f4 g4 b,4
e3 f1 e d c b, c e | c4 b, g, a,4 g,4 | c4 e4 f4 c4
d e f a g f f4 | .4 b, c e4 d4 | b, c d f e f b,4
% A major-mode entrance in E flat. Two live lines are enough.
g4 _ C D4 b a | e d e4 b3 a1 g f | g,4 .4 .8
b2 a1g1 E D C b a4 | g e C b a g f4 | .16
g4 _ f a g f e | d4 b,4 .8 | b, a, b,4 f3 e1 d c
f2 g1f1 g4 _ f e4 | .16 | d b, g f e d c4
% Twice the same arch, the second one suddenly turned towards F minor.
e f g e a g f e | c4 d b, c4 d c | a,4 g,4 f,4 b, e,
d4 _ c b,4 .4 | b,4 a, f, g,4 c4 | b,4 f, a, g,4 e,4
f g a f b a g f | d4 e c d4 e d | b,4 a,4 g,4 c f,
e4 _ d c4 d ne | c4 b, g, a,4 g,4 | c4 g, b, f,4 b, c
% Inversion. The lower neighbour is now a semitone above.
f -g f4 c3 d1 e f | c2 .2 a,4 .8 | a,2 .2 f,4 .8
e g b, c d e f4 | .16 | c e g, a, b, c d4
a4 _ g b a g e | c -d c4 g,3 a,1 b, c | f,4 .4 .8
g f b a g a b4 | b, d g, a, b, c d4 | .8 e, a, g,4
% The answer turns back on itself.
g2 f1e1 f g a b C4 | c4 b, e e d c f | c4 d c c g, a,4
b2 a1g1 a b C D E4 | d4 f g a b g4 | g,4 f, b, f b, c4
C2 b1a1 b C D E F4 | f4 f g f g b,4 | f4 d e d c d4
D C b a g f e d | f e d c b, a, g, f, | b, c d f g d c d
% The old melody in the low voice, then its head a bar behind.
e d e4 E3 D1 C nb | g,4 c4 b,4 g f | c nb, c4 g3 f1 e d
g f e g C b g f | c nb, c4 g3 f1 e d | e d c e c e e b,
g4 C b a g f4 | e c a g f e d4 | e4 .4 .8
C nb C4 G3 F1 E D | e4 _ f e4 c d | .16
E C A G F E D4 | g e c e d c nb,4 | .16
E D C b a g f e | g4 _ f d e c4 | c4 e4 f c a, c
% The dominant outlives the rush. An interrupted cadence.
d3 e1 f g a g f4 | nb,4 d4 _ c nb,4 | g,8 _8
_ e d g f e f4 | c4 nb, c d c nb,4 | _16
e2 .2 .4 .8 | c nb, c4 g3 f1 e d | a,2 .2 .4 .8
.4 C4 b4 g4 | e c a g f e d4 | .4 f c d e b,4
a g f e d e f d | c4 c4 nb, c d nb, | f, e, f, c g,4 _4
ne16 | c16 | c16
"""


def build():
    pre = dict(title='Flint', meter=(3,4), bpm=98, style='running',
        voices=parts(_P,[4,3],12,'eba'),
        entries=[(0,0,'The spark'),(12,1,'In the left hand'),(27,1,'G minor'),
                 (54,1,'E flat'),(72,0,'F minor'),(102,0,'Three blows'),(108,0,'Return')],
        listen=35,
        note='The right hand flings the opening three notes up to a high G and holds on. These are the first four notes of the fugue.',
        curves=[(0,96,59),(6,102,65),(11,97,55),(12,99,58),(20,103,66),(25,100,58),
                (29,102,64),(38,97,59),(41,91,53),(42,97,49),(49,101,58),(54,103,61),
                (59,99,52),(64,98,55),(69,95,58),(72,102,64),(79,104,68),(87,97,52),
                (90,100,57),(95,91,49),(96,98,58),(101,104,66),(102,93,62),
                (106,88,52),(108,99,67),(113,96,61),(116,88,58),(117,78,50)])
    fug = dict(title='The returning stroke',meter=(4,4),bpm=82,style='grave',
        voices=parts(_F,[4,4,3],16,'eba',2),listen=29,
        entries=[(0,1,'Subject'),(8,0,'Tonal answer'),(24,2,'Bass'),(48,1,'E flat'),
                 (56,2,'B flat'),(80,0,'Inversion'),(88,1,'Inversion in C'),
                 (112,2,'Return'),(116,1,'An echo'),(124,0,'Soprano'),(144,1,'Alone')],
        note='The opening three notes pass from the bass to the middle voice. The second voice starts before the first has finished.',
        curves=[(0,81,58),(6,84,59),(11,81,55),(18,86,60),(23,79,55),
                (24,80,61),(31,82,64),(40,85,62),(47,79,52),(48,83,53),
                (55,85,59),(62,81,58),(70,86,64),(77,84,62),(80,76,51),
                (84,79,53),(91,82,58),(95,79,54),(96,83,58),(104,87,65),(111,81,61),
                (112,80,61),(116,83,65),(124,85,70),(131,81,65),(137,81,61),
                (142,73,55),(144,76,45),(149,79,54),(153,76,56),(156,65,50)])
    return pre,fug
