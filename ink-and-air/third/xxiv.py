"""XXIV. The sixth step of the descending bass is where the music turns.

The prelude's chromatic descent and the fugue's leap are two different
things to remember. At the end they can be heard in the same breath.
Every column below is a part, written in eighths. The key supplies C♯ and
F♯, and n cancels a sharp. Lowercase c belongs to the octave below
middle C. A comma lowers a note and an apostrophe raises it. The = sign
carries a note through a bar line. A slash counts sixteenths instead.
"""
import re

def _read(lines,m):
    notes=[[],[],[]]
    t=0
    for line in lines.splitlines():
        line=line.partition('%')[0].strip()
        if not line: continue
        cols=line.split('|')
        assert len(cols)==3,line
        for phrase,voice in zip(cols,notes):
            now=t
            for word in phrase.split() if phrase.strip() else ['r'+str(m)]:
                x,acc,octave,short,count=re.fullmatch("([a-gA-Gr=])([#bn]?)([',]?)(/?)([0-9]*)",word).groups()
                d=int(count or 1)/ (4 if short else 2)
                if x=='=':
                    a,b,p=voice[-1]
                    assert abs(a+b-now)<.0001,(line,word)
                    voice[-1]=(a,b+d,p)
                elif x!='r':
                    n=ord(x.upper())-65
                    pitch=(9,11,0,2,4,5,7)[n]+(60 if x.isupper() else 48)
                    pitch+=dict(n=0,b=-1).get(acc,1 if acc=='#' or x.upper() in 'CF' else 0)
                    pitch+=12*((octave=="'")-(octave==','))
                    voice.append((now,d,pitch))
                now+=d
            if now!=t+m/2:raise ValueError((t/(m/2)+1,phrase,(now-t)*2))
        t+=m/2
    return notes

F="""
% 1. A leap. Its upper neighbour returns as a long suspension.
                       |r2 b2 F3 G           |
                       |F E D2 C b G2        |
                       |= F E D C b a#2      |
r2 F2 B C' D'2         |b2 D C D E F2        |
C' B A2 G# F D'2       |E#2 F2 E D b2       |
= C' B A G# F E#2      |a2 g# f b a g# C     |
F2 C'3 B A G#         |a g# a f b2 C E      |
A2 D'3 C' B A#        |D C b a E2 F2        |
B2 r2 A G A B         |D C D E F3 E       |r2 b,2 f3 g
A G F A A# B B2       |C2 D2 E F G E       |f e d2 c b, g2
 = A G F E D C2        |b C C b a# b f2       |= f e d c b, a#,2
% 12. The little three-note turn goes up as far as D.
D2 F E D2 G F         |f a b3 a b D       |b,2 d2 g,2 b,2
E2 B A G2 F E         |b C D2 C b C2        |e2 g2 a2 a,2
F2 A G G F E2         |D C D2 b a g2        |d2 f2 e2 a,2
F G A F B A G2        |f a D3 b C2         |d e f d g f e a,
% 16. The first entrance in the major. The upper hand lets go.
F2 r6                 |r2 D2 A3 B           |d2 f e d c d g
                       |A G F2 E D B2        |d c d f g f g f
                       |= A G F E D C2       |e2 b,2 c d a,2
% 19. The upper voice carries a little sequence to E minor.
r2 D'3 Cn' B A        |D2 F2 A2 G F         |d2 d2 f2 g a
B2 E'3 D' Cn' B       |G2 G2 B2 A G         |g2 e2 g2 a b
Cn'2 B2 E' D#' B A      |E F G E F2 D#2           |a2 g2 b2 b,2
% 22. Turn the leap downwards. The second descent is now an ascent.
r2 E'2 B3 A           |G2 G F E F G F       |e2 g a g f e d#
B Cn' D'2 E' F' A2    |F G B2 A G F E       |d# e b,2 cn d f a
= B Cn' D' E' F' D#'2 |F G A2 G2 F2         |f e a, b, cn d b,2
E'2 C' B A2 D2        |G3 F D2 f2            |e2 a,2 d2 b,2
E2 A G# F2 G#2        |C2 C b a b b2        |a,2 c2 d2 e#2
F2 r F C'3 D'         |C b a g# a b C2     |f2 e#2 f2 a f
C' B A2 G# F D'2      |E#2 F2 E D a2        |c2 f2 c d f2
= C' B A G# F E#2     |a2 g# a b a C2       |f e# e2 c2 c2
% 30. A pause of one beat. The prelude's bass comes to life.
F2 r6                 |a2 r2 b2 F2          |f,2 r2 b,4
C'2 r2 F2 A2          |= G F E D2 C b       |a#,4 a,4
B2 E'2 B2 E2          |G#3 F E D C b        |g#,4 g,4
C2 D2 E2 C2           |a#2 b2 g2 f2        |f,4 e, g, a#,2
% 34. The treble takes its cue from the change of direction in the bass.
D2 D' C' D' E' F' E'  |b C D E F G A E     |b,2 b,2 f3 g
A G F A A# B B2       |C2 D2 E F G E        |f e d2 c b, g2
=2 F'3 G' F' E'       |G E A2 B2 C'2        |e2 d c b,2 a#,2
D'2 C' B G'3 F'       |F2 E D B A G A       |b, d a, d e2 e d
E' D' C' B A#2 B2     |G F E F C E D C      |c d e d c f b, a,
B A G F E2 D C        |D2 b2 C b g a       |g,2 e2 a,2 b, a,
D2 C2 F G E2          |b2 a#2 a#2 C2        |f,8
D2 B3 A G F           |b2 F E D C b2        |b,2 d2 b,2 e d
G F E G F2 E C        |b2 C2 a#2 C a#      |e2 c2 f2 f,2
D#8                   |b8                   |b,8
"""

