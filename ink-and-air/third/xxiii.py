"""XXIII. Ut, re, mi, fa, sol, la as two games played in B major.

Pitch shorthand uses the keys of C, a semitone higher than the actual
concert pitch. Lower-case c means the B below middle C, upper-case C the
next B. An unmarked letter is an eighth, / halves it. One line per bar.
"""
import re


def decode(token):
    name, acc, low, duration = re.fullmatch(r"([a-gA-G-])([#b]?)(,*)([0-9]*/?)", token).groups()
    ticks = int(duration.rstrip('/') or '1') * (1 if duration.endswith('/') else 2)
    if name == '-':
        return ticks, None
    pitch = 59 + (12 if name.isupper() else 0) - 12*len(low)
    pitch += dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)[name.lower()]
    return ticks, pitch + {'':0, '#':1, 'b':-1}[acc]


def parts(score):
    lines = [line for line in score.strip().splitlines() if line.strip() and not line.startswith('#')]
    voices = [[] for _ in lines[0].split('|')]
    for j, line in enumerate(lines):
        cols = line.split('|')
        assert len(cols) == len(voices), line
        for part, col in zip(voices, cols):
            x = 12*j
            for token in col.split():
                same = token.startswith('~')
                ticks, pitch = decode(token.lstrip('~'))
                if same:
                    t, d, p = part[-1]
                    assert p == pitch and t+d == x/4
                    part[-1] = (t, d+ticks/4, p)
                elif pitch is not None:
                    part.append((x/4, ticks/4, pitch))
                x += ticks
            assert x == 12*j+12, (j+1, col, x-12*j)
    return voices


