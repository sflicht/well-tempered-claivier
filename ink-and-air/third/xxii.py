"""XXII. The weight of a second.

The ninth over the dominant, carried over the bar, resolves to an octave.
The two penultimate bars have the same opening, but in the fugue there
is time for the leading note to come home in the major.
The little letter notation is in B-flat minor. Lowercase c is middle C,
uppercase C the octave below, h, i, j, k, l restore A, E, G, D, B.
Durations count sixteenths. One token without a number is a quarter.
"""
import re

def read(rows,beats):
    voices=[[] for _ in rows[0].split('|')]
    for m,row in enumerate(rows):
        parts=row.split('|')
        assert len(parts)==len(voices)
        for v,part in enumerate(parts):
            t=m*beats*4
            for token in part.split():
                shift,n,d,tie=re.fullmatch(r'([+-]?)([A-La-lr])(\d*)(~?)',token).groups()
                dur=int(d or 4)
                if n!='r':
                    pitch=dict(c=60,d=61,e=63,f=65,g=66,a=68,b=70,h=69,i=64,j=67,k=62,l=71)[n.lower()]
                    pitch+=12*((shift=='+')-(shift=='-')-n.isupper())
                    if tie:
                        start,length,p=voices[v].pop()
                        assert start+length==t/4 and p==pitch,(m+1,v,row,token)
                        voices[v].append((start,length+dur/4,p))
                    else:voices[v].append((t/4,dur/4,pitch))
                t+=dur
            assert t==(m+1)*beats*4,(m+1,v,part)
    return voices

DANCE=[
# 1. The upper voice gives up a note only at the end of the second beat.
'+d6 +c2 b2 f2           | r2 f6 d4              | B H B2 A2',
'b +c6 b1 h1             | e8 c4                 | G2 E2 A2 G2 F',
'b4 f2 a2 g2 f2          | d2 c2 B2 c2 B4        | D2 E2 D2 F2 G2 D2',
'e2 d2 c4 r2 a2          | c2 B2 A2 G2 F2 A2     | -A8 D4',
# 5. The figures pull away towards the minor dominant.
'+e6 +d2 +c2 a2          | r2 a2 b4 a2 e2        | C4 J4 A2 G2',
'+d2 +c2 b4 a2 j2        | f2 a2 e2 f2 e4        | F4 G2 D2 E4',
'a2 b2 +c6 b2            | c4 f2 a2 j2 i2        | F2 E2 A2 F2 C4',
'a8 r4                   | f2 e2 d2 c2 B2 A2     | -F6 F2 G2 F2',
# 9. With the high voice gone for a beat and a half, the middle voice takes the weight.
'r2 f2 g6 f2             | B8 G2 B2              | E2 D2 E6 D2',
'e2 g2 b6 a2             | B4 e6 c2              | G2 E2 G2 E2 G2 A2',
'j2 b2 +e6 +c2           | e2 d2 B4 c2 e2        | E2 F2 J2 E2 A4',
'+d6 +c2 b2 a2           | f2 e2 d2 f2 g2 e2     | D4 B2 A2 G4',
# 13. The bass begins to hold in turn.
'g2 f2 e6 d2             | B8 A4                 | E6 D2 C4',
'c2 e2 a6 g2             | A2 c2 e4 d2 c2        | -A8 -B2 -A2',
'f4 b6 a2                | d2 c2 B4 d2 c2        | D6 C2 -B4',
'g8 f2 e2                | B4 e4 c4              | -G2 -B2 C2 E2 F2 -F2',
# 17. A return in which the dance comes to occupy the top of the keyboard.
'f2 b2 +d4 +c2 +d2       | d2 f2 b4 h2 b2        | -B2 D2 B2 D2 F4',
'+g6 +f2 +e2 +d2         | b2 a2 g8              | E4 G2 E2 C2 E2',
'+c2 b2 h2 b2 +c2 h2     | g2~ f2 e2 d2 c2 e2    | F8 -F4',
'b12                     | d12                   | -B12',
]

