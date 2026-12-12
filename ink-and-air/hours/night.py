"""The last six pairs. Manuscript and registration for Hours.

Score positions are in quarter notes even in the part in 12/8 in XIX.
In the lines below a bare pitch is an eighth. A slash gives its length
in eighths and the dash denotes a rest. No generative voice filling.
"""
from copy import deepcopy

def _pitch(e,pitch):
    letter, acc, octave = pitch[0], pitch[1:-1], int(pitch[-1])
    e['p'] = 12*(octave+1) + dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[letter] + {'':0,'#':1,'b':-1}[acc]
    e['spell'] = letter + {'':'','#':'is','b':'es'}[acc]
    e.pop('cents',None)

def _lines(code,s):
    from interpret import insert
    voices=s['voices']
    def put(i,q,z,row,v=54,gate=.964):
        insert(s,i,q,z,row,v,gate)

    def setp(i,t,pitch):
        e,=[e for e in voices[i]['events'] if abs(e['t']-t)<.00001]
        _pitch(e,pitch)

    def sweep(i,q,end,text,v):
        # The two strands of the compound violin line
        # receive different touches in the performance.
        put(i,q,end,' '.join(p if '/' in p else p+'/.5' for p in text.split()),v,.90)

    if code=='19p':
        # Leave the E hanging over A, as though the dancer had set one foot
        # down and changed her mind. Cross out two conspicuous bare fifths.
        setp(2,21,'a3')
        setp(2,37,'g#3')
        put(1,64,65,'a3 c#4',49)
    if code=='19f':
        # Linger on the leading note of B minor, then run up to the B.
        put(1,74,75,'a#4/1.5 b4/.5',54)
        setp(2,103,'c#4')
        setp(1,137,'f#4')
        setp(3,143,'e3')
        setp(2,143,'g#3')
        setp(3,127,'c#4')
        setp(3,144,'f#3')
        setp(3,146,'g#3')
        setp(2,153,'g#3')
        setp(1,169,'b4')
        setp(2,176,'a3')
    if code=='20p':
        # A pedal on the open E. The odd-numbered sixteenths keep XIX's
        # bourrée. The C sharp has given way to C natural in the new key.
        sweep(0,88,92,'e4 e5 a4 e5 g#4 e5 b4 e5 a4 e5 c5 e5 b4 e5 d5 e5',62)
        sweep(0,92,96,'c5 e5 b4 e5 g#4 e5 a4 e5 f4 e5 e4 e5 f4 e5 d4 e5',59)
        sweep(0,96,100,'c4 e4 a4 e5 c5 e5 a4 e5 g#4 e5 b4 e5 d5 e5 b4 e5',57)
    if code=='20f':
        # Leave space for the split-off half-beat lament to resolve by step.
        put(2,106,107,'-/2')
        put(1,133,134,'-/2')
        put(14,95,95.5,'-')
        put(16,134,136,'-/4')
        put(14,138,140,'-/4')
        put(6,138,140,'-/4')
        put(3,146,148,'-/4')
        put(12,158.5,159.5,'-/2')
        put(2,134,136,'-/4')
        put(16,132,134,'-/4')
        # Six beat-pairs of lament. Give the returning four-string sweeps
        # a different top on each ascent. Come down a different way.
        sweep(0,232,236,'a3 e4 c5 a5 g5 e5 c5 a4 g#3 e4 b4 e5 d5 b4 g#4 e4',60)
        sweep(0,236,240,'g3 e4 c5 g5 f5 e5 d5 c5 a3 f#4 c5 d5 e5 d5 c5 a4',59)
        sweep(0,240,244,'a3 f4 d5 f5 e5 d5 c5 a4 g#3 d4 b4 e5 d5 b4 g#4 b4',58)
        # One more face of the subject. The high strand now carries the
        # bourrée over the violin's lament, as the low strand did in XXp.
        sweep(0,244,248,'e5 a4 a5 a4 g#5 a4 b5 a4 a5 g#4 c6 g#4 b5 g#4 d6 g#4',62)
        sweep(0,248,252,'c6 g4 b5 g4 a5 g4 g5 g4 a5 f#4 g5 f#4 f#5 f#4 e5 f#4',59)
        sweep(0,252,256,'d5 f4 a4 d5 f5 e5 d5 a4 g#4 a4 b4 c5 d5 c5 b4 g#4',55)
    if code=='21p':
        # Parallel sixths in the two upper voices belong together. Give
        # them a different answering tenor on each of their three visits.
        setp(2,3,'d4')
        setp(2,6,'bb3')
        put(2,37,38,'eb4 d4',51)
        put(1,47,48,'eb4/2',49)
        setp(3,54,'f3')
        setp(2,63,'d4')
        setp(1,67,'f4')
        setp(1,74,'g4')
        setp(2,83,'g3')
    if code=='21f':
        put(17,101,102,'-/2')
        put(18,133,134,'-/2')
        put(18,171,172,'-/2')
        put(19,193,193.5,'-')
        put(2,193,195,'-/2 bb4/2')
        put(18,218,218.5,'-')
        put(13,82,84,'-/4')
        # Forestiero 21 gets one last gasp, then vanishes before the tutti.
        put(1,187,188,'-/1 c6',49)
        put(7,191,191.5,'-',47)
        put(0,193,194,'-/2')
        setp(17,214,'bb3')
    if code=='22p':
        setp(2,33,'f3')
        setp(2,38,'gb3')
        setp(1,38,'bb4')
        setp(1,41,'eb4')
        setp(2,60,'f3')
        setp(2,66,'bb3')
        setp(3,75,'f3')
        setp(3,78,'f3')
        setp(3,90,'gb3')
        setp(3,91.5,'f3')
        setp(1,90,'bb4')
        put(1,91,92,'ab4/2',45)
    if code=='22f':
        # No edit in the wings may violate the retrograde. Bind each new
        # pitch to its reflection, including the former naked octaves.
        def both(i,q,name):
            e, = [e for e in voices[i]['events'] if e['t']==q]
            setp(i,336-q-e['d'],name)
            setp(i,q,name)
        both(3,113.5,'a3')
        both(3,85.5,'f3')
        both(3,68,'c4')
        both(1,118,'eb5')
        both(3,43.5,'eb4')
        # The long song is outside the reflection. Leave its tune intact.
        put(3,146,148,'c4/2 ab3/2',46)
        put(3,148,152,'f3/2 gb3/2 bb3/2 gb3/2',48)
        setp(3,152,'c4')
        setp(3,180,'f3')
        put(3,142,143,'-/2')
        put(0,198,199,'-/2')
        setp(3,194,'bb3')
    if code=='23p':
        # After three divisions give the mean the last word. The next
        # fugue's opening rhythm appears low, then in the very first part
        # to enter in the fugue. The last cadence leaves it poised on B.
        put(1,92,96,'c#4/2 e4/2 d#4/4',54)
        put(0,96,104,'g#4/4 b4/2 a#4/2 b4/6 -/2',57)
        put(1,96,104,'b3/3 c#4/.5 d#4/.5 e4 f#4 g#4/2 f#4 e4 d#4/6',57)
    if code=='23f':
        # The anticipatory descending hexachord is left to speak clearly
        # under a prepared fourth. The soprano answers in contrary motion.
        setp(1,169,'f#4')
        put(3,292,293,'-/2')
        setp(1,316,'d#4')
        setp(4,222,'a2')
        put(0,244.5,248,'a#5 f#5 d#5 f#5 e#5 f#5/2',57)
    if code=='24p':
        setp(0,1.5,'a4')
        setp(2,12,'c3')
    if code=='24f':
        last(s,put,setp)

