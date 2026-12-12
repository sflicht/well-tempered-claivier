"""V. D major. A neighbour picking up the tune from the last house.
The signature supplies F and C sharp. n cancels C. x is G sharp,
l is A sharp and z D sharp. Read in eighths, / for sixteenths.
"""
import re
def parts(text,octaves,beats):
    pc=dict(c=1,n=0,d=2,z=3,e=4,f=6,g=7,x=8,a=9,b=11,l=10)
    voices=[[]for o in octaves]
    t=0
    for row in text.splitlines():
        row=row.partition('%')[0].strip()
        if not row:continue
        for cell,v,o in zip(row.split('|'),voices,octaves,strict=True):
            q=t
            for k,comma,n in re.findall('([a-zA-Z^])(,*)([0-9]+|/|)',cell if cell.strip() else 'r'+str(beats)):
                d=.25 if n=='/' else int(n or 1)/2
                if k=='^':
                    a,b,p=v[-1]
                    assert a+b==q
                    v[-1]=a,b+d,p
                elif k!='r':v.append((q,d,12*(o+1+k.isupper()-len(comma))+pc[k.lower()]))
                q+=d
            assert q==t+beats/2,(t/(beats/2)+1,cell,q-t)
        t=q
    return voices

P="""
% A D after each pair. Every other bell hangs a little higher.
afD geD faD eaC        | d3 b,eg f3 a,3
Daf Dbg Caf bge        | d3 b,2e a,2d g,2g,
afD geD faD eaC        | d2f e2g f2b a3
D2C b2a g2f e3         | fda gdf egd a,ca,
% In A. The bell moves.
fda eca dba cea        | d3 c3 b,2f a,3
b/ a/ xb Cae xbf e2d   | x,2e a,2c e2d e2b,
c3 r3 b2C D2b          | a,ec adf xea bde
C2b a2f x2a b2x        | a,ex fcd ebf ebe
a3 r3 r6               | a,2c e2d c2x a2g
% Invert the order of the hands. Three chimes on D.
f2a b2g a2f e2b        | dfd dbe dfa ceb,
C2b a2g f2e d2c        | efb, cae db,g fda,
d2f b2a g2f e2d        | fda gdf ebd eaf
c2b, c2d e2f g2e       | a,eg, a,eb, cea, e,b,c
f3 r6 a2f              | dfa Dbg eaf fdf
% A cloud in B minor. The last third of IV comes through.
g2e f2d e2c d2b,       | b,b,c dff cea, b,dg,
l,2b, c2l, b,3 r3      | f,ce f,cf, b,db, fdb
bfg efd cfl b2a        | d2e cfb, f2f d2c
gde cdb, fda aCE       | efg a,fg, d2f a,2c
% Let the first six notes of IV out into the light.
A2 F G2 E F2 D E/ F/ G E | d3 b,2g f3 cec
Daf Dbg Caf bge        | d3 b,2e a,2d g,2g,
afD geD faD eaC        | f2d e2g d2f a,3
D2C b2a g2f e3         | fda gdf egd a,ca,
fda fda D3 ^3              | d3 d,3 d6
"""
def prelude():
    return dict(title='Weekday bells',meter=(12,8),bpm=121,style='running',
        voices=parts(P,[4,3],12),
        entries=[(0,0,'Bells'),(24,0,'In A'),(54,1,'In the left hand'),
                 (84,0,'B minor'),(108,0,'From the previous prelude'),(120,0,'Bells')],
        note='A high D rings after every two notes. Later the low hand begins with it. The opening of IV comes back on the very next key, in the major.',listen=19,
        curves=[(0,114,59),(8,122,65),(24,119,59),(36,125,64),(47,118,56),(53,115,51),
            (56,119,59),(67,125,61),(79,121,54),(84,114,49),(93,118,55),(100,126,61),
            (106,113,53),(109,114,56),(116,122,63),(125,127,69),(130,114,60),(135,93,48)])

