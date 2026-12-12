"""Air. The second edition's cuts, insertions and registrations. Durations are quarter beats."""
from math import sin,cos,pi,log10
from render_music import temperament_offsets
def note(t,p,d,v=66,g=.966):
    return dict(t=t,p=p,d=d,v=v,gate=g)
def revise(p,a,log):
    m=a['metadata'];v=a['voices'];entries=a.get('subject_entries',[])
    def insert(i,*ev):
        v[i]['events']+=list(ev);v[i]['events'].sort(key=lambda e:e['t'])
    def erase(i,b,e):
        seq=v[i]['events'];v[i]['events']=[u for u in seq if not b<=u['t']<e]
    def end(i,q):
        for e in v[i]['events']:
            if e['t']<q<e['t']+e['d']:e['d']=q-e['t']
    def announce(q,i,label):
        entries.append(dict(t=q,voice=i,label=label))
        m.setdefault('markers',[]).append(dict(t=q,label=label))
    if p=='06f':
        # The expected cadence on F is pre-empted by the singer above it.
        # q58 is C major. Its fourth F arrives before E has left the room.
        insert(0,note(59,79,.5,65),note(59.5,77,1.5,72),note(61,76,.5,62),note(61.5,77,.5,66),
               note(62,74,1,67),note(63,72,2,69),note(65,70,.5,61),note(65.5,69,.5,61),
               note(66,67,1,62),note(67,72,.5,59),note(67.5,70,.5,58),note(68,74,1,64),
               note(69,73,1,61),note(70,72,.5,60),note(70.5,71,.5,61),note(71,72,.5,64),note(71.5,71,.5,58))
        # The upper chromatic descent snags on B while the bass completes its fall.
        announce(59,0,'The treble anticipates F')
        m['tempo_map']=[[0,73],[21,73],[24,67,'ramp'],[24,81],[47,84,'ramp'],[48,89],[56,89],[59,72,'ramp'],[60,74],[70,83,'ramp'],[72,66],[84,74,'ramp'],[84,83],[117,86,'ramp'],[120,59,'ramp'],[120,68],[155,72,'ramp'],[164,55,'ramp'],[168,55],[168,62],[186,62],[192,41,'ramp']]
        log.append('A new soprano crosses the third station before the cadence. Each statement now has its own pace.')
    if p=='17f':
        for i in range(4):
            for e in v[i]['events']:
                if e['t']==90:
                    if i==3:e['d']=0
                    else:e['t']+=.75;e['d']-=.75
            v[i]['events']=[e for e in v[i]['events'] if e['d']>0]
        m['markers'].append(dict(t=90,label='The bass stays away'))
        log.append('At the fifth evasion the bass misses its cue. The children recover alone after a new eighth-and-a-half rest.')
    if p=='23f':
        # Let the next subject steal the last 1, 2, then 4 beats. Each of these
        # three parts rests before the original entrance. Remove the old cadence
        # where necessary, keeping Bull’s six notes at every level.
        for q,i,k,early in [(200,4,47,1),(224,3,52,2),(248,1,63,4)]:
            pre=q-early
            end(i,pre);erase(i,pre,q)
            if q==200:insert(i,note(199,47,1,70,.82))
            if q==224:
                erase(1,223,224)
                insert(i,note(222,52,1,73),note(223,54,.5,65),note(223.5,56,.5,70))
            if q==248:
                # D-sharp is forecast over a held F-sharp bass. Pass through the
                # quick descending hexachord in the inner voice, then start again.
                erase(4,244,248);insert(4,note(244,42,4,61))
                erase(0,245,248)
                insert(0,note(245,80,.5,67),note(245.5,78,.5,64),note(246,77,.5,63),note(246.5,78,.5,65),note(247,78,1,60))
                insert(i,note(244,63,1,70),note(245,61,.5,65),note(245.5,59,.5,63),note(246,58,.5,67),note(246.5,56,.5,64),note(247,54,1,69))
            announce(pre,i,'Anticipation by '+str(early)+(' beat' if early==1 else ' beats'))
        m['tempo_map']=[[0,99],[32,99],[56,108,'ramp'],[80,108],[104,103,'ramp'],[128,119,'ramp'],[152,120],[175,105,'ramp'],[176,93],[200,102,'ramp'],[224,113,'ramp'],[248,122,'ramp'],[268,128,'ramp'],[272,78,'ramp'],[276,78],[277,113,'ramp'],[296,118,'ramp'],[311,131,'ramp'],[312,96],[336,96],[348,103,'ramp'],[356,79,'ramp']]
        log.append('Three anticipations steal one, two and four beats. Quarter-comma meantone gathers over the second staircase, peaks at the bare fifth and recedes on the way home.')
    if p=='24f':
        for i in (0,1,2,3,6,10,12):erase(i,212,220)
        for i,w in enumerate(v):
            for e in w['events']:
                if 208<=e['t']<211.5 and e['t']+e['d']==212:e['d']=211.05-e['t']
        entries[:]=[u for u in entries if u['t']!=212]
        m['markers']=[u for u in m['markers'] if u['t']!=212]
        log.append('The arrival releases early. Remove 29 attacks including V’s encore. Keep the B pedal and all three octave canons.')
    if p=='20f':
        m['markers']=[dict(t=t,label=s) for t,s in [(0,'One violin'),(40,'Listen down to the G string'),(48,'The cello takes it'),(52,'Viola'),(56,'Second violin'),(92,'The imitation tightens'),(154,'Bass in augmentation'),(169,'Last split'),(180,'All on E'),(184,'First reunion'),(220,'A string'),(224,'D string'),(228,'G string'),(232,'Alone again')]]
    if p=='22f':
        # In this reading the structural palindrome is also a palindrome in time.
        m['tempo_map']=[[0,69],[8,87,'ramp'],[104,87],[127,93,'ramp'],[136,65,'ramp'],[145,93,'ramp'],[168,87,'ramp'],[264,87],[272,69,'ramp']]
        log.append('The tempo curve reflects around the axis, and the inner parts come forward on the return.')
    if p=='09f':log.append('Four separate positions move through a stereo arc as entries pass between singers.')
    if p=='21f':log.append('Twenty-two instruments shed their attacks, leaving tuned partials, until Corno IV walks out of the chord.')
    if p=='29f':log.append('New encore for this edition, after the opening subject and the posthorn call.')
    m.setdefault('markers',[]).sort(key=lambda u:u['t']);entries.sort(key=lambda u:u['t'])