def last(s,put,setp):
    """Three clear questions over the long cantus in place of a thicket."""
    put(1,32,33.5,'-/3')
    put(13,177,177.25,'-/.5')
    setp(8,178,'g#4')
    put(1,175.5,178.5,'-/6')
    put(6,235.5,238,'e5 -/4',51)
    put(0,239,240,'g#5 f#5',53)
    put(14,168,170.5,'-/5')
    put(11,168,171.5,'f#4/3 e4 -/3',53)
    put(6,176,178,'g#4/4',47)
    put(22,180,184,'c#3/3 b2 a#2/2 c#3/2',53)
    put(11,182,183.5,'-/3')
    put(3,181,183,'f#5/4',54)
    put(10,188,190,'-/4',50)
    put(20,175,180,'-/10')
    put(12,176,180,'-/8')
    put(6,181,181.5,'-')
    put(7,189,191,'f#4/3 e4',49)
    put(17,195.5,200,'-/9')
    put(2,196,200,'-/8')
    put(11,196,197.5,'-/3')
    put(9,197,197.5,'f4',49)
    put(1,173.5,175.5,'-/4')
    put(4,174,175,'f#5/2',56)
    put(14,232,236,'-/8')
    # The chorus splits in two. The G in the bass holds a C-major answer.
    # Let it keep changing its third around the four semitones of the bass.
    for i in (1,3,8,10,12,13,16,19,21):
        put(i,200,208,'-/16')
    put(7,200,208,'c6/4 b5/4 g5/2 f#5/2 e5/2 c#5/2',62)
    put(6,202,208,'-/12')
    put(20,200,208,'g3/2 e3/2 d3/4 e3/4 -/4',49)
    put(4,202.5,207,'d5 d5 d5 c#5/2 -/2 c#5 a#4',59)
    put(13,206,208,'c#3 e3 c#4 e4',56)
    put(15,263,264.5,'f#3/2 b3',44)
    put(16,236,242,'-/12')
    put(17,242,244,'-/4')
    put(9,240,240.5,'-')


