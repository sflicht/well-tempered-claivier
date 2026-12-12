"""XVIII • The three knocks.

A finger gives three knocks. In the prelude they travel down through
the floor. In the fugue the door opens on the other side of the beat.

Written in A minor for the copyist. Lower each part a semitone, as a
singer might, so that the sounding pitch and key of both are G♯ minor.
Each line is a bar, voices from the top down. Suffixes count sixteenths.
"""
import re

def play(text, width):
    parts=[]
    for j,line in enumerate([s for s in text.splitlines() if s.strip() and not s.startswith('#')]):
        rows=line.split('|')
        if not parts: parts=[[] for _ in rows]
        assert len(rows)==len(parts)
        for i,row in enumerate(rows):
            tick=0
            for word in row.split():
                a=re.fullmatch(r'([a-g][#b]?[2-6]|-)(\d*)',word)
                assert a,(j+1,i,word)
                key,length=a.groups()
                n=int(length or 1)
                if key!='-':
                    p=12*(int(key[-1])+1)+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[key[0]]
                    parts[i].append(((j*width+tick)/4,n/4,p+key.count('#')-key[1:-1].count('b')-1))
                tick+=n
            assert tick==width,(j+1,i,tick,row)
    return parts

P="""
# I. The gesture in the right hand. First interruption, then answer.
a4 - a4 - a42     | a3 e3 c3 e3 a2 e3
f52 e5 d5 c5 b4   | d32 c32 e32
a4 c5 b4 a4 g#4 a4 | f32 d32 e32
b42 - e4 g#4 b4   | e3 b3 g#3 e3 d32
c52 b4 a4 e52      | c3 - c3 - c32
d5 c5 b4 a4 g4 f4 | b22 g32 b32
e4 g4 c5 b4 a4 g4 | c42 e42 f42
f#4 a4 d5 c5 b4 a4 | d42 f#42 g42
# A chain of sixths across the C-major cadence.
g42 f4 e4 d4 c4    | e42 c42 b32
b3 d4 g4 f4 e4 d4 | g32 b32 c42
e4 g4 f4 e4 d4 c4 | c32 a32 b32
b32 - d4 g4 b4     | g3 d3 b2 d3 g22
c52 b4 a4 g4 f4    | e32 g32 b22
e4 f4 g4 a4 b4 c5 | c32 e32 g32
a4 c5 b4 a4 g4 f4 | f32 d32 b22
e4 g4 c5 b4 d5 b4 | c3 e3 a3 f3 g3 g2
c52 - g4 e4 c4    | c32 -4
# II. The left hand starts again, in the relative major.
e4 g4 c5 e5 g5 e5 | c4 - c4 - c42
c5 e5 d5 c5 b4 a4 | a32 b3 a3 g3 f#3
g4 b4 a4 g4 f#4 g4 | e32 c42 d42
a42 - d4 f#4 a4    | d3 a3 f#3 d3 c32
b4 e5 d#5 c#5 b4 a4 | b2 - b2 - b22
g4 b4 e5 g5 f#5 e5 | e3 b3 c4 b3 a32
d#52 e54            | b3 a3 g3 f#3 e3 g3
e52 d#52 f#52      | a3 g3 b3 a3 b3 b2
e52 - b4 g4 e4     | e32 -4
# III. One chromatic step over the bass gives the knock a different sense.
g#4 b4 e5 d5 c5 b4 | e3 - e3 - e32
c5 e5 a5 g5 f5 e5 | a32 f32 a32
d5 f5 e5 d5 c52    | b32 g#32 a32
f52 e52 d52        | d3 a3 c4 d4 b3 g#3
c52 b4 a4 g#4 a4  | a3 e3 d3 f3 e3 c3
b42 - e5 b4 g#4    | e32 -4
a4 - a4 - a42     | c3 e3 a3 c4 f3 a3
f52 e5 d5 c5 b4    | d4 f4 c4 e4 a3 g#3
c52 b4 a4 f52     | a3 - a3 - a32
e5 d5 c5 b4 a4 g4  | g#32 a32 c#32
f4 a4 d5 c5 b4 a4 | d32 f32 d32
g#4 b4 e5 d5 c5 b4 | e32 g#32 a32
a4 c5 f5 e5 d5 c5 | f32 a32 f32
d5 b4 g#5 f5 e5 d5 | d32 b22 g#22
c5 e5 a52 g#5 f#5 | a2 e3 c4 b3 e32
e52 d5 c5 b4 a4   | c32 f32 d32
a42 c52 b4 a4     | c3 b2 a2 c3 d3 f3
g#42 b4 a4 g#4 b4 | e3 - e3 - e32
a46                | a26
"""

