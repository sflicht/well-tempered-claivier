"""Two scenes for Air. Material is keyed to score quarters, not wall time.

revise(s, id) consumes the unmodified Air performance and returns a new one.
notate(s, a) projects it onto the corresponding source for MusicXML.
"""
from copy import deepcopy
from math import sin, pi

COVERED, PRINCIPAL, REGAL, GUT, PLUCK, WIND, VIOL, HORN, HARM, BELL, BOW, GLASS, BRIGHT, REED, CLARINO = range(128, 143)


class Scene:
    def __init__(self, score):
        self.s = score
        self.cents = {x[2] % 12: x[4] for x in score['notes']}

    def time(self, q):
        c = self.s['clock']
        j = min(int(q * 2), len(c)-2)
        return c[j]+(2*q-j)*(c[j+1]-c[j])

    def cue(self, q, label, part=None):
        self.s['cues'].append([q, label])
        if part is not None:
            self.s['entries'].append(dict(t=q, label=label, voice=part))

    def clear(self, i, start, end):
        self.s['notes'][:] = [x for x in self.s['notes']
                             if not (x[9] == i and start <= x[10] < end)]

    def put(self, i, q, pitches, durations, velocities, stop, pan,
            shade=.0, gates=None, lag=0, subject=0):
        for k,d,u,g in zip(pitches, durations, velocities, gates or [.88]*len(pitches), strict=True):
            t = self.time(q)+lag
            end = t+g*(self.time(q+d)-self.time(q))
            self.s['notes'].append([t,end,k,u,self.cents[k%12],stop,1.,pan,shade,i,q,subject,d])
            q += d

    def play(self,x,db=0,gate=None,stop=None,shade=None,pan=None,lag=0):
        x[0]+=lag
        x[1]+=lag
        if gate is not None:
            q,d=x[10],x[12]
            x[1]=x[0]+gate*(self.time(q+d)-self.time(q))
        x[6]*=10**(db/20)
        if stop is not None:x[5]=stop
        if shade is not None:x[8]=shade
        if pan is not None:x[7]=pan

    def finish(self):
        self.s['cues'].sort(key=lambda u:u[0])
        self.s['entries'].sort(key=lambda u:u['t'])
        for x in self.s['notes']:
            for j in (0,1,6,7,8):x[j]=round(x[j],5)
            assert 0<=x[0]<x[1]<self.s['seconds'] and x[10]+x[12]<=self.s['end']
        self.s['notes'].sort()
        for i in range(len(self.s['voices'])):
            ns=[x for x in self.s['notes'] if x[9]==i]
            for a,b in zip(ns,ns[1:]):
                assert a[10]+a[12]<=b[10],(a,b)
                assert a[0]<b[0],(a,b)
                a[1]=min(a[1],round(b[0]-.006,5))
        return self.s