FUGUE=[
# A minor sixth reached from the tonic. The rise is the whole question.
'r16                     | B8 d B                | r16',
'r16                     | g6 f2 e2 d2 c         | r16',
'r16                     | d2 c2 B H B           | r16',
'f8 a f                  | d2 c2 B2 A2 F A       | r16',
'+d6 +c2 b2 a2 j         | B2 A2 G2 A2 G2 F2 E   | r16',
'a2 j2 f i f             | F4 A J A              | r16',
'f6~ e2 f2 a2 g2 f2      | d2 c2 B4 A B          | -B8 D -B',
'b6 a2 g2 f2 e4          | d4 e2 f2 B2 d2 A4     | G6 F2 E2 D2 C',
'f2 g2 f2 d2 c d         | A2 e2 d2 B2 H B       | D2 C2 -B F -B',
# The tail of the question is passed down through the parts.
'f e2 d2 g2 f2 e4        | B12 c2 B2             | D G E A',
'e4~ d2 c2 f2 e2 d4      | A12 B2 A2             | C F D G',
'd4~ c2 B2 e2 d2 c4      | G8 A4 G4              | -B E C -A',
'd8 r4 a4                | F4 A2 G2 F2 A2 c2 d2  | D6 E2 D A2 F2',
# The subject in the inner part, raised by a third.
'a2~ b2 +d4 +c +d        | d8 f d                | F D A F',
'+d6~ +c2 b2 a2 g2 a2    | b6 a2 g2 f2 e         | G4 E2 F2 G2 D2 -A4',
'a4~ b2 a2 g f           | f2 e2 d c d           | D G A D',
# Into E-flat minor, with the bass holding up the arch.
'f2~ g2 b2 a2 g6 b2      | B4 G2 A2 B6 e2        | E8 G E',
'+e6 +d2 l2 b2 h4        | g6 d2 e2 B2 c4        | L6 B2 A2 G2 F',
'b2 a2 g f g             | e2 A2 B A B           | G2 F2 E K E',
'g2~ f2 e2 d2 c4 r4      | B6~ G2 A2 G2 F4       | E2 D2 C2 -B2 -A4 D4',
# Turn the arch over. For a moment there is no bass.
'b8 g b                  | d2 c2 B4 e4 d2 B2     | D4 r12',
'd6 e2 f2 g2 a4          | B2 A2 G4 F2 E2 A4     | r16',
'g2 a2 b +c b            | e2 f2 g e2 c2 d4      | E4 G F -B',
# The answer comes from very far below.
'b2~ a2 g2 f2 e2 d2 c    | d2 c2 A4 c4 A4        | -F8 -A -F',
'f6 e2 d2 c2 B4          | A2 B2 d2 G2 F2 A2 I4  | D6 C2 -B2 -A2 -J',
'c2 B2 A2 B2 c4 r4       | F4 F4 I4 F4           | -A2 -J2 -F C -F',
# The arch in the foundations, twice as wide. Five beats later, the top voice
# enters at its natural speed. The two arrivals just miss one another.
'r16                     | r4 B2 c2 d2 e2 d2 c2  | -B16',
'r4 b8 +d                | B2 c2 d2 f2 d2 e2 f4  | D8 -B8',
'b +g6 +f2 +e2 +d2       | g4 d4 b4 h4           | G12 F4',
'+c +d2 +c2 b h          | g4 f2 e2 e4~ c4       | E4 D4 C8',
'b4 a2 g2 f2 e2 d4       | f4 e4 d2 c2 B4        | D4 C4 -B8',
'c2 d2 e d8              | F4 H2 c2 B2 A2 G2 B2  | -H8 -B8',
# Last petition.
'g8 f4 e4                | B4~ c2 d2 c4 H4       | E G A C',
'd4 f2 g2 a2 g2 b4       | B4 c4 c2~ d2 e2 g2    | -B F F G',
'+c2 b2 h2 b2 +c4 h4     | g2~ f2 e2 d2 c4 e4    | F8 -F8',
'b16                     | k16                   | -B16',
]

def build():
    return dict(title='The long second', meter=(3,4), bpm=56,
                voices=read(DANCE,3), style='singing',entries=[],
                note='The treble holds its D flat while the bass slips away. Just before the end, listen for the middle voice holding G flat across the bar.',
                curves=[(0,55,54),(6,58,59),(11,53,48),(15,58,57),(20,54,55),(23,51,43),
                        (27,59,49),(32,57,61),(38,55,54),(41,57,49),(45,53,55),
                        (48,55,61),(51,53,65),(56,50,54),(57,44,47)]),dict(
                title='One beat late',meter=(2,2),bpm=80,voices=read(FUGUE,4),style='grave',
                entries=[(0,1,'Subject'),(12,0,'Answer'),(24,2,'Bass'),(52,1,'D flat'),
                         (64,2,'E flat minor'),(80,0,'Inversion'),(92,2,'Answer'),
                         (104,2,'Augmentation'),(109,0,'Soprano')],
                note='In the last stretch the bass sings the subject twice as slowly. The high voice sets out five beats later and arrives first.',
                curves=[(0,78,52),(12,81,56),(24,79,58),(32,82,61),(38,83,56),
                        (48,76,47),(53,80,51),(60,84,58),(64,79,54),(71,77,61),
                        (79,72,47),(81,80,51),(90,82,54),(96,79,56),(102,74,50),
                        (104,72,50),(112,80,64),(116,78,66),(123,77,59),(127,72,54),
                        (130,78,57),(136,75,61),(139,66,57),(140,63,52)])