P="""
% 1. A semitone to a bar.
r2 F3 G           |f a b C D b        |b,6
F E C2 F E        |C2 f g a# C       |a#,6
F3 G A F          |D C a b C D       |a,6
B2 r B E' D'      |E2 E F G# F       |g#,6
B A G2 E2         |G F E D C b       |g,6
C2 D2 C2          |a#2 b2 a#2        |f,6
% 7. The bass starts again, this time refusing to go down.
D2 r b F2         |b a f2 D C        |b,2 d2 b,2
= E A3 G          |a b C2 a b        |c2 a,2 c2
= F B3 A          |b C D2 b C        |d2 b,2 d2
= G A B C' B      |C D E2 A G        |e2 c2 e2
A2 B A G E        |D C b2 C2         |f2 g2 a2
F3 G A B          |a b a2 D2         |d6
% 13. D major, then the wind changes.
C' D' E' D' C' B   |E2 C2 E D         |a,2 c2 a,2
A2 F2 D'2         |D C D2 F E        |d e f d b,2
C' B A2 G#2       |E D C2 b2         |a, g#, f,2 e#,2
F4 r2             |a g# a b C E      |f,4 f, a#,
B C' D' C' B A    |D3 E F D          |b,2 f e d2
G A B D' C' B     |b2 G F E D        |e f g a a, b,
% 19. The same six steps in half the time.
B/ A/ G F E D C    |D2 b C f2       |b,3 a#,3
F3 A G# F         |D C a b E D       |a,3 g#,3
B3 G F E          |D C b a# C a#     |g,3 f,3
D b F3 G          |f2 D C D E        |b,2 d2 b,2
F E D C b a#      |D C b a# f2       |d e f2 f,2
b6                |d6                |b,6
"""

def build():
    p=dict(title='Six steps',meter=(3,4),bpm=52,style='singing',
           voices=_read(P,6),entries=[(0,2,'Descent'),(54,2,'Descent in half the time'),(63.5,0,'The leap')],
           note='The bass sinks one semitone with each bar. When it begins again, the steps take half as long.',
           curves=[(0,49,51),(6,51,53),(12,50,51),(17,46,45),(18,52,48),(26,56,57),(31,54,60),(35,49,53),
                   (36,53,57),(44,48,49),(47,46,42),(48,54,56),(54,55,62),(60,53,55),(63,48,47),
                   (66,46,46),(68,42,40),(69,41,41)])
    f=dict(title='What remains',meter=(4,4),bpm=67,style='grave',
           voices=_read(F,8),entries=[(1,1,'Subject'),(13,0,'Answer'),(33,2,'Bass'),(61,1,'D major'),
                 (85,0,'Inversion'),(105.5,0,'F sharp minor'),(118,1,'Against the descent'),
                 (133,2,'Stretto'),(139,0,'Stretto')],
           note='After the three voices break off, the first player tries again. Listen for the six slow bass notes of the prelude beneath the leap.',
           curves=[(0,61,49),(6,64,54),(13,65,53),(22,68,58),(30,65,54),(33,64,57),(41,69,61),(51,70,60),
               (57,68,63),(60,64,55),(66,66,53),(71,65,51),(76,67,57),(84,68,63),(91,70,66),(97,67,60),
               (105,65,55),(113,62,51),(116,55,43),(118,60,42),(125,63,53),(132,68,60),(140,71,69),
               (144,69,72),(151,65,62),(156,62,54),(160,62,52),(165,58,45),(167,50,42),(168,49,44)])
    for s in [p,f]:
        for t,i,mark in s['entries']:
            assert any(start==t for start,_,_ in s['voices'][i]),(mark,t,i)
    return p,f
