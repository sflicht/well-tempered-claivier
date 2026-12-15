"""IV. 'Held over'. C sharp minor. Two ways of making a voice stay.

A line is a bar. Durations are eighths except / for a sixteenth.
A comma lowers an octave. Upper case raises one. ^ carries over.
Both pieces use the signature. h, x, u and l are B sharp, F double
sharp, E sharp and A sharp. n cancels D sharp.
"""
import re

def parts(text, octaves, beats):
    pitch=dict(n=2,c=1,d=3,e=4,f=6,g=8,a=9,b=11,h=12,x=7,u=5,l=10)
    voices=[[] for k in octaves]
    t=0
    for row in text.splitlines():
        row=row.partition('%')[0].strip()
        if not row: continue
        for cell,v,o in zip(row.split('|'), voices,octaves,strict=True):
            q=t
            for z in cell.split() if cell.strip() else ['r'+str(beats)]:
                k,octave,n=re.fullmatch("([a-zA-Z^])(,*)([0-9]*|/)",z).groups()
                d=.25 if n=='/' else int(n or 1)/2
                if k=='^':
                    a,b,p=v[-1]
                    assert a+b==q
                    v[-1]=a,b+d,p
                elif k!='r':
                    v.append((q,d,12*(o+1+k.isupper()-len(octave))+pitch[k.lower()]))
                q+=d
            assert q==t+beats/2,(t/(beats/2)+1,cell,q-t)
        t=q
    return voices

# The first call is heard above two short breaths in the lower voice.
P="""
r G2 E F2              | g3 f/ g/ a2            | c2 c2 f2
D3 E C2                | f2 a g a2              | b,2 b,/ c/ e f/ g/ a
^ h a g f2             | d2 e2 d2               | g2 c d/ e/ h,2
g4 r2              | e2 d/ c/ d e2       | c3 b, c2
% The middle voice answers. The other hand has taken its rhythm.
C3 b a2                | r g2 e f2              | c2 e/ f/ g a2
b2 a g a2              | d3 e c2                | g2 b, e f2
g3 a b2                | ^ h, c2 d2             | g2 c f b,2
C2 b/ a/ g f b         | e2 e2 d2               | a,2 e2 b,2
% In E.
^ a g f g b            | f2 d2 e2               | d2 b,2 e2
F2 E D E2              | C2 b2 g2               | a2 g2 c2
^ D C b C2             | a2 g2 c2               | b,2 e2 a2
^ b a g f2             | d2 e2 b,2              | g2 c2 d2
g3 a g f               | b,2 c2 d2              | e3 a, b,2
e2 r4              | b,2 r b2 g          | e2 g2 e2
% The new voice begins again alone, now higher.
r4 C2                  | a3 f g2                | f2 c2 e2
l3 b g2                | f2 d2 e c              | d2 f g c2
^ x g l b g            | l,2 b,3 c              | d2 g,2 e2
x2 g2 r2               | l,2 b,2 r2             | d2 g,2 r2
% A low voice remembers the opening.
b2 b g b2              | e2 e2 g2               | e2 r g2 e
a2 b a b2              | c2 f2 f g              | f2 d3 e
e2 a2 g2               | c2 f2 e2               | c2 f, a, c e
^ f g a b2             | d2 c2 d2               | b,2 e f b,2
% Let the last high note stay.
G3 E F2                | g2 g2 a2               | c2 e c f2
D3 E C2                | f3 g a2                | b,3 e f2
^ h a g a2             | d2 e2 f2               | g2 c2 f,2
^ g f e f/ g/ a   | e2 a,2 h,2          | c2 f,2 g,2
g2 C4                  | e2 e2 f2               | c2 a,2 g,2
^ h C4                 | f2 e4                  | g,2 c4
"""
def prelude():
    return dict(title='Held over',meter=(3,4),bpm=56,style='singing',
        voices=parts(P,[4,4,3],6),
        entries=[(.5,0,'Call'),(12.5,1,'Answer'),(40.5,1,'In E'),
                 (55.5,2,'Low call'),(66,0,'Return')],
        curves=[(0,54,47),(5,57,55),(11,52,45),(12,55,48),(21,60,57),
                (28,58,56),(34,61,63),(39,53,48),(41,54,45),(46,58,56),
                (53,49,43),(55,52,47),(62,58,59),(66,55,62),(74,53,53),
                (77,52,57),(81,43,42),(84,44,39)],
        note='A high voice asks a question in falling thirds. The middle voice takes it up, and much later the lowest voice remembers.',listen=19)

