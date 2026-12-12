"""G major. A long-delayed reply to the beginning of the day.

The C major line comes back on G. In the gigue a pair of horns call to
one another in three. The same eight notes that started the prelude
must come back between the horns before either can make a cadence.
"""
from xiv import copy

P="""
g/ b/ a/ g/ d/ e/ f/ g/ a/ b/ C/ a/ | g, c, g, d, f, a,
b/ C/ D/ b/ E/ C/ D/ C/ b/ a/ g/ f/ | g, b, a, f, g, e,
g/ a/ b/ g/ D/ b/ C/ D/ E/ C/ b/ a/ | e, g, b, e, c, d,
b/ C/ b/ a/ g/ f/ e/ f/ g/ a/ b/ C/ | g, d, g, a, e, g,
% 5. The other hand starts before the right has finished.
D E b a f e | g,/ b,/ a,/ g,/ d,/ e,/ f,/ g,/ a,/ b,/ c/ a,/
f a b a b g | d,/ e,/ f,/ d,/ g,/ e,/ f,/ e,/ d,/ c#,/ b,,/ a,,/
e/ g/ f/ e/ b,/ c#/ d/ e/ f/ g/ a/ b/ | g,, a,, g,, f,, d,, f,,
a/ g/ f/ e/ d/ c#/ d3 | f,, d,, a,, d,2 r
% 9. D. The long bow.
f3 = e/ f/ g | d, a,, d, b,, c#, e,
e3 = d/ e/ f | c#, e, b,, a,, b,, d,
d3 g/ b/ a/ g/ d/ e/ | f,, b,, f,, g,, c, b,,
f/ g/ a/ b/ C#/ D/ E/ D/ C#/ b/ a/ g/ | d, f, a, g, a, f,
f b C# E C# b | d,/ f,/ e,/ d,/ a,,/ b,,/ c#,/ d,/ e,/ f,/ g,/ e,/
C#/ b/ a/ g/ f/ e/ d/ e/ f/ d/ g/ f/ | a, f, d, f, d, e,
e/ d/ c#/ b,/ c#/ a,/ d/ e/ f/ g/ a/ b/ | g, e, a,, f, d, f,
a/ b/ a/ g/ f/ e/ d3 | f, c#, a,, d,2 r
% 17. A change of air.
r3 e/ g/ f/ e/ b,/ c/ | e,/ g,/ f,/ e,/ b,,/ c,/ c, d#, e,
d#/ e/ f/ g/ a/ b/ C/ b/ a/ g/ f/ e/ | b,, d#, f, e, c, d#,
g/ b/ a/ g/ d/ e/ f/ g/ a/ g/ f/ d/ | e, c, g, d, f, a,
b,/ c/ d/ b,/ e/ c/ d/ c/ b,/ a,/ g,/ f,/ | g, b,, a,, f,, g,, e,,
g, a, g, f, d#, f, | e,,/ g,,/ f,,/ e,,/ b,,,/ c,,/ d#,,/ e,,/ f,,/ g,,/ a,,/ f,,/
d#/ e/ f/ d#/ g/ f/ e/ f/ g/ a/ b/ g/ | b,, d#, b,, c, b,, d#,
a/ b/ C/ a/ f/ g/ a/ g/ f/ e/ d#/ c/ | f, a, d, c, a,, b,,
b,/ c/ b,/ a,/ g,/ f,/ e,3 | g,, e,, b,, e,,2 r
% 25. C. The right hand takes the tune into the upper octave.
r3 C/ E/ D/ C/ g/ a/ | c,/ e,/ d,/ c,/ g,,/ a,,/ a,, fn,, e,,
b/ C/ D/ E/ Fn/ G/ E/ D/ C/ b/ a/ g/ | g,, fn,, d, c, e, fn,
a/ C/ b/ a/ e/ fn/ g/ a/ b/ C/ D/ b/ | a, d, g, e, g, d,
C/ D/ E/ A/ Fn/ D/ E/ D/ C/ b/ a/ g/ | e, c, d, g, a, fn,
a3 = g/ f/ e | d, f, e, d, b,, c,
d3 = e/ f/ g | b,, d, c, b,, a,, g,,
f/ g/ a/ f/ d/ e/ f/ e/ d/ c/ b,/ a,/ | a,, d, b,, a,, f,, d,,
g, e f a f a | g,,/ b,,/ a,,/ g,,/ d,,/ e,,/ f,,/ g,,/ a,,/ b,,/ c,/ a,,/
% 33. The first run comes to rest on its own first note.
g/ b/ a/ g/ d/ e/ f/ g/ a/ b/ C/ a/ | b,, c, g, d, f, a,
b/ C/ D/ b/ G/ E/ F/ E/ D/ C/ b/ a/ | g, d, e, a, f, g,
g3 = f/ e/ d | e,/ d,/ c,/ b,,/ a,,/ g,,/ b,,/ c,/ d,/ e,/ f,/ a,/
e/ f/ g/ a/ b/ C/ D/ C/ b/ a/ g/ f/ | a, e, g, f, d, b,,
e/ c/ b,/ a,/ g,/ f,/ e, g, c | c, d, b,, c, e, a,,
b, c e c/ e/ d/ c/ b,/ a,/ | b,,/ d,/ c,/ b,,/ a,,/ g,,/ e,, f,, g,,
b,/ d/ g/ f/ e/ d/ c/ b,/ a,/ c/ b,/ a,/ | g,, b,, c, e, f, d,
g,6 | g,,6
"""
# Two calls. The answer has a fourth for the fifth. The treble takes
# the answer on its own terms in the dominant once both have been heard.
F="""
g D/ C/ b D G2 | r6
F E D C b a | r6
b/ a/ g/ f/ g a b C | r6
D2 = C b a | r6
b/ a/ b/ C/ a f b a | d, g,/ f,/ f, a, d2
e f/ g/ a b a g | c# b, a, g, f, e,
a/ g/ f/ e/ f g a b | f,/ e,/ d,/ c#,/ d, e, f, g,
C#2 D/ C#/ b/ a/ f g | a,2 = g, f, e,
% 9. Four small steps up the hill.
d a/ g/ f a d2 | d, f, d, c#, f, d,
e b/ a/ g b e2 | c#, d, e, d, c#, e,
f C#/ b/ a C# f2 | d, e, f, e, d, f,
g D/ C#/ b D g b | e, f, g, f, e, g,
% 13. The full call in D.
d a/ g/ f a D2 | f, c#, d, c#, b,, d,
C# b a g f e | a,, e, f, g, a, g,
f/ e/ d/ c#/ d e f g | d, g, f, g, d, e,
a2 = g f e | f, d, c#, e, d, c#,
d r3 g/ f/ e/ d/ | d,/ f,/ e,/ d,/ a,,/ b,,/ c#,/ d,/ e, g,
e/ g/ f/ e/ b, c# d e | e, a,, g,, e,, f,, g,,
f/ a/ g/ f/ c# d e f | a,, b,, c#, f, e, d,
g/ b/ a/ g/ f/ e/ d#/ e/ f2 | e, f, a, g, f, d#,
% 21. The first shadow.
g d#/ e/ e d# g b | e, b,/ a,/ g, b, e2
f g b e d#2 | d# c b, a, g, f,
b, c b, d# e f | g,/ f,/ e,/ d#,/ e, f, g, a,
f2 d#/ e/ f/ e/ d#2 | b,2 = a, g, f,
e d b, e g e | e,/ g,/ f,/ e,/ d,/ e,/ c,/ d,/ e,/ f,/ g,/ e,/
c d e d f e | a,,/ c,/ b,,/ a,,/ g,,/ a,,/ f,,/ g,,/ a,,/ b,,/ c,/ a,,/
d e f e g f | b,,/ d,/ c,/ b,,/ a,,/ b,,/ g,,/ a,,/ b,,/ c,/ d,/ b,,/
e f g a g C | c,/ e,/ d,/ c,/ b,,/ c,/ a,,/ b,,/ c,/ d,/ e,/ c,/
% 29. The bells turn downwards.
D g/ a/ b g d2 | b,, e, g, e, f, d,
e f g a b C | c, d, e, f, g, a,
b/ C/ D/ E/ D C b a | g, f, b, a, g, f,
g2 = a b g | e, g, e, fn, e, b,,
% 33. In C.
c g/ fn/ e g C2 | c, e, g, e, a, e,
b a g fn e d | g, fn, e, d, c, b,,
e/ d/ c/ b,/ c d e fn | c, e, a,, b,, c, d,
g2 = fn e d | e, g, e, a, g, b,,
e/ d/ e/ f/ g d b, d | g,, c,/ b,,/ b,, d, g,2
d e/ f/ a C D E | f, e, d, c, b,, a,,
D b E C b g | b,,/ a,,/ g,,/ f,,/ g,, a,, b,, c,
f2 f/ g/ a/ g/ b f | d,2 = c, b,, a,,
% 41. The tune from the prelude.
g/ b/ a/ g/ d/ e/ f/ g/ a/ b/ C/ a/ | g,, c, g, d, f, a,
b E b D C E | g,/ b,/ a,/ g,/ d,/ e,/ f,/ g,/ a,/ b,/ c/ a,/
G2 F E D C | g, e, a, g, f, a,
b a g/ f/ e/ d/ c/ d/ e/ f/ | g, f, e, g, a, e,
g2 f/ e/ d/ c/ b,/ a,/ g,/ f,/ | e, b,, a,, b,, g,, b,,
e,2 a, d/ c/ b, d | c, g,, d, b,, d, b,,
f g f e d b, | b,,/ d,/ c,/ b,,/ a,,/ b,,/ g,,/ a,,/ b,,/ c,/ d,/ e,/
g D/ C/ b D G2 | g, b, d g e c
% 49. The hand that entered last gets the first word now.
F E D C b a | d c b, a, g, f,
b/ a/ g/ f/ g a b C | g, e, g, d/ c/ b, d
D2 = C b a | g2 f e d c
g f g/ a/ b/ a/ g C | b, a, b,/ a,/ g,/ f,/ g, a,
b g f/ g/ a/ b/ D E | b, c d3 c
g a b g D G | b, a, g, b,, f, e,
F E D C b/ a/ g/ a/ | d, g, f, a, d, d,,
g6 | g,,6
"""
def build():
    pre=dict(title='The swallows',meter=(6,8),style='running',bpm=104,voices=copy(P,6,'f'),
        listen=32,note='The eight notes at the very beginning of the day come back on G. At the last exchange the left hand flies two octaves below the right.',
        entries=[(0,0,'First flight'),(12,1,'Below'),(18,0,'In E'),(31.5,0,'Through D'),(36,1,'Answer'),
            (48,1,'Alone'),(54,0,'In the minor'),(60,1,'From below'),(72,1,'In C'),(93,1,'Two octaves'),(96,0,'Above')],
        curves=[(0,102,61),(4,106,59),(10,109,63),(14,105,56),(21,109,60),(23,96,52),
             (24,101,53),(31,103,57),(36,107,62),(41,106,59),(46,97,56),(48,99,49),
             (54,106,58),(61,109,55),(66,107,61),(70,98,48),(72,101,52),(75,104,59),
             (82,109,64),(88,103,57),(93,106,58),(96,109,64),(101,111,68),(109,108,62),
             (114,103,58),(118,91,52)])
    fug=dict(title='Two horns',meter=(3,4),style='dance',bpm=94,voices=copy(F,6,'f'),
        listen=48,note='Two horns call from opposite hills. At the end the second sets off a beat into the third bar of the first call. Both get to sing every note.',
        entries=[(0,0,'First call'),(12,1,'Answer'),(24,0,'Uphill'),(36,0,'In D'),
            (60,1,'In E minor'),(84,0,'Downhill'),(96,0,'In C'),(108,1,'Reply'),
            (120,0,'The swallows'),(123,1,'Below'),(141,0,'First horn'),(148,1,'Second horn')],
        curves=[(0,94,62),(5,96,60),(11,91,53),(12,94,58),(22,97,58),
             (24,94,55),(34,99,64),(38,96,61),(45,92,53),(48,87,48),(54,96,56),
             (59,90,51),(60,91,56),(71,88,52),(72,92,48),(80,97,56),(85,98,61),
             (92,93,54),(96,95,61),(103,98,58),(108,94,56),(117,91,51),
             (120,96,58),(126,99,64),(135,96,53),(140,89,51),(141,94,63),
             (146,96,58),(148,98,63),(153,97,59),(159,93,55),(162,90,63),(165,75,58)])
    return pre,fug

if __name__=='__main__':
    pre,fug=build()
    def notes(w,i,q,n):
        return [(t-q,d,p) for t,d,p in w['voices'][i] if t>=q][:n]
    for w,i,q,shift in [(pre,1,12,-12),(pre,1,93,-24),(pre,0,96,0),(fug,0,120,0),(fug,1,123,-12)]:
        assert notes(w,i,q,8)==[(t,d,p+shift) for t,d,p in notes(pre,0,0,8)]
    for i,q in [(0,141),(1,148)]:
        original=[(t,d,p-12*i) for t,d,p in fug['voices'][0] if t<12]
        assert notes(fug,i,q,len(original))==original