# The written turn on top of the leap is deliberately quick.
# In bar 56 the left hand takes it in contrary motion.
F="""
% 1. The right hand goes out first and has a bar to turn round.
d a/g/f eaC           |                    |
Dfa DCb               |                    |
a g/f/e dec           |                    |
d2e fae                |                        |
% 5. A step or two down in the right hand, and a little spring up.
c2e dbe               |                    | a, e/d/c b,ex
cax fed                |                        | ace axf
c2d cde                |                        | e d/c/b, a,b,x,
c2d exa                |                        | a,2f cec
% 9. The countersubject begins at the top and passes to the left hand.
a2b Caf               |                    | f2g adb
g2a bgf                |                        | e2f gea
fga d2c               |                    | def b,2a,
d2a f2a                |                        | fga d2c
% 13. A second statement. The newly arrived middle voice has the answer.
F2 A G E E             | d a/g/f eaC            | d2r4
F3 FED                 | Dfa DCb                |
C2E FGE                | a g/f/e dec            |
F2G A2E                | d2e fag                | r3 f2c
% 17. At last the left hand plays in D. The top part falls away.
                       | f2a gfe                | d a/g/f eaC
                       | f3 fed                 | Dfa DCb
                       | c2e fge                | a g/f/e dec
                       | f/g/af e2d             | d2d ca f
% 21. Turn into G. C natural.
b3 ^ag                 | g2f e2d                | g2d n2b,
a3 ^gf                 | f2e d2c                | f2c b,2a,
g3 ^fe                 | e2d n2b,               | e2b, a,2g,
f2g a2f                | d2e d3                 | d2n/ e/ f2d
% 25. In G.
g D/N/b aDF            |                        | b,2g fdd
GbD GFE                |                        | b,db, g,a,n
D N/b/a gaf            |                        | g2f ead
g3 r3                  |                        | g2e dgb,
% 29. A little halt in the relative minor.
f2g afe                | d2e fdc                | b,2e d2e
d2e fdc                | b,2c db,a,             | g,2e b,2c
b,2c db,a,             | g,2a, b,g,f,           | e,2a, g,2a,
b,3 ^l,2               | f,6                    | d,3 f,3
% 33. The third falls. Answer the B minor voice a fourth higher.
                       | b, f/e/d cfl           | b,,2b, f,3
                       | bdf blx                | d2d b,f,b,
                       | f e/d/c b,cl,          | d2a, b,f,f,
                       | b,2d fge               | b,2b, d2n
e b/a/g fbZ            |                        | g2e z2b,
Egb EDN                |                        | e2d g2a
b a/g/f efz            |                        | g2d naf
e3 ^fe                 |                        | e2g a2e
% 41. Four lengths of rope. The top notes hang over the second beat.
a3 ^gf                 | c2e d2c                | a,2c b,2a,
b3 ^a2                 | d2f e3                 | b,2d c3
C3 ^ba                 | e3 f2e                 | c2e d2c
D3 ^Cb                 | f2a e2f                | d2f e2d
C2b abC                | e2d cde                | a,2b, fda
b2a xab                | d2c b,cd               | d2a, ea,x,
a3 r3                  | c3 r3                  | a,3 c2d
% 48. Turn the bell upside down.
                       | a d/e/f gdb,           | f2d eb,g,
                       | a,fd a,b,c             | f,db, a,g,f,
                       | d e/f/g agb            | b,2e ceb,
D2C b2a                | a2e f2e                | f2c d2c
g2f e2d                | e2d c2b,               | e2b, c2d
c2d efg                | a,2b, cb,e             | a,2g, cde
a3 r3                  | f2e d3                 | d2c b,3
% 55. The entire inverted subject at a distance of nine eighths.
d a/g/f eaC            |                        | d2d c2a,
Dfa DCb                |                        | d3 b e/f/g
a g/f/e dec            |                        | aec b,ge
d3 r3                  |                        | b,cd e f/g/a
% 59. The third voice rejoins after the two hands have crossed paths.
D C E D3               |                        | baC b3
a2f g2e                | f2d b,2c               | d2d e2a,
f/g/af e/d/ce          |                        | d2d c2c
D3 ^Cb                 | f2d e2d                | d2b, a2b,
a D F E2 C             | f2d e2g                | d3 a3
D6                     | f6                   | d6
"""
def fugue():
    return dict(title='Over the hedge',meter=(6,8),bpm=102,style='dance',
      voices=parts(F,[4,4,3],6),
      entries=[(0,0,'Out'),(12,2,'In A'),(36,1,'The middle voice'),
               (48,2,'In D'),(72,0,'In G'),(96,1,'In B minor'),(108,0,'In E minor'),
               (120,0,'The bells'),(141,1,'Turned over'),(162,0,'Return'),
               (166.5,2,'In the other direction')],
      note='The tune comes back in bar 55. A bar and a half later, before it has finished, the left hand sets off with the whole tune upside down.',listen=55,
      curves=[(0,104,54),(7,109,60),(12,106,53),(18,108,59),(27,111,62),
              (35,104,54),(38,107,62),(48,106,57),(53,111,60),(60,106,59),
              (68,108,63),(72,110,67),(79,113,64),(84,107,53),(92,104,50),
              (95,97,43),(98,102,48),(104,108,52),(110,109,57),(117,103,51),
              (124,107,55),(132,109,63),(137,106,61),(140,98,49),(144,104,51),
              (152,109,60),(158,111,63),(161,101,49),(163,108,60),(166,106,60),
              (171,111,65),(176,113,66),(181,106,58),(186,105,68),(189,89,57),(192,81,52)])

def build():
    return prelude(),fugue()

if __name__=='__main__':
    p,f=build()
    right,_,left=f['voices']
    def segment(voice,begin):
        return [(t-begin,d,p) for t,d,p in voice if begin<=t<begin+9]
    original=segment(right,0)
    assert original==segment(right,162)
    def degree(p):
        return 7*(p//12)+[1,2,4,6,7,9,11].index(p%12)
    assert len(original)==20
    for (t,d,x),(u,e,y) in zip(original,segment(left,166.5),strict=True):
        assert (t,d)==(u,e) and degree(x)+degree(y)==70
    import iv
    opening=iv.prelude()['voices'][0][:6]
    assert [x+(2 if x%12==4 else 1) for t,d,x in opening]==[
        x for t,d,x in p['voices'][0] if 108<=t<112.5]