FUGUE = """
# First declarations
 -6                  | c2 e d f e     | -6
 -6                  | a2 g/ f/ g2 e  | -6
 -6                  | f d b, c a, c  | -6
 -6                  | b, d f e2 c    | -6
 g2 b a C b          | - e d c2 g,    | -6
 E2 D/ C/ D2 b       | c a, d b,2 g   | -6
 C a f# g e g        | e2 d - c b,    | -6
 f# a C b2 -         | a,2 d3 b,      | -6
 D2 b C a f          | g3 f2 d        | -6
 a f d g f d         | f d b, e d b,   | -6
# The bass takes the subject
 g2 g a2 C           | - e c f d g    | c,2 e, d, f, e,
 C2 b/ a/ b2 C      | f2 d d/ e/ d g     | a,2 g,/ f,/ g,2 e,
 C b D C2 a         | a f g e2 e         | f, d, b,, c, a,, c,
 b a b C2 b         | d2 d g2 f          | b,, d, f, e,2 d,
# Falling thirds in the treble turn into rising ones beneath.
 C2 a b g a         | e2 f d2 f          | c, e, d, g,2 d,
 b2 g a f# g        | d2 e c2 e          | b,, d, c, a,,2 c,
 a2 f# g e f#       | c2 d b,2 d         | a,, c, b,, e,2 b,,
 g e b a f# D       | b,2 e f# d f#      | e,2 g, d,2 d,
 C b a g f# e       | e2 c b,2 b,        | a,2 f#, e, d#, g,
 f#2 a g f# d#      | b,3 -3             | d#,3 e, f#, b,,
# Two shadows on the sharp side
 e2 g f# a g        | -6                 | e,2 b,, a,,2 b,,
 C2 b/ a/ b2 g      | -6                 | a,, c, d, g, b, e,
 a f# d# e c e      | -6                 | c, d, b,, a,,2 g,,
 d# f# a g2 b       | -3 c b, d          | f#,,2 b,, e,2 g#,,
 C2 a g#2 a         | a,2 c b, d c       | a,, c, c, e,2 a,,
 ~a2 g -3           | f2 e/ d/ e2 c      | d, f, c, a,, c, a,,
 -6                 | d b, g#, a, f, a,  | f, d, e, c, d, f,
 -3 a/ b/ C e       | g#, b, d c2 a,     | e,2 b,, a,,2 c,
# A cadence left open, a downwards turn, one running scale.
 f2 e d e f         | a,2 - -3           | d, f, c, b,, c, d,
 e2 a g# b a        | c2 d b,2 -         | c,2 f, e, d, c,
 d f e d c b,       | -6                 | b,, d, c, b,, a,, g#,,
 c2 e a2 g         | -3 c2 -            | a,,2 c, f,2 c,
 f2 a D2 C          | d2 f f2 a          | d, f, d, bb,, d, f,
 b D b g2 bb        | g3 e2 -            | g,2 g, c,3
# At the other end of the keyboard
 a2 f g2 a           | c2 c bb, d c       | f,2 a, g, bb, a,
 a3 g2 f             | f2 e/ d/ e2 c       | d2 c/ bb,/ c2 a,
 D bb g a f a       | d2 c c bb, c       | bb, g, e, f, d, f,
 g2 g a2 -           | c d e f2 -          | e, g, bb, a,2 f,
 b2 g a f g         | -6                 | g,2 e c d e
 d2 e/ f/ e2 g      | -6                 | b,2 c c2 b,
 f a C b D b        | -6                 | d f e d f g
 C a f g2 -         | -6                 | a f d c b, e,
# The walk down is taken up by the other hand
 -3 g e f           | -6                 | f,2 d, e, c, d,
 e2 f/ g/ e2 g      | -6                 | c,2 d,/ e,/ c,2 e,
 f e d e f g         | -6                  | a, c f, g, a, b,
 a f d e f g        | -6                 | c a, f, c, d, e,
 b2 g a f g         | d3 c2 d            | g,2 b, a,2 b,
 a2 f g a b         | f2 d c2 f          | d2 f, e, f, g,
 C2 E D F E         | e2 g a2 g          | c,2 c, f, d, e,
 A2 G/ F/ G2 E      | f2 e d2 e          | f,2 c g, b, c
 F D b C a C        | a f d e2 e         | d2 g, c2 a,
 b D F E2 G         | d3 g3              | b,2 g, e,2 c,
# The old six-step ground, once only
 E2 C b a f         | g e g f2 d         | c,3 d,3
 g e C a f D        | c2 g d c f         | e,3 f,3
 b g D C a E        | d2 g e3            | g,3 a,3
 D2 b C2 a          | g2 f e2 c          | b,2 d, c,2 f,
 b2 g a2 b          | g2 e c2 d          | g,2 c, f,2 d,
 C b a g a f        | e2 c e c d         | c, e, f, g, f, d,
 e2 f d e/ d/ c/ d/ | c3 b,3             | g,6
 c6                 | e,6                | c,6
"""

PRELUDE = """
# Six steps up, a breath on the sixth
 g e/ d/ f/ e/ d/ f/ g c | c,2 d,2 e,2
 d a/ g/ b/ a/ g/ f/ e2 | f,2 g,2 a,2
 ~e d/ c/ b,/ c/ d/ e/ f g | a, b, g, b,, d, b,,
 e2 f2 e2           | c, e,/ f,/ a,/ g,/ f,/ e,/ g, c,
 e d a g g/ a/ b/ C/ | c, b,, f#, e,2 d,
 D C/ b/ a/ g/ f#/ e/ d2 | b,,2 d,2 f#,2
 b, d g a/ b/ C a   | g, b,,/ c,/ e,/ d,/ c,/ b,,/ a,, d,
 g4 -2              | g, b, g, g, b,, d,
# The line below takes the air
 b2 C2 b2           | g, b,,/ c,/ e,/ d,/ c,/ b,,/ d, g,
 a2 d2 e2           | f#, d,/ e,/ b,,/ a,,/ g,,/ b,,/ c, c,
 g a/ g/ f#/ e/ c/ d/ f# g | g,2 a,2 b, e,
 d#2 e3 g#          | b,, f#, g#, a, c, e,
# The third below the first note is now a shadow
 a e/ d/ f/ e/ f/ g/ e a | c2 d2 c2
 ~a g#/ a/ b/ a/ g#/ f#/ g#2 | f2 e2 b,2
 a e c a, c e       | c g#, a, f, a, g,
 f2 a2 D2           | f, d,/ e,/ f,/ g,/ a,/ g,/ f, d,
 b a g f e/ f/ g/ a/ | g, f, e, d, c, f,
 b a/ g/ f/ e/ d/ c/ d g | g,2 a,2 g,2
 E D/ C/ b/ a/ g/ a/ g c | c,2 d,2 e,2
 d a/ g/ b/ a/ g/ f/ e2 | f,2 g,2 a,2
 d2 f2 a2           | b, g,/ a,/ b,/ c/ d/ e/ f d
 e2 d2 c2           | c a,/ b,/ g,/ f,/ e,/ d,/ e, c,
 c2 b,2 c d         | a, f,/ g,/ d,/ e,/ f,/ g,/ a, b,
 e/ d/ e/ f/ d3 c/ d/ | g,2 f,2 g,2
 c6                          | c,6
"""


