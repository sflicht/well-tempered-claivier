"""The strangers know the tune. A second performing text for XXIV.

The input is the first Air performance, after arrangement.revise. All clocks,
the long bass subject, and the three exact octave canons survive the edit.
Numbers in this file are quarter notes, voice indices are zero based.
"""
from copy import deepcopy
from math import sin, cos, pi

pipe, principal, regal, gut, pluck, air, viol, horn, partial, bell, bow, glass, bright, reed = range(128,142)
rungs = {23:211.5,15:213,16:219.5,14:221,6:227.5,0:229}
def revise(s):
    a = deepcopy(s)
    assert a['edition']=='air' and a['p']=='24f'
    clock = a['clock']
    def seconds(t):
        j = int(t*2)
        return clock[j]+(2*t-j)*(clock[j+1]-clock[j]) if j<len(clock)-1 else clock[-1]
    rows = a['notes']
    cents = {n[2]%12:n[4] for n in rows}
    # The three choirs are heard most distinctly when a tune outlives its
    # player. A bow at the front, little pipes behind, a distant lute gallery.
    choir = [air,viol,pipe,air,pluck, reed,pipe,viol,gut,bow,
             air,pipe,viol,gut,horn, pipe,viol,bow,pipe,horn,
             principal,principal,gut,bright,principal]
    places = [.2,-.42,-.08,.46,-.66, .3,.51,-.18,-.39,.71,
              -.35,.22,-.46,.53,-.69, .28,-.28,.56,-.5,.72,
              .07,.13,-.61,-.28,0]
    new = []
    def line(i,q,data,level=66,inst=None,shade=-.28,mark=0,gate=0,pan=None):
        for atom in data:
            if isinstance(atom, (int,float)):
                q+=atom
                continue
            k,d,*opts = atom
            vel = level + (opts[0] if opts else 0)
            z = inst if inst is not None else choir[i]
            touch = (opts[1] if len(opts)>1 else gate or
                     (.887 if d<=.25 else .942 if d<=.5 else .975 if d<=1 else .993))
            lag = (.006*sin(pi*q/4+i*.547)-.004*cos(pi*q/2+i*.415)) if q<244 else .005*sin(i)
            start = seconds(q)+lag
            stop = start+touch*(seconds(q+d)-seconds(q))
            new.append([round(start,5),round(stop,5),k,vel,cents[k%12],z,1,
                        places[i] if pan is None else pan,shade,i,q,int(mark>0),d])
            mark-=d
            q+=d
        assert q<=252,(q,data)
        return q
    # Keep the prepared dominant, both resolutions and the bass underneath.
    # Preserve the three canonical pairs, including the full overlapping tails.
    def keep(n):
        i,q = n[9:11]
        if q<168:return True
        if q<208:return i==24 or (i==3 and 184<=q<190.5)
        if q<211.5:return False
        if q<237:return 0<=q-rungs.get(i,999)<8
        return False
    rows[:] = [n for n in rows if keep(n)]
    # Bar 43. The punctilious V has appeared on the C-sharp pedal. This time
    # its A-D-D-D is answered by A-D-E-F#-D. The leap to A which should
    # follow is turned back by the C-sharp bass.
    line(0,168,[(86,1),.5,(81,1),(86,.5),(86,.25,-2),(86,.25,-3),(90,.5,2),
                (90,.25),(90,.25,-2),(93,.75,1),(91,.25,-3),(90,.5,-2),(88,.5,-3),(86,.5,-5),(85,.5,-5)],70,bright,-.39,6)
    line(1,168,[(83,1),(78,3.5),(76,.25),(74,.25),.5,(71,2),(77,3),(74,1),(73,1.5)],56,viol)
    line(2,168,[(74,1.5),(73,.5),(74,2)],62,pipe)
    line(7,169,[(71,2),(69,.5),(67,.5),(66,1.5),(64,.5),(62,.5),(61,.5),(59,1.5)],58)
    line(11,168,[(69,1.5,1),(67,.5,-4),(66,1.5)],65,pipe)
    line(12,168,[(62,5),(61,1),(64,2),(62,4)],56)
    line(14,168,[(61,1),(59,1.5)],55)
    line(17,168,[(50,4)],56,pipe)
    # I's first five notes break in below the high A. The sixth is
    # interrupted by the cantus's C-sharp.
    line(4,171.5,[(69,.5),(74,.75,5),(76,.25),(78,.5,2),(74,.5),(79,.75),(78,.25,-2),(76,.25),(74,.25,-1),(73,.25,-1),(71,1.25,-2)],73,gut,-.25,4)
    line(6,174,[(67,2),(68,1.75),(69,.25),(71,2.5),(70,.5),(71,.5)],54)
    line(20,175,[(52,1),(47,3),(44,1)],55)
    # E-sharp bass. An answer to the question above, now on a seventh
    # chord. The sixteenths fall through three different hands.
    line(0,176,[(83,1.5),(85,.25),(86,.25),(83,4.5),(85,.5),(83,.5),(82,.5)],60,air)
    line(13,176.25,[(54,.25),(56,.25),(54,.25),(53,.25),(54,.25),(56,.25),(57,.25),(59,.5),(57,.25),(56,.25),(57,.25),(59,.25),(61,.5),(61,2),(56,1),(54,1)],65,gut)
    line(3,176,[(80,3.5),(81,.5),(80,1),(78,.5),(77,.5),(78,1)],57,pipe)
    line(8,178,[(65,.25),(66,.25),(68,.25),(66,.25),(65,1),(64,.5),(65,.5),(66,.5)],63,gut)
    line(22,180,[(49,1.5),(51,.25),(53,.25),(54,1),(49,.75),(46,.25)],58,bow)
    line(5,181.5,[(68,.5),(73,.75,3),(76,.25),(78,.25),(76,.25),(73,.25),(70,.25)],69,bow,-.3,2)
    line(11,182,[(64,1.5)],62)
    # A sudden almost-empty stage. VIII keeps its own rhythm and pitch.
    # Tenor I climbs under the descent and leads into the C-major reprise.
    line(10,184,[(58,1.5),(59,.5),(61,.5),(59,.5),(58,1),(62,1),(63,1),(59,1.5),(57,.5)],56,viol)
    line(13,184,[(54,3),(56,1),(58,1),(54,1)],50,pipe)
    line(7,185,[(66,1.5),(63,.5),(66,.5),(68,1.5),(70,1),(71,1)],51,pipe)
    line(3,190.5,[(76,.5,-3),(74,.5,-5),(72,.5,-8)],63,air)
    # The C of the third long lean. For six beats the tune is in the
    # original key at its original height. The lower voice answers after three
    # eighths. The expected D turns into D-sharp, and the canon dissolves.
    line(11,190,[(55,3),(53,.5),(52,1.5),(53,.5),(55,.5),(52,1.5)],52,pipe)
    line(0,191.5,[(67,.5),(72,.75,4),(74,.25),(76,.5,1),(72,.5),(79,1,5),(77,.25),(76,.25),(74,.25),(72,.25),(74,.5),(67,.5),(69,.25),(71,.25),(72,.25),(71,.25),(75,.5,2),(76,.5),(79,1)],72,bright,-.23,6)
    line(14,192,[(64,1.5),(65,.25),(64,.25),(62,.25),(60,.25),(59,.5)],57,gut)
    line(2,193,[1,(76,.75),(74,.25),(72,.5),(71,.5),(72,1),(74,.5),(75,.5),(71,2)],53,air)
    line(9,193,[(55,.5),(60,.75,4),(62,.25),(64,.5),(60,.5),(67,1,4),(65,.25),(64,.25),(62,.25),(60,.25),(63,2.5,2)],70,viol,-.3,6)
    line(17,195,[.5,(50,.25),(52,.25),(55,1),(57,.5),(56,.5),(55,2)],53,pluck)
    line(3,196,[(84,1),(83,1),(79,.5),(81,.5),(83,.5),(81,.5),(76,1),(79,1),(80,.75),(78,.25),(76,.5)],57,air)
    line(20,198,[(51,2),(55,1),(52,1),(50,2),(49,2),(52,1),(49,1)],56,pipe)
    # The last four bass steps (G, G-sharp, A, A-sharp) spent in contrary
    # motion against the treble descending from C. What
    # sounds like the start of I is forced to turn into the three knocks.
    line(7,200,[(84,2),(83,2),(79,2),(76,1),(73,1)],60,viol)
    line(10,200,[(60,1.5),(59,.5),(59,1.5),(56,.5),(57,1.25),(55,.75),(58,1.5)],61,air)
    line(12,200,[(64,2),(66,1),(64,1)],58)
    line(6,199.5,[(67,.5),(72,.75,3),(74,.25),(76,.5),(72,.5),(71,1),(68,.5),(66,.5),(64,.25),(61,.5),(59,.25),(64,1),(67,.5),(66,.5)],65,gut,-.13,4)
    line(19,201,[(48,1),(47,2),(52,2)],56,pipe)
    line(1,202,[(85,1),(80,1),(76,2),(82,1),(79,.5),(76,.5)],57)
    line(4,202.5,[(74,.5),(74,.5,-1),(74,.5,1),(73,1.5,4),(71,.5),(73,.5),(70,.5)],62,gut)
    line(13,203.75,[(59,.25),(61,.25),(64,.25),(67,.25),(64,.25),(61,.25),(59,.25),(57,.25),(59,.25),(61,.25),(64,.25),(67,.25),(64,.25),(61,.25),(59,.25),(58,.5)],64,bow)
    line(0,203.5,[(76,.5),(81,.75,4),(83,.25),(85,.5),(81,.5),(91,.75,5),
                  (90,.25),(88,.5),(85,.5)],74,bright,-.3,4)
    line(8,204.5,[(69,.5),(69,.5),(69,.5),(70,.5,4)],58,pluck)
    line(21,206,[(42,1)],58)
    line(16,206,[(55,1),(54,.25),(52,.75)],57,viol)
    # The first arrival has weight. The sharp third comes from the bass
    # and only then from above. The chord lets go inwards.
    for i,k,v,d in [(24,47,83,3),(22,35,68,3),(16,54,67,2.75),(10,59,69,3),
                    (14,66,68,2.5),(7,71,67,3),(8,78,65,2.25)]:
        line(i,208,[(k,d)],v,principal if i in (22,24,8) else pipe)
    line(20,208,[(51,3)],70,principal)
    line(12,208,[(64,.5),(63,2.5)],68,viol)
    line(0,208,[(82,.5),(83,1.5)],70,air)
    line(1,208,[(85,1),(87,1.5)],67,viol)
    line(2,208,[(76,1.5),(75,1.5)],62,pipe)
    line(5,208,[(73,.75),(75,.25)],57,gut)
    # Let the bass finish the thought without a pedal. The low B enters
    # when the second answer would otherwise be swallowed by the new line.
    line(24,219.5,[(35,16.5)],47,pipe)
    line(18,220,[(51,3),(52,3),(54,2)],54,viol)
    line(20,222,[(47,1),(44,1),(42,1),(49,1),(51,1),(46,1)],51,principal)
    line(16,228,[(64,1),(66,2),(63,1)],55,air)
    line(14,229,[.5,(76,.5),(73,1),(71,.75),(70,.25),(68,1),(66,3)],54,air)
    line(18,228,[(51,3),(52,3),(51,2)],57,pipe)
    line(20,228,[(47,2),(45,1),(44,1),(46,2),(42,2)],55,principal)
    # The treble's final turn is also the first note of a descending relay.
    # Pair it with the two chromatic tails in contrary motion. The last
    # dissonance is stripped down to the altered dominant, C and A-sharp.
    line(6,235.5,[(76,2.5)],54,viol)
    line(7,236,[(75,2),(74,2),(73,2),(72,2)],68,viol,-.2,8)
    line(10,236,[(67,2),(68,2),(69,2),(70,2)],67,air,-.12,8)
    line(24,236,[(35,6),(42,2)],58,principal)
    line(16,236,[(52,6)],54,pipe)
    line(0,237,[(88,.5),(86,.25),(84,.25),(83,.5),(81,.5),(80,1)],63,air)
    line(9,238.5,[(76,.5),(73,.25),(71,.75),(64,.5)],57,gut)
    line(12,239,[(59,1),(57,1),(56,.5),(54,.5)],51,viol)
    line(13,240,[.5,(64,.5),(62,.25),(61,.25),(59,.5),(56,.25),(54,.25),(52,1.5)],57,gut)
    line(17,240,[(45,1.5),(47,.5),(48,2)],51,pipe)
    # A single breath moves from the bottom to the top of the choir. Each
    # arrival takes a different length. The terminal B triad is pure, even
    # though it has grown out of the tempered chromatic scale.
    final = [
        (10,244,71), (7,244,71), (24,244,35),
        (23,244.25,47), (22,244.5,42), (21,244.75,47),
        (20,245,51), (19,245.25,54), (18,245.5,59), (17,245.75,54),
        (16,246,63), (15,246.25,59), (14,246.5,66),
        (13,246.75,63), (12,247,66), (11,247.25,71), (9,247.5,75),
        (8,247.75,78), (6,247.875,71), (5,248,78), (4,248.125,83),
        (3,248.25,75), (2,248.375,83), (1,248.5,87), (0,248.625,90)]
    for i,q,k in final:
        end = 249 if i in [7,24] else 249 - abs(i-12)//7*.125
        # Around the bowed and stopped notes there is a ripple of gut
        # and then of glass, as the entrances accelerate to 32nds.
        z = [glass,horn,bright,glass,gut, glass,pipe,viol,glass,viol,
             air,bright,horn,pipe,gut, bright,gut,viol,gut,horn,
             viol,pipe,bright,gut,principal][i]
        if i in (18,15,9,5,1):
            # A chain of accented neighbours answering one another.
            p = {18:58,15:61,9:76,5:77,1:88}[i]
            line(i,q-.5,[(p,.5)],53,{18:bright,15:air,9:air,5:viol,1:bright}[i])
        v = 53 if i in (7,10,24) else 69 if i==0 else 62 if i in (18,23) else 60 if i<12 else 56
        line(i,q,[(k,end-q)],v,z,-.27,gate=.998)
        new[-1][4]={11:0,3:-13.6863,6:1.955}[k%12]
    # The opening player and the contrabass turn the subject inside out
    # once more, without the pedal. An undecorated B over B.
    line(7,249,[(67,.5,-1),(68,.5),(69,.5,1),(70,.5),(71,1,-4,.98)],56,viol,-.32,2)
    line(24,249,[(51,.5,1),(50,.5),(49,.5),(48,.5,-1),(47,1,-3,.985)],60,principal,-.22,2)
    # Give older material a continually changing acoustic perspective.
    for n in rows:
        t,off,k,vel,cent,z,amp,pan,shade,i,q,flag,d=n
        db=0; hold=1
        if q<168:
            z,pan,shade=choir[i],places[i],-.36
            if i in (7,11,20,1) and q<40.5:
                who = int(q//10)
                lead = [7,11,20,1][min(who,3)]
                if i==lead:
                    db+=1.9+.85*sin(pi*((q%10)-1)/5)
                    if d>=1:hold=1.025
                    if q%10>=8:hold=.92
                else: db+=.25 if d>=1.5 else -1.1
            elif 40.5<=q<48:
                if i==1:z=air;db+=1.2
                else:db-=1.55
            if 48<=q<68:
                if d<.5:z=gut;db+=.9
                if i==5:db+=.8;z=air
                if q>=63:db-=1.3
            if 68<=q<80:
                if i in (0,12):db+=.9;z=viol if i==12 else air
                else:db-=1.2
            if 80<=q<100:
                if i==21:db+=.9
                elif d<.75:z=gut;hold=.81
                else:db-=.8
            if 100<=q<112:
                if i in (8,13):z=air if i==8 else viol;db+=1.3
                else:db-=1.52
            if 112<=q<124:
                if i in (9,6):z=viol if i==9 else air;db+=.65
                else:db-=1.4
            if 124<=q<144:
                if i==21 and d>10:db-=2.8;z=principal
                elif i==0 and 134<=q<138:z=bright;db+=2.4
                elif i==16 and q>=138:z=air;db+=3.2
                elif i in (14,7,3) and 0<=q-{14:124,7:128,3:132}[i]<4:z=viol;db+=1.8
                else:db-=1.9
            if 144<=q<168:
                if i==21:z=principal;db+=.8
                elif d<.5:z=gut;db+=1.1;hold=.93
                elif d<.75:z=bow;db+=.55
                else:db-=1.65
                db+=1.4*sin((q-145)*pi/38)
            if not flag and 48<=q<168 and d>=3.5:db-=.6
            if d<=.5 and not flag:hold*=.94
            if k>77:db-=.6
            if z in (gut,pluck) and d>1.5:z=pipe if i%2 else viol
            if z in (gut,pluck):db-=1.75
            if 93<=q<=100 and not flag and d>=.5:z=viol if i%2 else pipe;hold=1.02
            if 133<=q<140 and i==0:db-=1.1
        elif q<208:
            if i==24:z=principal;pan=0;shade=-.05;db=-1.25 if q<200 else .35
            if i==3:z=air;pan=.22;shade=-.28;db=-1.55
        else:
            left=i in (23,16,6)
            pan=-.32 if left else .32
            z=bright if left else pipe
            db= -1.55 if left else -.82
            shade=-.26
            if d<=.25:hold=.93
            if d==.75:db+=.7
            if q>=227:db-=.9
            db+=.65*cos((q-rungs[i]-.5)*2*pi/4)
        n[1]=round(t+(off-t)*hold,5);n[5]=z;n[6]=round(amp*10**(db/20),5);n[7]=pan;n[8]=shade
    rows.extend(new)
    rows.sort()
    a['entries']=[e for e in a['entries'] if e['t'] not in (194,203)]
    for e in a['entries']:
        if e['t']==169.5:e['label']='Fugue V head (D major), interrupted' 
    a['entries'] += [dict(voice=i,t=q,label=l) for i,q,l in [
        (4,171.5,'I breaks in on V'),(0,191.5,'I in C major'),(9,193,'The answer slips into B'),
        (7,236,'Mirror'),(10,236,'Tail'),(7,249,'Exchange'),(24,249,'Exchange')]]
    a['entries'].sort(key=lambda e:e['t'])
    a['cues']=[list(e) for e in a['cues'] if e[0] not in (169.5,194,203,244)]
    a['cues'] += [[169.5,'V interrupted'],[171.5,'First attempt'],[191.5,'I in C major'],[200,'The chromatic steps'],[244,'The twenty-five'],[249,'The first and last']]
    a['cues'].sort()
    a['title']='Fugue XXIV in B minor, for twenty-five parts · The strangers know the tune'
    a['composer']="Claude / Sam (after I, V and VIII, with Bach, BWV 853 and 869) · new ending for Air"
    a['changes']=[
        'New registrations from bar 1. The slow subject keeps its route. I breaks in on V, VIII sings with three companions and I returns in C.',
        'Three complete canons survive. The first begins in two bare parts. The B pedal enters under the second.',
        'An altered dominant opens into a just B triad with 25 players. The first and last players exchange the tails of the subject and its mirror.']
    a['room']=[.312,3.28,-.145]
    return a


def validate(a):
    """Check the new ending in both written and sounding time."""
    rows = a['notes']
    assert len(a['voices'])==25
    for i in range(25):
        voice=[r for r in rows if r[9]==i]
        assert all(x[10]+x[12]<=y[10]+1e-5 for x,y in zip(voice,voice[1:]))
        assert all(0<=r[0]<r[1]<a['seconds'] and isinstance(r[2],int)
                   and isinstance(r[3],int) for r in voice)
    for e in a['entries']:
        assert any(r[9]==e['voice'] and r[10]<=e['t']<r[10]+r[12] for r in rows),e
    for i,j in ((23,15),(16,14),(6,0)):
        def phrase(v):
            return [(e[10]-rungs[v],e[2],e[12]) for e in rows
                    if e[9]==v and 0<=e[10]-rungs[v]<8]
        assert [(q,p+12,d) for q,p,d in phrase(i)]==phrase(j)
    live=lambda q:[e for e in rows if e[10]<=q<e[10]+e[12]]
    for q in {e[10] for e in rows if 168<=e[10]<244}:
        chord=live(q)
        assert len({e[2] for e in chord})==len(chord),q
    assert {r[9] for r in live(214)}=={15,23}
    choir=live(248.75)
    assert {r[9] for r in choir}==set(range(25))
    assert min(r[1] for r in choir)>max(r[0] for r in choir)
    assert {r[9] for r in live(251)}=={7,24}
    assert {r[2] for r in live(251)}=={47,71}


def notate(s,a):
    """Populate the project's source-format score for the normal XML writer."""
    s['subject_entries']=a['entries']
    m=s['metadata']
    m.update(markers=[dict(t=q,label=l) for q,l in a['cues']],composer=a['composer'],subtitle=a['title'],
             instrument='Twenty-five parts',credits=a['composer'])
    for i,w in enumerate(s['voices']):
        old={(e['t'],e['p']):e.get('spell') for e in w['events']}
        w['events']=[]
        for n in a['notes']:
            if n[9]!=i:continue
            q,k,d=n[10],n[2],n[12]
            e=dict(t=q,p=k,d=d,v=n[3],gate=.97,bar=int(q//4)+1)
            if (q<168 or i==24 and q<208 or i==3 and 184<=q<190.5 or 0<=q-rungs.get(i,999)<8) and old.get((q,k)):
                e['spell']=old[(q,k)]
            elif k%12==5 and (176<=q<184 or q>=244):e['spell']='eis'
            w['events'].append(e)
    return s