NOTES = {
 '19p': ('The pupil', 'Hear the hesitation in the dance. At the last turn someone takes the same step twice as fast.', 63),
 '19f': ('Four floors', 'A bourrée slips between the four dances. Remember the little leap from E up to A and the steps that follow it.', 156),
 '20p': ('A change of light', 'Listen beneath the repeated high E. The bourrée has come with us into the minor, its C sharp lowered by a semitone.', 87),
 '20f': ('The last desk', 'As the players fall away, the bourrée climbs above the lament. Try following the lower strand of the last violin.', 242),
 '21p': ('Four calls', 'Listen for four Gs on the same pitch. It takes very little to turn a singing line into a signal.', 7),
 '21f': ('The answering hill', 'The four calls come back high above the bass. Wait for the sound to settle into the long chord of natural harmonics.', 208),
 '22p': ('The guest', 'A song in D flat enters the room. Hold on to its first few notes through the next fugue.', 35),
 '22f': ('Time kept', 'The song takes twice as many beats here, but the beats pass twice as fast. Beyond it the voices retrace their steps.', 142),
 '23p': ('The middle voice', 'Near the close the six ascending notes of the ground find their way into an inner part. Their new rhythm will open the fugue.', 94),
 '23f': ('The fourth', 'Hear the six steps coming down beneath the high B. The B hangs on just too long and slips to A sharp.', 242),
 '24p': ('A name underfoot', 'While the last of the borrowed tunes pass above, the walking bass spells B flat, A, C, B natural.', 171),
 '24f': ('The first voice', 'Twenty-five parts hold one chord. The voice that began the fugue stays to tell the ending.', 243),
}

