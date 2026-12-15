"""Reconsider two transitions in the three-part VIII of Cantabile."""
import paths, eight, copy, json, math
from render_music import seconds_at, tempo_points

# E flat minor spelling as in eight.py. The two edits both recall the
# semitone of the subject, one above the bass and one with it.
changes={
16:'e4/2 - g4/0.5 a4/0.5 b4 c5 | c4/3 b3 g3 a3 | c3/2 g2/2 e2 a2',
17:'~ b4 a4/0.5 b4/0.5 c5 b4 a4 | d4/2 c4/3 d4 | g2/2 a2/3 f2',
18:'g4 b4 e5/2 ~ d5 | b3/2 g3/0.5 a3/0.5 g3 f3/2 | e2/2 c3/2 d3/2',
19:'C5/2 f5/3 e5 | ~ g3/0.5 f3/0.5 A3 C4 b3 A3 | a2/2 f3 e3 d3 C3',
27:'- | d4 C4 b3/2 e4/2 | b2/2 d3/2 c3/2',
28:'- | ~ d4 ~/0.5 c4/0.5 b3/0.5 c4/0.5 ~/0.5 b3/1.5 | b2/2 a2/2 g2/2',
29:'a4/2 e5/2 F5/2 | ~ a3 g3 b3 c4/2 | f2/2 e2/2 a2/2',
}
def recomposed(alt):
    # Parse the two readings separately so ties across joins are made by
    # the original manuscript reader, with no edits to the first edition.
    import types
    rows=[r for r in eight.bars.splitlines() if r.strip() and not r.startswith('#')]
    for i,v in alt.items():rows[i-1]=v
    parser=types.FunctionType(eight.score.__code__,dict(vars(eight),bars='\n'.join(rows)))
    return parser()

tempo=[(0,56),(12,57),(27,58),(35.5,56),(36,55),(45,57),(54,58),(59.5,56),(60,56),
       (67,57),(70,56),(71.5,53),(72,54),(73,56),(84,57),(90,56),(102,58),
       (108,57),(110.5,55),(111,53),(112,55),(115,56),(122,55),(123,54),
       (125,55),(127,54),(130,55),(134,55),(136,53),(137,51),(138,47),(141,47)]

def build(alt=None):
    if alt is None:alt=changes
    s=recomposed(alt)
    m=s['metadata']
    m.update(tempo_text='Andante, in tempo',bpm=56,tempo_map=[[q,v,'ramp'] for q,v in tempo])
    pts=tempo_points(m)
    def t(q):return seconds_at(q,pts)
    a=eight.perform(s)
    a['clock']=[round(t(i/2),6)for i in range(283)]
    a['scoreTime']=a['clock'][-1]
    a['seconds']=a['scoreTime']+4.45
    a['room']=[.21,2.55,-.08]
    a['pedal']=[[l,r,min(.62,z)]for l,r,z in a['pedal'] if not 77<l<88]
    for l,r in [(108,111),(123,127),(138,141)]:
        for pedal in a['pedal']:
            if l<=pedal[0]<r:pedal[2]=.90
    parts=[{n['t']:n for n in line['events']}for line in s['voices']]
    for row in a['notes']:
        start,off,k,velocity=row[:4]
        i,q,head,d=row[9:]
        n=parts[i][q]
        # The voices now take the weight of an entry with the fingers.
        # No recurring warp of the beat, very little rolled attack.
        lag=.35*(start-(t(q)+.015*math.sin(2*math.pi*q/3)-.006*math.sin(math.pi*q)))
        volume=round(55+.88*(velocity-55))
        if 45<=q<57:
            if i==0:volume+=2
            if i==1:volume+=1
            if q==55 and i==0:volume-=4
        if q==81.5 and i==1:volume-=5
        if q==80 and i==1:volume+=3
        if q==111 and i==2:volume+=2
        if q==109 and i==0:volume-=2
        if q==138:volume-=1
        gate=n['gate']
        if d<=1 and q<138:
            gate=min(gate,[.985,.975,.929][i])
            if d==.25:gate=.91
            if d==.5 and not q%1:gate-=.023
        if head and d>=1:gate=max(gate,.97)
        if q==71:gate=.80
        if q==138:gate=.966
        n['v'],n['gate']=volume,gate
        start=max(0,t(q)+lag)
        row[:4]=[round(start,6),round(start+(t(q+d)-t(q))*gate,6),k,volume]
    a['notes'].sort()
    a['cues']=sorted(list(a['cues'])+[(45,'The turn in the treble'),(78,'Two voices descending')])
    a['edition']='In tempo'
    return s,a