# Four voices in two pairs. The lower pair can carry the exposition alone.
F="""
                      | c4 e2 d2            |                       |
                      | f3 e a4             |                       |
                      | g2 f e d2 h,2       |                       |
g4 b2 l2              | c2 b,2 g2 f2        |                       |
C3 b E4               | e2 f2 g2 c2         |                       |
D2 C b l2 x2           | b,2 l, g, d4           |                        |
g2 e2 g2 f2            | e2 c2 b,4              | c4 e2 d2               |
a2 a g C2 E2           | c4 e2 c2               | f3 e a4                |
b2 a g f2 d2           | b,4 f,4                | g2 f e d2 h,2          |
e4 r4                  | g,4 c2 a,2             | c4 e2 f2               |
                      | e2 d c d2 f2        | g2 f e f2 d2          |
                       | b,4 d2 f2              | d2 e2 f2 c2            | g,4 b,2 l,2
                       | e3 d g4                | g2 e f g2 b2           | c3 b, e4
                       | f2 u d c2 l,2          | D2 g d u2 d2           | d2 c b, l,2 x,2
% 15. A little bridge into E. Each member is a third lower.
g4 b3 a                | b,2 d2 g2 f2           | d4 r4                  | g,2 b,2 e2 f2
g2 f e a3 g            | e2 d c f2 e2           |                        | g2 b, c a3 e
f2 e d e4              | d2 c b, c4             |                        | b,2 c g, c2 a,2
^ d c b, d2 f2         | b,2 a, g, f,2 b,2      |                        | g,2 a, b, b,4
% 19. In the relative major.
e4 g2 f2               | r2 b,2 c2 d2           | g2 e2 e2 b,2           | e,4 r4
a3 g C4                | f3 e a4                | f2 r2 a4               |
b2 a g f2 d2           | g2 f e d2 b,2          | e2 f g d2 g,2          |
e4 r4                  | r b, c b, e2 d2        | g,2 a, g, c2 b,2       |
                      | c4 e2 d2            | a,2 c2 g2 f2          |
% 24. The tenor sings in F sharp minor.
                       | c2 f2 C2 b2            | f4 a2 g2               |
                       | g3 f f2 a2             | b3 a N4                |
                       | e2 d c b,2 c2          | C2 b a g2 u2           |
a4 g2 f2               | c2 e2 d2 c2            | f2 c2 b,2 a,2          |
b4 a2 g2               | d2 f2 e2 d2            | g,2 d2 c2 b,2          |
C3 b a2 g2             | e3 e d2 c2             | a,2 e2 f2 e2           |
f3 e d2 h,2            | d2 c2 a,2 g,2          | b,2 a,2 f,2 g,2        |
% 31. The two lower voices. The alto gives way.
c4 r4                  | g,2 r6                 |                      | c4 e2 d2
                       |                        | a2 b g C4              | f3 e a4
                       |                        | b2 a g f2 d2         | g2 f e d2 h,2
                       | g,4 c2 b,2             | e2 d2 e2 g2            | c2 b,2 a,2 e2
d4 e2 f2               | g,4 b,2 c2             | b,2 d2 g2 f2           | g,2 b,2 e2 a,2
g2 a b C2 D2           | b,2 c d e2 f2          | d2 e g g2 b2           | b,2 a, g, c2 b,2
% 37. The first question of the prelude above the complete subject.
r G3 E2 F2             | c4 e2 d2               | e4 g2 b2               | c4 c2 d2
D3 E C4                | f3 e a4                | b3 g f4                | b,3 c f,4
^ h a g f2 g2          | g2 f e d2 h,2          | d3 e h,2 d2            | g,3 c g,4
e4 g3 f                | c4 e2 d2               | e2 g2 g2 d2            | c2 e2 c2 b,2
% 41. The call dies down to a single falling third.
e2 a4 g2               | c2 f2 e2 d2            | g2 c2 e2 b,2           | c2 a,2 c2 g,2
f3 e d4                | b,2 c2 f,2 a,2         | d2 c2 d2 f2            | b,2 a,2 b,2 h,2
e2 C4 h2               | g,2 e4 d2              | e2 g2 d2 g2            | c2 g,6
C8                     | u8                     | g8                     | c8
"""
def fugue():
    return dict(title='The fourth petition',meter=(2,2),bpm=69,style='grave',
      voices=parts(F,[4,4,3,3],8),
      entries=[(0,1,'Subject'),(12,0,'Answer'),(24,2,'Tenor'),(44,3,'Bass'),
               (72,0,'In E'),(92,2,'In F sharp minor'),(120,3,'Low return'),
               (144,1,'The subject'),(144.5,0,'The prelude')],
      curves=[(0,66,47),(9,69,50),(12,68,52),(23,66,50),(28,72,55),(38,71,56),
              (43,68,52),(48,70,56),(59,73,61),(69,71,56),(72,68,52),(78,72,56),
              (89,70,51),(92,68,48),(101,70,52),(112,73,59),(118,65,49),(120,63,46),
              (125,68,53),(134,72,59),(140,74,64),(143,68,59),(145,66,62),
              (152,63,65),(156,68,55),(163,66,58),(169,62,55),(171,53,48),(175,50,44)],
      note='The alto begins the fugue again in bar 37. Listen above it for the question the prelude asked. Its last note has to wait for the alto to pass.',listen=37)

def build():
    return prelude(),fugue()