def _touch(c,i,q,p,d):
    # Relative attack strength and small changes of release. Preserve a
    # common pulse even where the figures divide it in different ways.
    if c=='19p':
        if 65.5<=q<72:return ((2 if q%1 else -1) if i==0 else -2), .96
        if q<63 and q%3==1:return (2 if i==0 else 0), 1
    if c=='19f':
        if q>=157.5:return (2 if 0<=q-{0:165.5,1:157.5,2:169.5,3:161.5}[i]<3 else -1), .98
        if 120<=q<132:return (2 if i==3 else -1), 1
    if c=='20p' and 88<=q<100:
        return (2,1.032) if q%.5==0 else (-9,.91)
    if c=='20f':
        if 232<=q<244:return (2 if q%2 in (0,.75) else -3),1
        if 244<=q<252:return (1,1.03) if q%.5==0 else (-5,.98)
        if q>=256:return -2,1
    if c=='21p' and p%12==7 and (8<=q<11 or 64<=q<68 or 74<=q<78):
        return (2 if q%1==0 else -1),.93
    if c=='21f':
        if 188<=q<222 and p%12==7 and d<=1:return (2 if q<210 else -2),.95
        if q>=244 and p>88:return -3,1
    if c=='22p' and 36<=q<60:return (2 if i==0 else -2),1
    if c=='22f':
        if 144<=q<192:return (3 if i==1 else -3),1
        if q>=200:return (-round((q-200)/41) if i!=2 else 0),1
    if c=='23p':
        if 48<=q<72:return (2 if i==0 else -2),1
        if q>=96:return (4 if i==1 and q<100 else -3),1
    if c=='23f':
        if 244<=q<248:return (3 if i==1 else -2),1
        if 264<=q<=278:return (-3 if p>76 else 0),1
    if c=='24p':
        if 172<=q<176:return (4 if i==2 else -3),1
        if 176<=q<184:return (-2 if i==2 else 1),1
    if c=='24f':
        if 200<=q<208:return (2 if i in (24,7) else -2),1
        if 244<=q<249:return (-4 if p>79 else (-2 if p>58 else 0)),1
        if 259<=q<272:return (2 if i==7 else -1),1
        if q==272:return (-2 if i==24 else 0), (.73 if i==24 else 1)
    return 0,1

def revise(code,s,a):
    from arrangement import well,wolf
    s,a=deepcopy((s,a))
    _lines(code,s)
    s.pop('literal_bars',None)
    old={(n[9],round(n[10],4)):n for n in a['notes']}
    pan={n[9]:n[7] for n in a['notes']}
    clock=a['clock']
    def sec(q):
        k=min(len(clock)-2,int(2*q))
        return clock[k]+(clock[k+1]-clock[k])*(2*q-k)
    rows=[]
    for i,voice in enumerate(s['voices']):
        for e in voice['events']:
            q,d,p=e['t'],e['d'],e['p']
            n=old.get((i,round(q,4)))
            same=n is not None and abs(n[12]-d)<.0001
            if not same or p!=n[2]:
                cents=well[p%12] if code[:2] in ('20','23','24') else 0
                if code=='23f':
                    blend=max(0,min(1,(q-176)/96,(312-q)/36))
                    cents+=(wolf[p%12]-cents)*blend
                on,off=sec(q),sec(q+d)
                if same:
                    n[2],n[4]=p, round(cents,4)
                else:
                    n=[round(on,6),round(on+(off-on)*e.get('gate',.96),6),
                       p,e.get('v',54),round(cents,4),0,1,pan[i],0,i,q,0,d]
            delta,release=_touch(code,i,q,p,d)
            n[3]=int(max(1,min(100,n[3]+delta)))
            if release!=1:n[1]=round(n[0]+(n[1]-n[0])*release,6)
            rows.append(n)
    a['notes']=sorted(rows)
    for pedal in a['pedal']:
        q=pedal[0]
        if (code=='20p' and 88<=q<100 or code=='20f' and 232<=q<256
            or code=='23p' and 96<=q<100 or code=='23f' and 244<=q<248):
            pedal[2]=round(.56*pedal[2],3)
        if code=='24f' and q>=272:
            pedal[1]=min(274.5,pedal[1])
    return s,a
