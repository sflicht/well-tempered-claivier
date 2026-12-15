"""F sharp minor. The hand that plays the sixth will have to sing it.

For this pair and the following one, a line of text is a whole measure.
Each column is a voice. Lowercase notes begin at middle C, capitals the
octave above, commas lower by octaves. Count lengths in eighths, with /
for a sixteenth and /3 for a dotted eighth. The signature is in force.
"""
import re

def copy(text, size, signature):
    lines=[row.split('|') for row in text.strip().splitlines()
           if row.strip() and not row.strip().startswith('%')]
    voices=[[] for _ in lines[0]]
    for j,line in enumerate(lines):
        for staff,notes in zip(line,voices,strict=True):
            t=j*size/2
            for token in staff.split():
                n,sign,octaves,den,num=re.fullmatch(r"([a-gA-Gr=])([+#n-]?)(,*)(/?)(\d*)",token).groups()
                d=int(num or 1)/(4 if den else 2)
                if n=='=':
                    q,l,p=notes[-1]
                    assert t==q+l
                    notes[-1]=(q,l+d,p)
                elif n!='r':
                    p=60+12*(int(n.isupper())-len(octaves))+'c d ef g a b'.index(n.lower())
                    delta={'#':1,'+':2,'n':0,'-':-1}.get(sign,int(n.lower() in signature))
                    notes.append((t,d,p+delta))
                t+=d
            assert t==(j+1)*size/2,(j+1,staff,t*2-j*size)
    return voices

# A line between the hands. The first six pitches are passed down,
# then a third voice joins in the lower part of the keyboard.
P="""
c2 a/3 g/ f e#   | r6 | f, a, f, e, d, c,
f/ g/ a/ b/ C b a g  | r6 | a,, f, e, d, c, b,,
a/ b/ C/ D/ E/3 D/ C b  | r6 | c, a,, g,, f,, e,, d,,
C2 = b a g | r6 | a,, c, d,2 f, e,
f2 = e d c | r6 | d, f, g,2 b, a,
b,2 e/3 d/ c b, | r6 | g, e, c b, a, g,
c/ b,/ c/ d/ e g f e | r6 | a, e, c b, a, g,
d/ e/ d/ c/ b, c b,2 | r6 | f, b,, g,, a,, e, e,,
% 9. The dance in the lower part.
c2 = d e f | r6 | a,,2 f,/3 e,/ c, d,
g2 = a b C | r6 | e,2 c/3 b,/ g, a,
C2 F/3 E/ D C | r6 | a, c d c b, a,
b2 E3 D | r6 | g, e, c d c b,
C2 D3 C | r6 | a, e, b, c b, a,
b2 C2 = b | r6 | g, e, e#, f, a, g,
a/ b/ a/ g/ f g a b | r6 | f, c d b, f, g,
C/ b/ a/ g/ f e# f2 | r6 | a, b, c c, f,2
% 17. A voice comes between.
f2 = e# f g | a,2 d c a, c | d, f, b,, c, d, e#,
a2 f/3 e/ d c | c2 b, a, f,2 | f, a, d, f, b,, a,,
b,2 = a, g,2 | f,2 g, f, e, d, | d, b,, e,2 c, b,,
a,2 = b, c d | e,2 f, g, a, b, | a,, c, d, b,, a,, g,,
c2 a/3 g/ f e# | e,2 c2 a, c | a,, c, f, e, d, c,
f c d e f g | a,2 = g, a, b, | d, a,, f, e, d, b,,
a2 = g f e | c2 d b, a, g, | a,, a, f, e, f, c,
d/ e/ f/ g/ a2 = g | b, a, f d f e# | b,, d, d, f, c,2
f2 = e# f2 | a, d c2 a,2 | d, b,, c,2 f,, f,
c2 a/3 g/ f e# | r6 | f,, a,, f, e, d, c,
f/ e#/ f/ g/ a2 = g | a,2 d2 f e# | d,2 f,2 c,2
f6 | a,6 | f,,6
"""