def seven(z):
    # The two choirs differ in diction as well as register. The brief,
    # sustained plagal harmony at 91 needs a real sustaining alto.
    z.s['room']=[.145,1.45,-.084]
    for x in z.s['notes']:
        i,q,d=x[9],x[10],x[-1]
        if i==0:
            z.play(x, -1.4 if x[2]>83 else -.7, stop=WIND, shade=.19, pan=.49)
            if 36<=q<60:z.play(x,.85,gate=.96 if d>=1 else .8)
            if q in (24,36,76,132):z.play(x,1.3)
            if 24<=q<32:z.play(x,1.55,.84 if d>=.5 else .74)
            if 32<=q<60:z.play(x,1.74+.88*sin(pi*(q-36)/8))
            if 132<=q<148:z.play(x,1.8)
            if 156<=q<172:z.play(x,1.68+sin(pi*(q-157)/4))
        if i==1:
            z.play(x,-2.4 if x[2]>=78 else -1.35, shade=-.31,pan=.28)
            if q==16:z.play(x,1.15)
            if 20<=q<24:z.play(x,.5)
            if 24<=q<32:z.play(x,-1.83)
        if i==2:
            z.play(x,-.35,stop=PRINCIPAL,shade=-.39,pan=-.42)
            if q<8 or 32<=q<40:
                z.play(x, [.5,.01,-.45,-1.8][int(q)%4],gate=.87 if d>=1 else .77)
            if 8<=q<16:z.play(x,-2)
            if 44<=q<52:z.play(x,-1.63,.925)
            if 52<=q<60:z.play(x,-1.21,.83)
        if i==3:
            z.play(x,-.5,stop=COVERED,shade=-.26,pan=-.21)
            if 8<=q<16 or 52<=q<60:z.play(x,1.8,gate=.81 if d>=1 else .73)
            if 32<=q<44:z.play(x,-1.57)
        if 68<=q<72:z.play(x,-1.45,gate=.75)
        if 72<=q<91:
            # One whole bar apiece, then two beats, then one. As the
            # intervals between answers shrink each side speaks sooner.
            hot=(q-72)/19
            if i>1:z.play(x,-.7+1.5*hot,.85-.18*hot,lag=-.015*hot)
            elif i==0:z.play(x,1.45+2.2*hot,.64-.13*hot,stop=REED,shade=-.33,lag=-.024*hot)
            else:z.play(x,-.65+hot,.63,lag=-.024*hot)
        if 91<=q<96:
            z.play(x,-1.6,gate=.98,stop=[WIND,VIOL,PRINCIPAL,COVERED][i])
        if 96<=q<100 or 104<=q<108:
            if i==2:
                z.play(x,.9 if d>=.5 else .3,.925 if d>=.5 else .78,stop=REGAL,shade=-.06)
                if q==107:z.play(x,.8,.8)
                if q==107.75:z.play(x,1.25,.56,lag=-.007)
            if i==3:
                z.play(x,-.45,.82,stop=PRINCIPAL,shade=-.08)
                if q==106:z.play(x,0,.67)
            if i<2:z.play(x,-1.3,.39)
        if 100<=q<104:
            if i==0:z.play(x,1.4,.57,stop=REED,shade=-.45,lag=-.021)
            if i==1:z.play(x,-.51,.47,lag=-.021)
        if 108<=q<112:
            if i==1:
                # Take the single expected resolution, then run off with it.
                z.play(x,(-1.1 if q==108 else -4.7 if q<110 else -2.1),
                       (.33 if q==108 else .52 if q<110 else .69),
                       shade=-.44,lag=.034 if q==108 else 0)
            if i==0:z.play(x,3.1 if q==110 else 1,.72 if q==110 else .51,
                           stop=REED,shade=.08,lag=-.019)
        if 112<=q<116 and i==3:z.play(x,-1.2,.73,stop=PRINCIPAL)
        if 116<=q<120:
            if i==2:z.play(x,.45,.81,stop=REGAL)
            if i==0:z.play(x,.8,.72,stop=REED)
        if 120<=q<128:
            if i==0:z.play(x,.0,.86,stop=PRINCIPAL)
            if i==2:z.play(x,-1.3,.67,stop=PLUCK)
        if 128<=q<152:
            if i==1 and 132<=q<136:z.play(x,-1.55)
            if i==3 and 138<=q<146:z.play(x,1.6,.85,stop=PRINCIPAL)
            if i==0 and 148<=q<152:z.play(x,.65,.88,stop=WIND,shade=.28)
            if i==1 and q==144:z.play(x,-1,.95,stop=VIOL)
        if 152<=q<156 and i==1:z.play(x,-1.12,gate=.61)
        if 156<=q<176:
            if i==2:z.play(x,-1.79,.97,stop=HORN,shade=-.55,pan=-.17)
            if i==1:z.play(x,-1.21,.96,stop=VIOL,pan=.22)
            if i==0:z.play(x,1.35,.78 if d<=.5 else .94,shade=-.25,pan=.37)
            if i==3:
                if q<168:z.play(x,-1.3,.8,stop=GUT,pan=-.26,shade=-.34)
                elif q<172:z.play(x,-.18,.93,stop=PRINCIPAL,pan=-.26)
                else:z.play(x,-.51,.93,stop=COVERED,pan=-.26)
        if 176<=q<181:
            if i==0:
                z.play(x,1.4 if q>=178 else -2,.83 if q<180 else .72,stop=WIND,pan=.49)
            elif i>0:
                if q==176:x[12]=2
                if q==180:x[12]=.5
                z.play(x,-2 if q==176 else -4.3,.93 if q==176 else .52,
                       stop=[WIND,VIOL,HORN,COVERED][i],shade=-.52)

    # Instead of immediately resuming, the tenor catches the alto's
    # plucked triad on E-flat and the alto gets stuck with its pomp.
    # The augmentation in the bass is untouched under both exchanges.
    z.clear(2,112,116)
    for at,head,answer in [(112,[63,67,70],[77,75]),(114,[62,65,70],[77,74])]:
        z.put(2,at,head,[.5,.25,.25],[73,65,64],PLUCK,-.42,-.13,[.42,.64,.59],subject=1)
        z.put(1,at+1,answer,[.75,.25],[64,67],REGAL,.28,-.4,[.89,.74])
    z.cue(108,'The alto takes E♭')
    z.cue(112,'The tenor steals the pluck',2)

    # The final soprano D resolves in a *different* part. Keep the
    # metrical space of the old fermata for the listener to absorb it.
    z.clear(0,181,184)
    z.put(1,181,[75],[.5],[68],PLUCK,.28,-.31,[.58],lag=.043,subject=1)
    z.cue(181,'The alto takes the last E♭',1)
    z.s['changes'].append('The tenor steals back the alto’s pluck, with the bass still in augmentation. The alto takes the soprano’s last E-flat alone.')


