"""XVII. A song with a wide leap, then a fugue with a long wait.

The note names are read in A flat. A leading n cancels the signature.
After the octave, lengths count sixteenths. A bare pitch is an eighth.
In each row the staves run from top to bottom, | separates entire bars.
"""
import re

def _voice(text, beat):
    time=0
    out=[]
    for i,bar in enumerate(text.strip().split('|')):
        for token in bar.split():
            if token.startswith(('-', '_')):
                d=int(token[1:])
                if token.startswith('_'):
                    t,l,p=out[-1]
                    assert t+l==time/4
                    out[-1]=t,l+d/4,p
            else:
                sign,name,octave,duration=re.fullmatch(r"([nb]?)([abcdefg])(\d)(\d*)",token).groups()
                pitch=12*(int(octave)+1)+dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[name]
                if sign=='b' or not sign and name in 'abde':pitch-=1
                d=int(duration or 2)
                out.append((time/4,d/4,pitch))
            time+=d
        assert time==(i+1)*beat,(i+1,bar,time-i*beat,beat)
    return out

def _parts(text,beat):
    table=[s.split('/') for s in text.splitlines() if s.strip()]
    return [_voice('|'.join(staff),beat) for staff in zip(*table,strict=True)]

# Siciliana. The first phrase is a question. Its sixth is answered below.
_P="""
c53 b41 a4 f5 e5 d5 / -12 / a3 e3 c4 d4 a3 f3
c54 a4 b43 c51 b4 / -12 / a3 c4 f3 g3 b3 g3
e53 d51 c5 a5 g5 f5 / -12 / c3 g3 e3 f3 c4 d4
g54 e5 f53 g51 a5 / -12 / e4 g3 c4 d4 a3 f3
g54 f51 e51 f5 d5 b4 / -12 / e34 c4 d4 b3 g3
c54 b41 a41 b4 g4 e4 / -12 / a34 f3 g3 e3 c3
f44 e41 d41 e4 c4 a3 / -12 / d34 b2 c3 a2 f2
b33 a31 b3 d4 c4 b3 / -12 / g2 e3 g3 b2 c3 g2
c44 d41 e41 c53 b41 a4 / -12 / a2 e3 c3 f3 e3 c3
b43 a41 g4 a4 f4 nd4 / -12 / nd3 b2 e3 c3 a2 f2
e43 f41 g4 b4 a4 g4 / -12 / g2 e3 c3 nd3 f3 b2
a43 g41 f4 e44 nd4 / -12 / c3 a2 b2 g3 f3 b2
e46 _2 f4 g4 / -12 / e33 nd31 e3 g3 nd3 e3
a44 g41 a41 b43 a41 g4 / -12 / f3 c3 f3 nd34 e3
c54 b41 a41 g4 a4 b4 / -12 / a3 e3 f3 c3 f3 g3
a44 g41 f41 -6 / -12 / c43 b31 a3 f4 e4 d4
-4 c5 d54 c51 b41 / -12 / c44 a3 b3 f3 g3
c54 d51 ne51 f54 ne51 d51 / -12 / a3 ne3 g3 f34 b3
c54 b41 a41 b4 g4 a4 / -12 / a3 ne3 f3 d3 b2 c3
g43 f41 g4 ne44 g4 / -12 / ne3 c3 b2 c3 g3 ne3
a44 g41 f41 b4 g4 ne4 / -12 / f3 c3 d3 b2 d3 c3
f46 _2 g4 a4 / -12 / f23 g21 a2 d3 b2 c3
b44 a41 g41 c54 b41 a41 / -12 / d3 b2 b3 e3 c3 c4
d54 c51 b41 e54 d51 c51 / -12 / f3 d3 d4 c4 e3 e4
f53 e51 d5 c5 b4 a4 / -12 / d4 c4 b3 e3 d3 c3
g44 f41 e41 b43 a41 g4 / -12 / b2 e3 c3 d3 b2 e3
c53 b41 a4 f5 e5 d5 / -12 / a2 e3 c3 d3 a3 b3
e54 d51 c51 d5 b4 g4 / -12 / c4 g3 a3 b3 g3 e3
c54 b41 a41 f54 e51 d51 / -12 / a34 c4 d4 a3 f3
e54 d51 c51 f44 g4 / -12 / c34 a2 d3 b2 e3
a46 _2 g4 f4 / c43 b31 a3 f4 e4 d4 / a24 c3 d3 e3 f3
e44 g4 a44 g41 f41 / c46 c44 b3 / a34 c3 f34 d3
g43 f41 e4 a44 g4 / b36 e46 / e3 g3 e3 c34 e3
a412 / c412 / a212
"""
# In the last third of the fugue the lowest voice finds the subject at
# half speed. Only after a whole bar do the other hands answer.
_F="""
-16 / a36 g3 a3 c4 b3 a3 / -16 / -16
-16 / f44 e4 d4 c4 b3 a3 g3 / -16 / -16
e46 nd4 e4 g4 f4 e4 / a34 c4 b31 a31 g3 e3 nd3 g3 / -16 / -16
c54 b4 a4 g4 f4 e4 nd4 / a33 b31 g3 f3 e3 nd31 e31 c4 b3 / -16 / -16
e44 g41 f41 g41 a41 b44 c51 b41 a41 g41 / g3 c4 b34 g33 f31 e3 c3 / -16 / -16
a4 g41 f41 f43 e41 e44 d44 / f3 g3 b34 g3 c4 b34 / -16 / -16
c46 b3 c4 e4 d4 c4 / e34 c3 e3 a32 g3 b3 f3 / a26 g2 a2 c3 b2 a2 / -16
a44 g4 f4 e4 d4 c4 b3 / a34 b34 g34 f3 d3 / f34 e3 d3 c3 b2 a2 g2 / -16
c44 d41 e41 f41 g41 a44 g4 f4 / e34 b34 c44 b34 / a24 g24 f24 g2 b2 / -16
e46 f41 e41 d46 e41 d41 / g3 c4 b3 a3 f3 b3 a3 g3 / c34 e3 c3 b24 d3 b2 / -16
c44 b3 a3 f46 e4 / -16 / a2 c3 e3 c3 d34 b2 g2 / -16
ne4 f4 g4 ne4 f44 ne44 / -8 a34 g34 / c34 b2 c3 f34 c34 / -16
f46 ne4 f4 a4 g4 f4 / a34 c4 b31 a31 f3 c4 b3 a3 / f24 -12 / -16
d54 c5 b4 a4 g4 f4 ne4 / b33 c41 a3 g3 f3 ne31 f31 d4 c4 / -16 / -16
f42 e42 -12 / a3 g3 e34 g34 f3 a3 / c36 nb2 c3 e3 d3 c3 / -16
-16 / f44 e4 d4 c4 b3 a3 g3 / a34 g3 f3 e3 d3 c3 nb2 / -16
g46 f4 e44 d44 / e44 d4 c4 b36 g3 / c34 b2 a2 g24 b24 / -16
c48 _2 b3 a3 b3 / a38 f34 c3 b2 / a23 b21 c3 a2 d34 f2 g2 / -16
d44 c4 b3 f46 e4 / f34 g34 a34 b34 / b24 e34 d34 b24 / -16
g44 f41 e41 d41 c41 nd44 -4 / b34 a34 f34 nd34 / e34 f34 b24 b24 / -16
g44 b43 a41 g4 f41 g41 a4 g4 / b34 g3 f3 b34 c44 / e36 nd3 e3 g3 f3 e3 / -16
-16 / e44 nd4 c4 b3 a3 g3 f3 / c44 b3 a3 g3 f3 e3 nd3 / -16
a46 g4 a4 c5 b4 a4 / c46 b3 c4 e4 d4 c4 / c34 f3 g3 f3 a2 b2 c3 / -16
f54 e5 d5 c5 b4 a4 g4 / d44 c4 b3 a3 g3 f3 g3 / f34 c3 d3 f3 b2 d3 e3 / -16
a44 b41 c51 d51 e51 f54 e5 d5 / c44 e44 a44 g4 f4 / a24 e3 c3 d34 e3 b2 / -16
c54 b4 a4 g44 f4 e4 / e44 d4 c4 b34 a3 g3 / c34 g2 c3 e34 f3 c3 / -16
f44 d4 c4 b34 e44 / a34 f34 g34 b3 g3 / f34 b24 e34 g3 e3 / -16
d44 c4 b3 c48 / b34 a3 g3 a38 / b24 f3 b2 -8 / -16
-16 / -16 / -16 / a212 g24
c46 e4 d44 c44 / e34 a34 f34 a34 / -16 / a24 c34 b24 a24
a44 g4 f4 b46 a4 / c44 b3 a3 e44 f44 / -16 / f38 e34 d34
_2 g4 _2 f4 _2 e4 g44 / c44 d44 c44 b34 / -16 / c34 b24 a24 g24
c53 b41 a4 f5 e54 d5 c5 / e44 f44 c44 f44 / -16 / a24 d34 c34 b24
b44 a4 g4 f44 e44 / d44 c4 b3 a34 g34 / -16 / b24 c3 e3 f34 c34
f44 g4 a4 b46 g4 / a34 b3 c4 d44 e44 / -8 g38 / f34 b2 a2 e38
a416 / c416 / e316 / a216
"""