# In the answer the falling fourth of the first measure has to wait.
# The bass follows the subject, a little further away.
F="""
r8 | f,2 d3 c b, a, | r8
r8 | g, a, b, g, e#,2 f,2 | r8
c2 a3 g f e | e, f, a, b, c b, a, g, | r8
d# e f d# b#,2 c2 | b, g, a, f, g, f, e,2 | r8
e/ d#/ e/ f/ g2 = f e d | c b, e d c d c b, | r8
c/ b,/ c/ d/ e f g/ f/ e/ d/ c b, | a,2 g, a, b, g, a, e, | r8
% 7. The sixth at the bottom.
a,2 f3 e d c | c,2 f, g, a, e, f, a, | f,,2 d,3 c, b,, a,,
b, c d b, g,2 a,2 | e#, f, d, e#, c, b,, a,, c, | g,, a,, b,, g,, e#,,2 f,,2
% 9. The four falling notes begin to climb.
c/ b,/ c/ d/ e2 = d c b, | a,2 g, a, b, g, e,2 | a,, c, e, c, d, b,, a,, g,,
a,/ g,/ a,/ b,/ c2 = b, a, g, | f,2 e, f, g, e, c,2 | f,, a,, c, a,, b,, g,, f,, e,,
f,/ e,/ f,/ g,/ a, b, c2 b, a, | r8 | d,, a,, f,, g,, e,, a,, g,, f,,
g,2 c/3 b,/ a, g, f, e, | r8 | e,, b,, a,, g,, f,, e,, d,, c,,
a,2 f3 e d c | r8 | d,, f,, d, b,, a,, c, b,, a,,
b, a, g, f, e,2 r2 | r8 | g,, f,, e,, d,, c,, e,, g,, b,,
% 15. In A. The subject wears its first smile.
c2 a3 g f e | a,2 f3 e d c | a,,2 d,2 f, c, d, a,,
d e f d b,2 c2 | b, c d b, g,2 a,2 | b,, a,, f, b,, e,,2 a,,2
e2 C3 b a g | c2 f g a g f e | r8
f g a f d#2 e2 | d b, c a, b, a, g,2 | r8
a/ g/ a/ b/ C2 = b a g | c2 a, c2 e c2 | a,, c, f, a, a, g, f, e,
f/ e/ f/ g/ a2 = g f e | a,2 f, a,2 c a,2 | d, f, d, f, f, e, d, c,
d/ c/ d/ e/ f2 = e d e | f,2 d, f,2 a, b, c | b,, d, b,, d, d, c, b,, a,,
b a D/ C/ b/ a/ b2 a#2 | g f f2 g2 f e | b,, d, b,, d, b,, e, f, f,,
% 23. A single voice breaks loose.
b2 G3 F E D | d f g a b a g f | b,,2 r6
C D E C a#2 b2 | a f g e f e d2 | r8
d e f g a2 = g | b, c d b, c2 = b, | b,, a,, d, e, a,, c, d, e,
f e d c b,2 r2 | d c r6 | b,, c, b,, a,, g,, e,, f,, d,
% 27. An answer in the glass.
g2 b,3 c d e | b,2 e, f, g, a, b, c | e,2 r2 r4
f e d f a2 g2 | d c b, a, f2 e2 | r8
f2 d/ e/ f/ g/ a g f e# | d2 f,2 a, b, a, g, | b,, d, b,, d, f, e, c,2
f2 = e c2 a/3 g/ | a,2 d c a, e, f,2 | a,, d, f, a,, c, a,, d,2
% 31. A last petition. The sixth above the subject in the bass.
f e# f/ g/ a/ b/ C/ D/ E D C | a,2 f, a, f e f c | f,,2 d,3 c, b,, a,,
b C D b g2 a2 | e# f d e# c b, c2 | g,, a,, b,, g,, e#,,2 f,,2
c2 a/3 g/ f e# f a | a,2 f e d c a, c | f, e, d, e, b,, c, d, a,,
d/ c/ d/ e/ f2 = e# f g | b,2 d2 c2 a, c | b,, d, b,, g,, c,2 d, e#,
a2 = g f2 = e# | c2 d2 a,2 g,2 | f,2 b,,2 c,2 c,,2
f8 | a#,8 | f,,8
"""
def build():
    pre=dict(title='A little distance',meter=(3,4),style='singing',bpm=57,voices=copy(P,6,'fcg'),
        listen=17,note='After sixteen bars for two voices a stranger slips in. Listen for the old leap above it, quite low, four bars later.',
        entries=[(0,0,'The sixth'),(24,2,'Below'),(48,1,'Within'),(60,0,'Three voices'),(75,0,'Two again')],
        curves=[(0,54,52),(3,58,58),(7,59,55),(16,56,49),(21,56,54),(23,51,48),
            (24,54,47),(30,60,61),(37,56,57),(44,60,58),(47,47,44),(48,52,49),
            (54,56,52),(61,57,56),(67,59,57),(70,53,60),(74,48,49),(75,52,46),(80,43,44)])
    fug=dict(title='Over the wall',meter=(4,4),style='grave',bpm=69,voices=copy(F,8,'fcg'),
        listen=30,note='The prelude steals back before the bar line. The bass enters with the fugue subject while the high voice is still singing the prelude.',
        entries=[(0,1,'The sixth'),(8,0,'Answer'),(24,2,'Bass'),(48,0,'Passing through'),
            (56,1,'In thirds'),(64,0,'In E'),(88,0,'B minor'),(104,0,'Inversion'),
            (118,0,'Prelude'),(120,2,'Beneath it'),(128,0,'The sixth')],
        curves=[(0,65,53),(5,68,55),(9,69,58),(17,71,57),(23,65,54),(24,68,61),(33,71,62),
            (43,67,54),(48,69,57),(54,62,48),(56,68,55),(63,70,58),(70,70,62),(76,73,65),
            (83,70,57),(87,66,59),(88,71,68),(95,65,60),(101,65,51),(103,56,44),
            (104,61,46),(111,66,53),(116,62,52),(118,59,49),(120,68,58),(123,69,66),
            (128,65,56),(133,64,54),(137,60,57),(140,47,46)])
    return pre,fug