def build():
    p = parts(PRELUDE)
    f = parts(FUGUE)
    def line(voice, start, length):
        return [(t-start, d, k) for t, d, k in voice if start <= t < start+length]
    # The first six steps in the prelude and their augmented return.
    walk = line(p[1], 0, 6)
    assert [(t*1.5, d*1.5, k) for t, d, k in walk] == line(f[2], 156, 9)
    # The inversion ends on a rest in place of the pickup to the answer.
    subject = line(f[1], 0, 11.5)
    mirror = line(f[0], 114, 11.5)
    assert len(subject) == len(mirror)
    assert all((t,d) == (u,e) for (t,d,k),(u,e,j) in zip(subject,mirror))
    # A diatonic inversion, tonic against leading note. No forced
    # chromatic alterations of the tune to preserve semitone distances.
    def degree(k):
        octave, pc = divmod(k-59, 12)
        return octave*7 + (0,2,4,5,7,9,11).index(pc)
    assert all(degree(k)+degree(j) == 6 for (_,_,k),(_,_,j) in zip(subject,mirror))
    return (
        dict(title='On the sixth stair', meter=(3,4), bpm=76, style='singing', voices=p,
             entries=[(0,1,'The walk'),(54,1,'Return')],
             note='Listen to the first six steps of the bass. After the hands exchange their figures, a high D sharp calls the bass back to the first step.',
             curves=[(0,74,55),(4,78,60),(10,75,53),(15,81,61),(21,73,51),
                     (24,77,54),(32,79,60),(36,73,57),(41,77,51),(47,80,62),
                     (53,74,60),(54,76,65),(59,79,58),(63,75,53),(68,74,57),
                     (72,66,46),(75,64,44)]),
        dict(title='The other way up', meter=(6,8), bpm=116, style='dance', voices=f,
             entries=[(0,1,'Subject'),(12,0,'Answer'),(30,2,'Bass'),(60,0,'D sharp minor'),
                      (72,1,'G sharp minor'),(102,2,'E major'),(114,0,'Inversion'),
                      (126,2,'Inverted head'),(144,0,'Return'),(156,2,'The six steps')],
             note='The top line turns the whole subject upside down. At the last turn of the dance, listen underneath for the prelude’s six steps in longer notes.',
             curves=[(0,113,54),(9,115,58),(14,117,57),(29,113,56),(32,116,62),
                     (46,119,60),(54,114,58),(60,111,51),(69,114,56),(76,116,56),
                     (83,110,48),(88,115,51),(98,119,63),(102,116,58),(113,112,52),
                     (116,118,54),(123,121,59),(126,116,49),(141,119,61),(144,115,65),
                     (153,118,63),(156,113,59),(164,116,60),(169,115,57),(174,109,55),
                     (177,98,52),(180,92,46)]),
    )


if __name__ == '__main__':
    for piece in build():
        for part in piece['voices']:
            assert all(t+d <= r for (t,d,_),(r,_,_) in zip(part,part[1:]))
        for t,i,name in piece['entries']:
            assert any(t == event[0] for event in piece['voices'][i]), name
        print(piece['title'], sum(len(part) for part in piece['voices']))