F="""
# 1. Bare, then answered on the dominant. The third blow swings the
# door through a minor sixth. The tail keeps climbing a third too far.
a42 -2 a42 -2 a44 f54     | -16 | -16
e52 d52 c52 b42 a44 e44   | -16 | -16
f42 g42 a42 b42 c54 b42 a42 | -16 | -16
g44 -2 b42 e52 d52 e54 | e42 -2 e42 -2 e44 c54 | -16
f#54 e52 d#52 b42 g4 a4 f#42 d#42 | b42 a42 g42 f#42 e44 b34 | -16
e42 f#42 g4 a4 b4 a4 b44 a42 g42 | c42 d42 e42 f#42 g44 f#42 e42 | -16
# 7. The two high parts send the tail back into A.
a42 b42 c52 d52 e52 f52 e52 d52 | f44 e42 f42 c42 d42 e44 | -16
# 8. Bass subject.
c54 b42 a42 e54 d54       | e42 -2 e42 -2 c54 a44 | a32 -2 a32 -2 a34 f44
b44 c52 d52 c52 a4 b4 g#42 b42 | g#42 f42 e42 g#42 a42 f42 e44 | e42 d42 c42 b32 a34 e34
a42 b42 c52 d52 e52 f52 d52 c52 | c42 c4 b3 -2 g42 g44 g42 a42 | f32 g32 a32 b32 c44 b32 a32
# 11. The three high turns crack into running notes. The bass keeps
# only the leap, each time falling back a step.
b4 c5 d5 b4 c52 g42 a4 b4 c5 a4 b42 a42 | d44 e44 c44 d44 | g34 c44 f34 b34
g4 a4 b4 g4 a42 e42 f4 g4 a4 f4 g42 d42 | b34 c44 a34 b34 | e34 a34 d34 g34
# 13. Relative major, alto subject. A different sixth.
e44 -2 g42 c52 b42 c52 f52 | c42 -2 c42 -2 c44 a44 | c34 e34 a34 f34
d54 c52 b42 g42 e4 f4 d42 b32 | g42 f42 e42 d42 c44 g34 | g32 d32 e32 g32 e32 c32 b22 g22
c42 d42 e42 f42 g44 f42 e42 | a32 b32 c42 d42 e44 d42 c42 | -8 c34 b22 a22

# 16. F turns the subject upside down. The bass can at last breathe.
f44 c52 a42 c52 bb42 a42 c52 | a32 -2 a32 -2 a34 f44 | f32 -2 f32 -2 f34 a24
d52 e52 f52 g52 a54 g52 e52 | f42 -2 d42 -2 c44 -4 | bb22 c32 d32 e32 f34 c44
d52 c52 bb42 a42 g4 a4 bb4 g4 a42 c#52 | -16 | bb32 a32 g32 f32 e34 f32 g32

# 19. The knock from within. Only the ending is new. A pair of
# falling suspensions saves the low D for the last possible moment.
d54 a42 f42 d52 c52 d54 | d42 -2 d42 -2 d44 bb44 | f32 d32 f32 d32 bb28
e54 d52 c#52 a42 f4 g4 e42 c#42 | a42 g42 f42 e42 d44 a34 | c#32 c#32 f32 g32 f32 d32 c#34
d42 e42 f42 g42 a44 g42 f42 | bb32 c42 d42 e42 f44 e42 d42 | -8 d32 f32 c#32 bb22
f42 e44 d44 c#44 d42 | bb34 a34 g34 a34 | g24 f24 e24 a22 f32
d42 c42 bb32 d42 c#4 d4 e4 d4 c#42 e42 | bb32 a32 g34 e34 g34 | g32 e32 g22 bb22 a24 a24
d48 -8 | f38 -8 | d34 -4 d32 -2 d32 -2

# 25. Before the second voice has finished knocking the first has
# begun. The intervals of the tail fit together in a new order.
-4 f42 -2 f42 -2 f44 | -12 a32 g32 | d34 bb34 a32 g32 f32 e32
d54 c52 bb42 f42 e42 f42 e42 | f34 e34 d34 -4 | d34 a24 bb22 c32 d32 e32
d44 a34 bb32 c42 d42 e42 | -16 | f32 e32 d34 g34 f32 c32
f44 e42 d42 c44 b34 | a34 c44 e34 g#34 | d34 c34 a24 e24
# 29. Unwinding the turns. F becomes F sharp, then G sharp opens the tonic.
c44 e4 f4 g4 e4 a44 f4 g4 a4 g4 | e32 f32 g34 f32 a32 d32 f32 | a24 c34 d34 -4
b44 g4 a4 b4 g4 c54 a4 b4 c5 a4 | g32 b32 e32 g32 a32 e32 f#32 a32 | e34 -4 c34 -4
d54 b4 c5 d5 b4 e52 d52 c52 b42 | b32 d42 g32 b32 c42 b32 a32 g#32 | g34 -4 a34 e34

# 32. The upper voice and the bass arrive together. The same series
# of notes, the lower hand counting at half the speed.
a42 -2 a42 -2 a44 f54 | c42 d42 c42 b32 c42 b32 d44 | a24 -4 a24 -4
e52 d52 c52 b42 a44 c44 | e44 e42 d42 c44 a34 | a28 f38
e42 g42 a42 b42 c54 d52 b42 | g32 c42 f44 e42 g42 f42 d42 | e34 d34 c34 b24
c54 b42 c52 d52 b42 g#42 b42 | e44 d42 e42 g#44 e42 d42 | a28 e28
a44 g4 a4 b4 a4 c52 b42 a42 g42 | c44 b34 a34 f42 d42 | f24 g24 a24 b24
e4 f4 g4 f4 e42 g42 g42 f42 e42 c42 | g34 c44 d44 a34 | c38 b24 a24
# 38. The last three knocks leave out the sixth.
f44 e44 d44 c42 b32 | a34 c44 f34 a34 | d34 c34 b24 a24
b34 e44 f42 a42 b42 d52 | g#34 a34 b32 c42 g#44 | e34 c34 d32 f32 e34
c52 -2 c52 -2 c54 b44 | e44 f44 e44 d44 | a24 a24 e24 g#24
a416 | c#416 | a216

"""