# Stops indexed from 128. General MIDI programs 0–127 remain available.
covered,principal,regal,gut,pluck,wind,viol,horn,harm,bell,bow,glass,bright,reed=range(128,142)
well=temperament_offsets('bach-lehman');wolf=temperament_offsets('meantone')
def sat(x):return min(1.,max(0.,x))
def parts(p,q,x,i,n,t,stop,pan,cents,w,subject,clock):
    k=x['p'];d=x['d']; db=0;shade=0;z=0
    row=[-.46,.235,-.17,.49,-.06,.31]
    side=row[i] if i<6 else .5*sin(1.738*i)
    if p=='01p':
        z=glass if k>=79 else covered if k<43 else gut
        side=.65*sin(q*.027+(.52 if k>=67 else -.52))
        if k>=79:db=-4
        if k<43:db=-2
    elif p=='01f':
        z=[bright,covered][i];side=[-.28,.28][i];shade=-.18
        if 58<q<103:side*=-.8
    elif p=='02p':
        z=[pluck,gut][i] if q<84 else [gut,viol][i];shade=-.24
        if i==1:db=-1.1
    elif p=='02f':
        z=[bow,wind,gut][i];shade=.01
        if 64<=q<110 and i==1:z=reed
    elif p=='03p':
        z=bell if i in [0,3] else glass;side=pan*.75;shade=-.05
        if i==3:db-=2
    elif p=='03f':
        z=[wind,pluck,bow,gut][i];shade=.08
        if q>=234 and i==1:z=bright
    elif p=='04p':z=[gut,viol,pluck][i];shade=-.17
    elif p=='04f':
        z=[covered,viol,covered,viol,principal][i];shade=-.37
        if 48<=q<82 and d>=1:z=regal;db-=.6
    elif p=='05p':
        z=[pluck,bright][i];side*=.64;shade=.18
        if i:db-=1.35
    elif p=='05f':
        z=[bright,gut,principal,covered,reed][i]
        if i==4:db-=.5;side=.61
        if i==0:db-=1.7
    elif p=='06p':
        z=principal if q<24 or q>=156 else covered if d>=1 else bright
        if 72<=q<90 or 138<=q<156:z=viol if i in (0,3) else gut
        shade=-.18
    elif p=='06f':
        z=[viol,covered,viol,principal][i];shade=-.39;side*=.85
        if 59<=q<72 and i==0:z=wind;db+=1.7
        if 84<=q<102 and d<.5:z=gut
        if 120<=q<156 and i==2:z=regal;shade=-.35
    elif p=='07p':z=[gut,wind,covered][i];shade=-.14
    elif p=='07f':
        side=[.49,.24,-.48,-.26][i]
        z=[reed,pluck,principal,covered][i];shade=-.23
        if i==1 and 108<=q<110:db+=1.1
        if i==0:db-=1.85
        if q>=152 and d>=1:z=wind;side*=.53
    elif p=='08p':
        z=[wind,gut,covered][i];shade=-.44
        if i==1:db+=1.6
    elif p=='08f':
        z=[viol,wind,covered,principal][i];shade=-.38
        if i==1 and 106<=q<112:db-=.77
        if 130<=q<144 and i==0:z=glass;db-=1.56
        if i==3 and 104<=q<130:db-=1.47
    elif p=='09p':
        z=[wind,covered,viol,gut,harm][i];shade=-.41
        if i==4:db=-17
    elif p=='09f':
        z=[wind,covered,viol,principal][i]
        side=.70*sin(pi*i*.5+.027*q);shade=-.16
    elif p=='10p':
        z=[viol,gut,gut][i] if q<56 else [pluck,gut,bright][i];shade=-.21
    elif p=='10f':
        z=[covered,pluck,bow][i];side=[.02,.51,-.51][i]
        if i==0:db-=1.36
    elif p=='11p':z=[pluck,bow][i];shade=-.23
    elif p=='11f':
        z=[horn,wind,reed,bow][i];side=[.55,-.46,-.16,.18][i];shade=.2 if i==0 else -.19
        if i==0:db-=1.3
        if i==2:db-=1.4
    elif p=='12p':z=[viol,covered,principal][i];shade=-.39
    elif p=='12f':
        z=[covered,principal,covered,regal,principal][i];shade=-.27
        if i==4:side=0;db-=1.25;shade=.12
        if i==3:db-=1.45
        if q>=208 and i==1:z=covered
    elif p=='13p':z=[wind,gut,pluck][i];shade=-.33
    elif p=='13f':
        z=[wind,pluck,viol,gut][i];shade=-.1
        if q>154:z=[bow,wind,bow,pluck][i]
    elif p=='14p':z=[glass,covered,glass][i];side*=1 if q<=34 else -1;shade=-.22
    elif p=='14f':
        z=[wind,viol,covered,bow,principal][i];shade=-.33+.56*sat((q-136)/150)
        if i==4:db-=.91
    elif p=='15p':z=[reed,wind,covered][i];shade=-.32
    elif p=='15f':
        z=[wind,pluck,covered,bow][i];shade=-.14
        if 165<=q<186:z=[wind,covered,principal,regal][i]
    elif p=='16p':z=[principal,covered,bright,principal][i];shade=-.06
    elif p=='16f':
        z=[bright,covered,principal,regal,covered][i];shade=-.13
        if i>=3:side=-.36 if i==3 else .36
        if q<170 and i==0:shade=-.37
    elif p=='17p':
        z=[wind,viol,gut,covered][i];shade=-.44
    elif p=='17f':
        z=[wind,pluck,covered,bow,principal][i];shade=-.31
        if i==4:side=0;shade=.15;db+=.65
        if 102<=q<132 and i==0:z=glass
    elif p=='18p':
        z=[viol,covered,gut,pluck][i];shade=-.54
        if d<=.5:z=pluck
    elif p=='18f':
        z=[covered,viol,covered,gut,principal][i];shade=-.58+sat(q/300)*.67
        if d<=.5 and q>=84:z=pluck
        if q>=270:z=[wind,bright,covered,viol,principal][i];db+=.4
    elif p=='19p':z=[pluck,wind,gut][i];shade=-.16
    elif p=='19f':
        z=[viol,bow,pluck,viol][i] if q<157.5 else bow
        side=[-.55,.39,-.15,.14][i];shade=[-.3,.1,.15,-.24][i] if q<157.5 else -.12
        if i==2 and q<157.5:db+=.7
        if i==0 and q%3==1 and q<157.5:stop+=.054
        if 144<=q<145:db+=1.15
    elif p=='20p':
        z=bow if d<.75 else viol;side=pan*.3;shade=-.19
    elif p=='20f':
        z=bow if d<=.5 else viol;side=.69*sin(i*2.399);shade=-.21
        if i==0:side=-.08
        if i==14:side=.48
        if i==19:side=-.24
        if i==20:side=.19
        if (i==0 and (40<=q<48 or 228<=q<236) and k<61) or (i==14 and (48<=q<56 or 222<=q<228)):
            z=pluck;shade=-.45;db-=1.45;side=.48
        if (i==19 and 162<=q<170 or i==20 and 169<=q<184):z=bow;shade=.21;db+=2
        if i<19:db-=1.9*sat((q-120)/45)*sat((228-q)/40)
        if q>=232:shade=-.29
    elif p=='21f':
        no=22-i
        z=horn if 'Corno' in w['name'] else wind if 'Amico' in w['name'] else reed
        shade=-.17;side=.60*sin(1.7*i)
        if q<198 and no>=11:db-=2.3
        if q>=198 and d>=10:
            z=harm;side=.062*sin(no*2.57);stop=clock(q+d)
            db=20*log10(1.12/(no**.75))-(3.25 if no==1 else 0);shade=1.1
        elif q>=252 and no==4:
            z=horn;side=-.14;db=5.75-(q-252)*.69;shade=1.08
        elif q>=216:
            z=wind;db=5.25;shade=-.35
        elif q>=198:
            z=wind if no%2 else gut;db=-1.73
    elif p=='22p':z=[viol,gut,gut,covered][i];shade=-.5
    elif p=='22f':
        z=[viol,wind,covered,viol,principal,covered][i];shade=-.39
        if q>=136:side*=-1
    elif p=='23p':z=[pluck,gut,covered][i];shade=-.18
    elif p=='23f':
        z=[bright,gut,principal,pluck,covered][i];shade=-.15
        if i==2:db-=1.25
        if 272<=q<275:z=principal;shade=.31
        alpha=sat((q-176)/96)*sat((312-q)/36)
        cents+=(wolf[k%12]-well[k%12])*alpha
    elif p=='24p':
        z=[gut,wind,pluck][i];shade=-.17
        if subject:z=[covered,viol,bright][i];shade=-.19
        if i==2:db-=1.18
    elif p=='24f':
        z=[covered,principal,covered,bright][i%4];shade=-.26;side=.54*sin(i*2.399)
        if i==24:z=principal;db+=1.45;side=0
        if 164<=q<208:
            if (i==0 and 169.5<=q<181) or (i==3 and 184<=q<193) or (i==0 and q>=194):
                z=wind if i==3 else bright;db+=1.46;side=-.23
            elif i!=24:db-=2.51
        if 208<=q<211.5:db-=.94
        rung={23:211.5,15:213,16:219.5,14:221,6:227.5,0:229}.get(i,999)
        if 0<=q-rung<8:
            z=bright if i in [23,16,6] else covered;side=-.28 if z==bright else .28;shade=.18;db+=.96
        if 211.5<=q<236 and i==24:db-=1.56
        if q>=244:
            shade=-.34;db-=1.65;stop+=.45*cos(i*.7)
            if i in [23,15]:stop+=1.2
    elif p=='25f':z=[gut,pluck][i];side=.7*cos(q*pi/96)*(1 if i else -1)
    elif p=='26f':z=[glass,gut,covered,bell][i];db=-2.26 if i==3 else 0
    elif p=='27f':
        z=[pluck,covered,wind,bow][i];side=.59*sin(i*1.57+int(q/12)*.79)
    elif p=='28f':
        z=viol if d>=.5 else bow;side=.75*sin(2*pi*(q/68+i*.25));shade=-.19
    elif p=='29f':
        z=[wind,gut,covered,principal][i];side=[-.34,.27,.02,.02][i];shade=-.31;db-=2.6 if i==1 else .9 if i==3 else 0
        if q<16 and i==2:z=horn
        if q>=47.5:z=[bright,covered,glass,gut][i]
        if q>=55.5:z=[wind,gut,glass,covered][i];db-=1.2
    return z,db,side,shade,stop,cents