def eleven(z):
    z.s['room']=[.159,1.42,-.085]
    for x in z.s['notes']:
        i,q,d=x[9],x[10],x[-1]
        if i==0:
            z.play(x,-1.6,stop=CLARINO,shade=.11,pan=.49)
            if q<4 or 32<=q<36 or 65.5<=q<69 or 206.5<=q<210:
                z.play(x,1 if d>=.5 else -.33,.64 if d<.5 else .86,shade=.29)
            elif q<8 or 36<=q<40 or 69<=q<73 or 210<=q<214:
                z.play(x,-1.1 if q%1 else .22,.79,shade=-.15)
            elif 8<=q<17:
                z.play(x,-3.7,.71,shade=-.56)
            elif 75<=q<76:
                z.play(x,-2.6,.57,shade=.03)
        elif i==1:
            z.play(x,.75 if x[2]<84 else -.43,.88 if d<.5 else .92,shade=-.32,pan=-.47)
            if 8.5<=q<16:z.play(x,2)
            if 80.5<=q<88 or 120.5<=q<128:z.play(x,.86,gate=.93)
        elif i==2:
            z.play(x,-1.75,.83 if d<.5 else .95,shade=-.37,pan=-.18)
            if 16.5<=q<24 or 56.5<=q<64 or 104<=q<108 or 176<=q<184:
                z.play(x,1.6,gate=.85 if d<.5 else .97)
        else:
            z.play(x,-1.65,pan=.09,shade=-.28)
            if 40<=q<48 or 72<=q<76 or 112<=q<120 or 220<=q<227:
                z.play(x,-1.6 if q>=220 else -.28,.8,stop=GUT)
            if 24.5<=q<32 or 64.5<=q<72 or 136.5<=q<144 or 184.5<=q<192:
                z.play(x,.56,gate=.91)
        # Lean into each gesture, never reducing the running line to
        # a clock. Bring out the hidden bass of the string crossings.
        if i==1 and d==.25 and (40<=q<56 or 84<=q<88 or 98<=q<104 or 124<=q<136):
            z.play(x,[.76,-.08,-.54,-1.22][int(q*4)%4],gate=.93 if q%1 else .82)
        if i==3:
            if 40<=q<48:z.play(x,-2.07 if q%1 else -.11,.82 if q%1 else .97)
            if 112<=q<120:
                z.play(x,[.73,-1.95,-.66,-2.05][int(q*4)%4]+1.36*sin((q-112)*pi/4),.78)
            if 220<=q<226:
                z.play(x,-4.5 if q%0.5 else -.82,.69 if q%0.5 else .86,lag=.008 if q%0.5 else 0)
        if 148<=q<168:
            # The first two replies have room to breathe. The others
            # keep playing longer until the B natural no longer yields.
            j=int((q-148)//4)
            if i==0:
                z.play(x,[.2,-1.1,1.2,1.45,2.55][j],
                       (.6 if d<.5 else [.66,.52,.81,.91,.9][j]),
                       shade=[.1,-.09,.3,.5,.75][j],lag=[.035,.024,.009,-.018,-.041][j])
            else:
                first=148+4*j
                player=(3,2,1,2,1)[j]
                if player==i:
                    z.play(x,1.1 if i==2 else -.2,.72 if d<=.25 else .91)
                elif d>=2:z.play(x,-2.45)
                if j<3 and q+d>=first+3:
                    x[1]=min(x[1],z.time(first+[2.96,2.9,3.23][j]))
                if j==4 and i==1 and q==166.75:z.play(x,1.55,.99)
        if 168<=q<172:
            if i==0:
                z.play(x,-1.5 if d<=.5 else -1.95,.75 if d<=.25 else .88 if d<=.5 else .94,shade=.81)
            elif i==1:z.play(x,2.2 if q>169 else .55,.94)
            elif i==2:z.play(x,.75,.63)
            elif i==3:z.play(x,.5,.63,stop=GUT)
        if 172<=q<176:
            if i==3:z.play(x,-1.45,.78,stop=GUT,shade=-.43)
            if i==0:z.play(x,4.5,.58,shade=-.79,lag=.072)
        if 176<=q<180 and i==1:z.play(x,-1.7)
        if 204<=q<216:
            if i==3:z.play(x,-1.59,.79)
            if i==2:z.play(x,1.29 if q<214 else -.17)
            if i==1 and q<207:z.play(x,1.5)
        if 216<=q<227 and i==0:
            z.play(x,3.1 if q<218 else 2.53,.56 if d<=.25 else .85,shade=-.22 if q<218 else .09)
        if q==224 and i==1:z.play(x,-.82,.82)
        if q==226 and i==3:z.play(x,-1.2,.61)
        if q==228:
            x[12]=.75
            z.play(x,-1.5,.67,shade=-.28)

    # A private rehearsal. Last two notes of the violin solo become
    # repeated Fs leading down to B-flat. Flute answers a beat later
    # with the same notes going *up* to its own B-flat subject.
    z.clear(3,119.5,120)
    z.put(3,119.5,[53,53],[.25,.25],[63,61],GUT,.09,-.43,[.67,.67])
    for x in z.s['notes']:
        if x[9]==3 and x[10]==120:z.play(x,-.8,.71,stop=GUT,shade=-.43)
    z.cue(119.5,'The violin prompts the flute')

    # He distrusts his one reliable note just as it becomes right.
    # Repeat the corrective dialogue E E A transposed into C C F.
    z.clear(0,227,232)
    z.put(0,227,[84,84],[.25,.25],[65,53],CLARINO,.49,-.11,[.58,.48])
    z.put(3,229.5,[48,48,41],[.25,.25,.75],[65,65,73],GUT,.09,-.43,[.78,.78,.78],subject=1)
    z.put(0,231,[84,84,77],[.25,.25,.5],[47,46,53],CLARINO,.49,-.79,[.58,.58,.61],lag=.037,subject=1)
    z.cue(227,'Only two Cs')
    z.cue(229.5,'The last lesson',3)
    z.cue(231,'C C F',0)
    z.s['changes'].append('The violin quietly prompts the flute. A new clarino has less and less room to answer. At the cadence it stops after two. The bass repeats its earlier correction in F and the trumpet finally learns it.')


def revise(s, id):
    if s['edition']!='air' or id not in ('07f','11f'):return s
    z=Scene(deepcopy(s))
    (seven if id=='07f' else eleven)(z)
    return z.finish()


def notate(s,a):
    if a['edition']!='air' or a['p'] not in ('07f','11f'):return s
    for i,v in enumerate(s['voices']):
        old={(x['t'],x['p']):x for x in v['events']}
        events=[]
        for x in a['notes']:
            if x[9]!=i:continue
            t,k=x[10],x[2]
            note=dict(old.get((t,k),{}),t=t,d=x[12],p=k,v=x[3])
            if (a['p']=='11f' and t>=227) or (a['p']=='07f' and t>=176):
                note.pop('fermata',None)
            events.append(note)
        v['events']=events
    present={x['t'] for x in s['metadata'].get('markers',[])}
    present.update(x['t'] for x in a['entries'])
    s['metadata'].setdefault('markers',[]).extend(dict(t=t,label=label) for t,label in a['cues'] if t not in present)
    s['metadata']['markers'].sort(key=lambda u:u['t'])
    s['subject_entries']=a['entries']
    return s