def build():
    pre=dict(title="Three knocks",meter=(3,8),bpm=65,voices=play(P,6),style="running",
        entries=[(0,0,"Three knocks"),(6,1,"Reply"),(25.5,1,"Below"),(48,0,"Return"),(64.5,1,"The last word")],
        curves=[(0,62,56),(6,66,60),(15,68,60),(22.5,65,55),(24,56,51),(25.5,65,61),
                (31.5,67,64),(36,62,56),(37.5,57,49),(39,64,56),(42,68,64),(46.5,61,53),
                (48,65,57),(54,68,62),(60,66,69),(63,63,59),(64.5,57,53),(66,48,45)],
        note="Three taps with one finger. By the time the left hand takes them over, the right hand is already singing.")
    fug=dict(title="From inside",meter=(4,4),bpm=88,voices=play(F,16),style="singing",
        entries=[(0,0,"Subject"),(12,1,"Answer"),(28,2,"Bass"),(48,1,"In the relative major"),
                 (60,2,"Contrary motion"),(72,1,"Subdominant"),(94,2,"Bass"),
                 (97,0,"Overlap"),(124,0,"Return"),(124,2,"Augmentation"),(156,0,"Afterthought")],
        curves=[(0,85,56),(12,88,59),(28,89,62),(40,93,64),(48,86,56),(58,83,52),(60,89,60),
                (68,91,66),(72,88,62),(80,84,57),(88,82,61),(92,71,44),(94,84,47),
                (104,87,55),(112,91,60),(121,94,67),(124,88,65),(134,89,69),
                (143,86,63),(149,82,58),(154,81,64),(156,73,54),(160,61,46)],
        note="The treble and the bass finally knock together. One counts twice as slowly as the other. Follow the low hand through the whole answer.")
    # Tie the high E over bar 22. The bass slips out from under a
    # consonance. Its seventh settles as the next suspension is prepared.
    top=fug['voices'][0]
    j=top.index((84,.5,64))
    assert top[j-1]==(83.5,.5,64)
    top[j-1:j+1]=[(83.5,1.,64)]
    return pre,fug

if __name__=="__main__":
    from proof import scan
    for piece in build():
        errors,wide=scan(piece,True)
        assert not errors and not wide
