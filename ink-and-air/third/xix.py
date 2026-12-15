"""XIX. Two dances for the fingers.

The bourrée cell E–A–B–C♯–B–A–G♯ passes through the pair. In the first
piece a hand catches the other at the instant it gives up its run. In the
second a subject in triple time finds a second dance in the bass beneath it.

All letters are read in the signature of A. Lower case is the octave
beginning at middle C, capitals the next octave. A comma lowers the note.
Numbers measure sixteenths in the prelude and eighths in the fugue.
"""
import re


def _chordless(part, count, unit):
    events = []
    for i, line in enumerate(part):
        start = 0
        for t in line.split():
            n, accident, octaves, length = re.fullmatch(r'([a-gA-G-])([n#b]?)(,*)(\d*)', t).groups()
            length = int(length or 1)
            if n != '-':
                delta = {'n':0,'#':1,'b':-1,'':int(n.lower() in 'cfg')}[accident]
                pitch = 60 + 'c d ef g a b'.index(n.lower()) + delta + 12*(int(n.isupper())-len(octaves))
                events.append(((count*i+start)*unit, length*unit, pitch))
            start += length
        assert start == count, (i+1, line, start)
    return events


def _voices(table, count, unit):
    columns = [row.split('|') for row in table.strip().splitlines() if row.strip() and not row.strip().startswith(';')]
    return [_chordless(col, count, unit) for col in zip(*columns, strict=True)]

def prelude():
    return dict(
        title='Two at the latch', meter=(2,4), bpm=84, style='running',
        voices=_voices("""
; 1 – The right hand invites
e a b C b a g e | -8
c2 -2 g2 b2 | e, a, b, c b, a, g, e,
a C b a D C b a | a,2 g,2 f,2 g,2
g a b g e2 -2 | e,2 b,,2 c, b,, c, d,
-2 a2 b2 a2 | e, g, f, e, d, e, f, d,
g e g b E b g e | e,2 -2 g,2 -2
C a C E A E C a | a,2 -2 c2 -2
f2 D2 -2 b2 | d, f, b, d f d b, f,
; 9 – A different foot
C D E C b C D b | a,2 c2 g,2 b,2
a b C a g a b g | f,2 a,2 e,2 g,2
f g a f d# f g d# | d#,2 f,2 b,,2 -2
e b g e f e d# f | g,2 e,2 a,2 b,2
e2 -2 b, e f g | e, g, a, b, e,2 -2
f e d# b, c e a g | d#,2 -2 a,,2 -2
f g a f b d# f e | d#,2 f,2 g,2 a,2
d# f b a g2 -2 | b,2 d#,2 e, b,, c, d#,
; 17 – The shadow climbs
b,2 -2 f2 a2 | e, g, f, e, d#, e, f, d#,
g b a g f g a f | e,2 c,2 d,2 -2
a d f g a g f e | f,2 d,2 c,2 d,2
g b D C b a g f | e,2 b,2 g,2 b,2
e2 -2 C2 a2 | c b, a, g, a, b, c d
g a b g e# g a e# | e#,2 g,2 c,2 -2
f a g f e# f g e# | d,2 e#,2 c,2 -2
f2 -2 a f c a, | f,, a,, b,, c, f,2 -2
; 25 – Cross in the middle
b, d f e d c b, d | d,2 -2 gn,,2 -2
gn2 -2 f a D C | e, gn, b, a, d,2 -2
b a gn b e2 -2 | gn,2 -2 c, e, gn, b,
a c e d c b, a, gn, | a,2 -2 f,,2 -2
f, a, d c b, d gn f | d,2 -2 gn,,2 -2
e f gn e a gn f e | c,2 e,2 c,2 a,,2
f2 d2 f2 g2 | d, f, b, c d c b, e,
a2 -2 e a b C | a,, c, d, e, a,2 -2
; 33 – Return
b a g e C E D C | e,2 g,2 a,2 f,2
D C b a g f e d | f,2 d,2 e,2 g,2
c2 -2 C a f d | a, g, a, b, a,2 -2
b g e c a f d b, | g,2 -2 f,2 -2
g e c a, f d b, g, | e,2 -2 d,2 -2
e2 -2 d2 -2 | c, e, a, g, b,, d, f, e,
c2 -2 e a b C | a,, c, b,, a,, a,2 -2
b a g e a2 C2 | g,2 e,2 f, d, a, f,
b3 a g2 b2 | d, e, d, f, e, f, g, e,
a8 | a,,8
""",8,.25),
        entries=[(0,0,'The invitation'),(2,1,'Reply'),(25,0,'In E'),(63,0,'Across the bar'),(77,0,'Last call')],
        note='A leap up from E to A opens the door. The other hand pushes it back. Listen for that same leap as the first voice of the fugue.',
        curves=[(0,82,60),(5,85,57),(13,86,65),(15,84,57),(20,87,63),
                (24,80,56),(26,83,52),(30,85,61),(32,82,55),(38,84,61),
                (44,81,66),(46,77,61),(48,82,53),(54,84,58),(60,83,64),
                (62,80,61),(64,86,63),(68,84,59),(72,81,58),(76,79,50),
                (78,83,59),(80,79,64),(81,73,62),(82,68,59)])