def build():
    pre=dict(title='Two breaths',meter=(6,8),bpm=86,style='singing',
        voices=_parts(_P,12),
        entries=[(0,0,'The sixth'),(45,2,'Below'),(78,0,'Return'),(90,1,'Inside')],
        note='The right hand falls two steps and leaps up a sixth. Listen for the left hand taking the whole phrase before the other has finished.',
        curves=[(0,84,56),(10,88,61),(21,87,52),(29,91,60),(36,81,52),
                (43,85,58),(45,82,54),(52,87,64),(62,87,55),(66,81,49),
                (74,92,65),(78,84,58),(89,82,56),(90,79,52),(97,78,55),(99,69,48)])
    fug=dict(title='The last to wake',meter=(4,4),bpm=78,style='singing',
        voices=_parts(_F,16),
        entries=[(0,1,'First voice'),(8,0,'Answer'),(24,2,'Tenor'),
                 (48,0,'F minor'),(56,2,'C minor'),(80,2,'Dominant'),
                 (88,0,'Home'),(112,3,'Augmentation'),(128,0,'The sixth')],
        note='A fourth voice waits twenty-eight bars to begin. It sings the subject at half speed, and the prelude comes back above it.',
        curves=[(0,78,56),(8,79,58),(20,82,57),(24,79,61),(32,82,63),
                (43,78,53),(47,72,51),(48,77,58),(55,79,54),(56,76,57),
                (66,81,60),(75,82,63),(80,78,60),(88,80,62),(97,83,65),
                (104,80,59),(110,68,52),(112,72,55),(119,76,57),(124,79,61),
                (128,76,58),(134,75,54),(138,71,56),(140,59,50)])
    return pre,fug

if __name__=='__main__':
    for score,bars in zip(build(),(34,36)):
        v=score['voices']
        n,d=score['meter']
        assert max(t+l for line in v for t,l,p in line)==bars*n*4/d
        assert all(any(u==t for u,l,p in v[i]) for t,i,label in score['entries'])
        print(score['title'],sum(map(len,v)))
    pre,fug=build()
    opening=[(112+2*t,2*d,p-12) for t,d,p in fug['voices'][1] if t<8]
    assert opening==[r for r in fug['voices'][3] if r[0]<128]
    song=[(128+t,d,p) for t,d,p in pre['voices'][0] if t<2]
    assert song==[r for r in fug['voices'][0] if 128<=r[0]<130]