def fugue():
    # The bass joins the steps across the two written bar lines in 37–40.
    voices = _voices("""
; 1 – The tune, then the answer in E
-6 | e2 a2 b C | -6
-6 | b a g e f g | -6
-6 | a2 D2 C b | -6
-6 | C3 b a e | -6
a2 E2 F G | c b, c e d# b, | -6
F E D# b C D# | d# c b,2 a, b, | -6
E2 A2 G F | c e f a b a | -6
G3 F E2 | b a g a g2 | -6
; 9 – Echo of the answer, falling in thirds
F E D# C b a | a2 -2 g - | -6
E D C b a g | g2 -2 f - | -6
b C D C b a | e2 -2 d2 | -6
C b a g f a | a,2 c2 d f | -6
; 13 – Full statement below
b2 C2 D C | g2 a2 f e | e,2 a,2 b, c
D C b2 D b | f c e2 a g | b, a, g, e, f, g,
C E D2 E D | e2 f2 a f | a,2 d2 c b,
a b C D C2 | e2 g2 a2 | c3 b, a,2
; 17 – The dancers lose a beat
E3 D C b | -2 a3 - | a,2 c2 a,2
C3 b a g | -2 f3 - | f,2 a,2 f,2
a3 g f e | -2 d3 - | d,2 f,2 d,2
g f e d c b, | -6 | e, g, c b, a, g,
; 21 – In the relative minor
c2 f2 g a | -6 | a, g, f,2 b, c
g f e# c d e# | -6 | b, a, c,2 b,, c,
f2 b2 a g | -6 | a,2 d2 c b,
a3 g f2 | -6 | c b, c2 f,2
; 25 – The bass turns from F♯ minor to D
-2 a2 gn f | -6 | a,,2 d,2 e, f,
gn a e f gn a | -6 | e, d, c, a,, b,, c,
f a b C D b | d2 b,2 a, gn, | d,2 gn,2 f, e,
a gn a2 f2 | d3 c d2 | f,3 e, d,2
; 29 – A second shade of the minor
f2 b2 C D | d2 f2 e a | b,,2 d,2 e, f,
C b a# f g a# | -6 | e, d, f,2 e, f,
b2 E2 D C | -6 | gn,2 e,2 b, a#,
D C b a# b2 | -6 | b, a#, g, f, b,,2
; 33 – The last two bars pass to the upper hand
-6 | f2 b2 C D | d,2 gn,2 a, b,
-6 | C b a f gn a | a, gn, f, d, e, f,
b2 E2 D C | d2 gn2 f e | gn,2 e,2 b, c
D C b a g f | f e d c b, a, | b,2 b,2 e, f,
; 37 – Three long steps
e2 a2 b C | -6 | c,4 d,2
b a g e f g | -6 | d,2 e,4
a2 D2 C b | -6 | f,4 a,2
C3 b a2 | -6 | a,2 c,2 f,2
; 41 – A cadence denied
b a g f e d | -6 | g,2 e,2 g,2
c2 -2 e f | -6 | a, g, f, e, c, d,
g f e d c b, | -6 | b,, d, c, b,, a,, g,,
c2 -2 b a | -6 | a,, c, b,, a,, g,, a,,
; 45 – The first trio returns, bass an octave down
E D C E D C | g2 a2 f e | e,,2 a,,2 b,, c,
D C b g C b | f c e2 a g | b,, a,, g,, e,, f,, g,,
a b D F E D | e2 f2 a f | a,,2 d,2 c, b,,
C2 E D C2 | e2 g2 a2 | c,3 b,, a,,2
; 49 – Half the time
-6 | e a b C b a | c,2 d,2 e,2
-6 | g e f g a g | e,2 d,2 c,2
e a b C b a | c2 d2 e2 | -6
g e f g a b | b, c d2 c2 | -6
; 53 – Cadence
C3 b a2 | e2 f2 e2 | a,,3 b,, c,2
D3 C b2 | f4 d2 | b,,3 c, d,2
C E D C b a | e2 f2 d2 | a,,2 d,4
g f g b a2 | b,4 c2 | e,4 a,,2
""",6,.5)
    bass = voices[2]
    for bar in (38, 40):
        i = next(i for i,n in enumerate(bass) if n[0]==3*(bar-1))
        t, d, p = bass[i-1]
        assert bass[i] == (t+d, 1, p)
        bass[i-1:i+1] = [(t,d+1,p)]
    return dict(
        title='Three steps for two', meter=(3,4), bpm=93, style='dance', voices=voices,
        entries=[(0,1,'The invitation'),(12,0,'Answer'),(36,2,'Bass'),
                 (60,0,'F♯ minor'),(72,2,'D major'),(84,0,'B minor'),
                 (96,1,'The echo'),(102,0,'The second half'),(108,0,'Three against two'),
                 (132,2,'The bass below'),(144,1,'In half the time'),(150,0,'Reply')],
        note='Count three beats with the right hand. When the tune returns in A the left hand takes only three great strides in the space of six beats. At the last turn the melody slips into double time.',
        curves=[(0,91,60),(8,94,62),(11,92,56),(16,94,64),(23,89,60),(27,94,62),
                (35,91,57),(38,93,64),(46,89,61),(50,92,55),(57,94,60),(60,90,55),
                (68,93,63),(71,86,55),(74,92,59),(82,89,64),(85,94,63),(92,92,60),
                (95,87,57),(98,92,53),(105,97,65),(108,94,62),(116,95,66),
                (120,92,63),(126,95,58),(131,87,52),(133,94,62),(141,96,65),
                (144,93,58),(150,96,59),(156,94,66),(161,90,64),(164,86,65),(167,72,61)])


def build():
    return prelude(), fugue()
