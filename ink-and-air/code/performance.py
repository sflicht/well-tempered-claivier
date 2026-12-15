"""Translate the project event scores into two expressive, reproducible performing texts."""
import json,math,os,sys,copy,glob
from math import sin,cos,pi,exp
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def src(p):
    if p=='29f':return HERE/'coda.json'
    if REPO.joinpath(p+'.json').is_file():return REPO/(p+'.json')
    i=int(p[:2])
    if i<=24:return next(path for path in (REPO/'cycle').glob('%02d-*'%i) if path.is_dir())/('fugue.json' if p[2]=='f' else 'prelude.json')
    return REPO/{25:'cycle/appendix/canones/table-canon.json',26:'cycle/appendix/canones/tempo-canon.json',27:'cycle/appendix/contrapunctus-permutationum/score.json',28:'extras/mobius-fugue/fugue.json'}[i]
REPO=Path(os.getenv('CLAVIER_REPO',ROOT.parent)).resolve()
sys.path.insert(0,str(REPO/'tools'))
from render_music import tempo_points,seconds_at,temperament_offsets
well=temperament_offsets('bach-lehman')
wolf=temperament_offsets('meantone')
def clamp(x,a=0,b=1):return min(b,max(a,x))
def arc(x):return .5-.5*cos(pi*clamp(x))
# Each line specifies pacing, normal detachment, elasticity, resonant level,
# room duration, brilliance, and how much of the original closing ritard to retain.
desk={
'01p':(1.040,.99,.021,.31,2.3,-.14,.60),'01f':(1.055,.88,.011,.19,1.4,.06,.21),
'02p':(1.036,.95,.027,.21,1.6,-.1,.72),'02f':(1.065,.87,.014,.17,1.4,.02,.04),
'03p':(.982,1.04,.038,.43,3.3,-.12,.58),'03f':(1.038,.78,.015,.16,1.35,.07,0),
'04p':(1.015,.95,.024,.24,1.88,-.16,.22),'04f':(.974,1,.032,.33,2.45,-.24,.76),
'05p':(1.065,.83,.015,.19,1.5,.09,.13),'05f':(1.023,.9,.012,.26,1.8,.04,.5),
'06p':(1.0,.97,.033,.30,2.4,-.09,.88),'06f':(1.02,.99,.03,.32,2.6,-.15,.9),
'07p':(1.04,.95,.024,.25,2.1,-.12,.52),'07f':(1.05,.87,.018,.16,1.5,.02,0),
'08p':(.99,1.02,.018,.28,2.5,-.22,.95),'08f':(1,.99,.022,.29,2.65,-.16,1),
'09p':(1.015,1,.023,.29,2.55,-.2,.58),'09f':(1.065,.972,.019,.28,2.3,-.18,.49),
'10p':(1.0,.95,.03,.22,1.8,-.19,.18),'10f':(1.069,.94,.016,.245,2.22,-.12,.64),
'11p':(1.036,.81,.019,.15,1.28,.06,.09),'11f':(1.018,.83,.014,.17,1.5,.02,.02),
'12p':(.978,1,.035,.34,2.85,-.28,.79),'12f':(1.041,.99,.018,.34,2.85,-.2,.73),
'13p':(1.01,1.01,.035,.28,2.1,-.22,.83),'13f':(1.055,.92,.029,.21,1.86,-.1,.32),
'14p':(.982,.99,.02,.31,2.74,-.24,.66),'14f':(1.067,.978,.017,.31,2.4,-.1,.66),
'15p':(1.0,.94,.026,.238,2,-.14,.39),'15f':(1.025,.94,.02,.24,2.1,-.08,.19),
'16p':(1.017,.984,.035,.35,2.98,-.14,.76),'16f':(1.068,.953,.02,.29,2.64,-.1,.59),
'17p':(.986,1.01,.038,.281,2.2,-.23,.9),'17f':(1,.93,.018,.213,1.95,-.12,1),
'18p':(.978,.96,.038,.302,2.62,-.32,.59),'18f':(1.038,.951,.019,.295,2.5,-.16,.27),
'19p':(1.036,.9,.018,.17,1.42,.01,.17),'19f':(1.044,.86,.007,.164,1.32,.06,0),
'20p':(1.06,.83,.014,.18,1.6,-.08,.18),'20f':(1.033,.9,.014,.226,2.06,-.08,.58),
'21p':(.966,1,.03,.295,2.2,-.24,.89),'21f':(1,.94,.015,.27,2.4,-.11,1),
'22p':(1,1.015,.036,.31,3.05,-.24,1),'22f':(1,.997,.021,.34,2.9,-.17,1),
'23p':(1.035,.88,.019,.19,1.65,-.07,.3),'23f':(1.074,.89,.011,.195,1.76,.005,.47),
'24p':(1.05,.934,.019,.216,1.87,-.08,.38),'24f':(1,.97,.021,.32,2.84,-.14,1),
'25f':(1,.98,.026,.225,1.9,-.12,.74),'26f':(1,.89,0,.267,2.3,.02,.28),
'27f':(1.065,.88,.012,.213,1.84,-.07,.37),'28f':(1,.984,.022,.232,2.06,-.08,.87),
'29f':(1,1,.021,.29,2.6,-.2,1)}
def interpret(p,q,i,k,d,n,u,end,air):
    # Ink and Air share a set of local decisions. Values are dB, duration scale
    # and a timing displacement in seconds. Every onset remains score-addressable.
    db=0;hold=1;lag=0
    if p=='01p':
        db=-.55 if k>=82 else .6 if 57<=k<=71 else 0
        db+=1.6*sin(q/28-1.1);hold=1.03
    elif p=='01f':
        db+=(1 if i and 26<q<57 else -1.6 if 57<=q<100 else 1.35 if q>=146 else 0)
        if i==0 and 3.5<=q<7:db+=1.6
        if q>=173:hold=.81
    elif p=='02p':
        if q>=88:hold=1.02 if d>=.5 else .89
        if not i and q<60:db+=1.15
    elif p=='02f':
        if 62<=q<109:db+=1.85 if i==1 else -.76 if i==0 else 0
        if q>112:hold=.91
    elif p=='03p':
        hold=1.2 if d<1 else 1.045
        db+=1.6 if i==0 else -.7
        lag=.006*i if q>0 else 0
    elif p=='03f':
        hold=(1.08 if q%1.5<.1 else .94)
        if q>234:db+=.86 if i in [1,2] else -.45
    elif p=='04p':db+=1.7 if i==1 and 24<q<87 else 0
    elif p=='04f':
        if 48<=q<127 and d>=1:db+=1.28
        if i==4:lag=.012;hold=1.024
        if q>137 and i in (1,2):db+=1.2
    elif p=='05p':hold=.89 if d<=.25 else 1.041
    elif p=='05f':
        if i==4:hold=1.08;lag=-.011;db+=2
        elif i<2:hold=.89;db-=.55
    elif p=='06p':
        if 72<=q<90 or 138<=q<156:db+=2.3 if (q<90 and i==0 or q>=138 and i==3) else -1.6
        elif q<24:lag=0.0009*(k-57)
    elif p=='06f':
        if (i==3 and q<13 or i==2 and 24<=q<37 or i==1 and 60<=q<72 or i==3 and 120<=q<150):db+=1.6;hold=1.035
        if 84<=q<103:db-=1.35;hold=.88
    elif p=='07p':db+=2.45 if i==1 else -.83 if i==0 else 0
    elif p=='07f':
        if i>=2:hold=1.11;lag=.006
        else:hold=.84;lag=-.005
        if i==2 and 107<=q<108:db+=1.3;lag=.024
        if i==1 and 108<=q<110:db-=1.65;hold=.72
        if i==0 and 110<=q<112:db+=2.6
        if q>=152 and d>=1:hold=1.14;db+=1.2
        if q>=180:hold=.78
    elif p=='08p':db+=1.82 if i==0 else -1.45 if i==1 else -.05
    elif p=='08f':
        if 106.875<=q<112 or 116<=q<120:
            if i==1:db+=3.25;hold=1.06;lag=-.012
            if i==0:db-=2.25;hold=.78
        if 130<=q<136:db-=1.9
    elif p=='09p':db+=1.25 if i==0 else -2 if i==4 else 0
    elif p=='09f':
        if d>=2:db+=1.1
        if q>148 and i!=0:db+=.6
    elif p=='10p':
        if q<55:db+=1.65 if i==0 else -.9
        else:hold=.86 if d<=.5 else .97
    elif p=='10f':
        if i==0:db+=2.35;hold=1.03
        if i==1:db-=1.55;hold=.86
        if i==2:lag=.01
    elif p=='11p':hold=1.08 if q%1.5==0 else .88
    elif p=='11f':
        if i==0:
            db+=1.7 if q<172 else -2.1 if q<179 or q>=216 else 0
            hold=.8 if q<172 else .93
        if q>=172 and q<176 and i!=0:db+=1.7;lag=.011
    elif p=='12p':hold=.919 if q%4+d>=4 else 1.02
    elif p=='12f':
        if q>192:db+=3 if i==4 and q<219 else -1.95 if i==0 else .65 if i in (1,2) else -.35
    elif p=='13p':db+=1.52 if i==0 else -.9;lag=.01 if i==0 else -.005
    elif p=='13f':
        hold=.84 if d<.5 else 1.04
        if q>153:db+=1.4 if i in [1,2] else -.72
    elif p=='14p':db+=.7 if i==1 else 0
    elif p=='14f':
        if q>190:db+=1.6 if d>=2 else -.55
    elif p=='15p':
        if i==2:db-=1.86
        elif i==0:hold=1.01 if q%1.5==0 else .79
    elif p=='15f':
        if 165<=q<185:db+=2.16 if i==3 else -.55 if i==0 else 0
    elif p in ('16p','16f'):
        if i>=3:
            db+=.85 if i==3 else -.38;hold=.86 if i==3 else 1.03
        elif p=='16f' and 170<q<212:db-=1.75
    elif p=='17p':db+=1.62 if i==0 else -.76;hold=1.06 if i==2 else 1
    elif p=='17f':
        if i==4:db+=2.38;hold=1.044;lag=.012
        if 78<=q<96:hold=.85
        if 192<=q<195:db-=1.46
        if i!=4 and 216<=q<233:db-=1.88
    elif p in ['18p','18f']:
        if d<=.5:hold=.78
        if p=='18f':db+=1.36*arc((q-210)/70)-.7
    elif p=='19p':db+=1.22 if i==0 else -.45
    elif p=='19f':
        if q<157.5:
            hold=[1.19,.82,.76,1.055][i]
            if i==0 and q%3==1:db+=1.85;lag=.014
            if i==2:db+=1.05
            if i==3 and q%6 in [0,3]:db+=1.16
        else:hold=.935 if d<2 else .82
    elif p=='20p':
        if d<.5 and k<64:db+=1.82
        if q%1==0:hold=1.1
    elif p=='20f':
        if i==0 and (40<=q<48 or 228<=q<236) and k<61:db+=3.5;hold=.77
        if i==14 and (48<=q<56 or 222<=q<228):db+=3.2;hold=.83
        if 152<=q<185:db+=3.3 if i>=19 else -2.45 if i<9 else -1.4
        if 186<=q<=228:
            if end-q<2:db+=2.3
            if d<=.25:db+=1.32
    elif p=='21p':db+=1.26 if i in (0,2) else -.73
    elif p=='21f':
        if 164<=q<195:db+=1.35 if i>=16 else -.85
        if q>=216:db+=1.67 if i==18 and q>=252 else -.35 if k>75 else 0
    elif p=='22p':lag=-.012 if k<45 else .012;hold=.958 if d>=2 else 1.0
    elif p=='22f':
        angle=math.tanh((q-136)/26)
        db+=angle*(2.25 if i in [1,2,3] else -1.86 if i!=5 else .15)
    elif p=='23p':db+=1.56 if i==2 else -.3
    elif p=='23f':
        if i==2:db+=1.38;hold=1.08
        if q>=296 and d<=.5:hold=.83
    elif p=='24p':db+=1.65 if i==2 else -.38;hold=.96 if i==2 else 1
    elif p=='24f':
        rung={23:211.5,15:213,16:219.5,14:221,6:227.5,0:229}.get(i,999)
        if 211.5<=q<236:db+=3.4 if 0<=q-rung<8 else -2.8
        if q>=236 and i in (7,10):db+=1.82
        if q>=244:lag+=.024*sin(i*.91);db-=1.74 if k>74 or k<38 else .48
    elif p=='25f':lag=.011 if i else -.011;db+=(1 if i else -1)*sin((q-48)*pi/96)
    elif p=='26f':hold=.9 if i==0 else 1.02
    elif p=='27f':db+=1.44 if d>1 else -.14
    elif p=='28f':
        if 68<=q<132:db+=1.23 if i in (1,2) else -.32
    return db,hold,lag
def compile_score(p,edition):
    air=edition=='air'
    score=json.loads(src(p).read_text())
    m=score['metadata']; v=score['voices']; n=len(v)
    log=[]
    if air:
        from arrangement import revise,parts
        revise(p,score,log)
    scale,touch,rubato,wet,decay,tint,slow=desk[p]
    bar=m['meter'][0]*4/m['meter'][1]
    if air:
        wet*=1.13;decay*=1.13
        if p in ['07f','19f','11f','23f']:wet*=.81
        if p in ['21f','20f','24f','06f']:wet*=.84
        scale*={'01p':.986,'04f':1.04,'06f':.98,'08p':1.01,'10f':1.03,'13f':1.02,'14f':1.045,'20f':.965,'23f':1/scale,'26f':.97,'28f':1,'29f':1}.get(p,1)
    m=copy.deepcopy(m)
    tm=m.get('tempo_map',[])
    j=len(tm)-1
    if j>=1 and len(tm[j])==2 and tm[j][0]==tm[j-1][0]:j-=1
    k=j
    while k>=0 and len(tm[k])>2:k-=1
    if j>k and k>=0:
        for r in range(k+1,j+1):tm[r][1]=tm[k][1]+(tm[r][1]-tm[k][1])*slow
    pts=tempo_points(m)
    final=max(x['t']+x['d'] for w in v for x in w['events'])
    def clock(q):
        s=seconds_at(q,pts)/scale
        # Flexible downbeats, with a stationary clock at important rhetorical silences.
        if p=='08f' and 98<=q<=106 or p=='17f' and 210<=q<=217 or p=='21f' and q>=198 or p=='24f' and q>=200:return s
        return s+rubato*(.73*sin(q*pi/bar*2)+1.37*sin(q*pi/(2*bar))+.5*sin(q*pi*2/(bar*3)))
    marker=score.get('subject_entries',[])
    entries=[[float(x['t']) for x in marker if x['voice']==i] for i in range(n)]
    event=[]
    for i,w in enumerate(v):
        seq=sorted(w['events'],key=lambda r:r['t']);end=max([r['t']+r['d'] for r in seq] or [0])
        for j,x in enumerate(seq):
            q,d,k=x['t'],x['d'],x['p'];u=x.get('v',70)
            db,hold,lag=interpret(p,q,i,k,d,n,u,end,air)
            # Hairpin keyed to a subject entrance. Articulation follows contour and register.
            since=min((q-q1 for q1 in entries[i] if q>=q1),default=1e4)
            subject=since<min(1.5*bar,5.5)
            if subject:db+=1.3*exp(-since*.25)
            if p not in ['01p','20f','21f','26f']:
                db+=.76*sin(q*pi/(2*bar)-1+i*.63)+.29*cos(q*2*pi/bar)
                lag+=.0047*sin(2*pi*q/(bar*2)+i*.537)
                if j>0 and d>=.45:lag+=.003*limitdir(k-seq[j-1]['p'])
            if p=='01p':lag=0
            if q==0:lag=max(0,lag)
            t=max(0,clock(q)+lag)
            f=clock(q+d)-clock(q)
            gate=x.get('gate',.97)*hold
            if d<2:gate*=touch
            else:gate*=.998
            if j+1<len(seq) and seq[j+1]['p']==k:gate=min(gate,.92)
            if p=='08f' and q<100 and q+d==100:gate=min(gate,.98)
            if p=='17f' and q==213:gate=.997
            if p=='21f' and q>=198:gate=x.get('gate',.97)
            if q+d>=final-.01 and slow<.3:gate=min(gate,.86)
            stop=t+max(.035,f*gate)
            cents=x.get('cents',0)+(0 if p=='09p' or m.get('cents_reference')=='equal' and 'cents' in x else well[k%12])
            pan=clamp((k-61)*.013,-.54,.54)
            inst=0;shade=0
            if air:
                inst,adj,pan,shade,stop,cents=parts(p,q,x,i,n,t,stop,pan,cents,w,subject,clock)
                db+=adj
            vel=round(clamp(u+db*3.45,7,115))
            amp=10**((db-(vel-u)/3.45)/20)
            # For generated pipes and strings keep the underlying dynamics and continuous gains.
            if inst>=128:amp=10**(db/20);vel=u
            event.append([round(t,5),round(stop,5),k,int(vel),round(cents,4),inst,round(amp,5),round(pan,4),round(shade,4),i,round(q,5),int(subject),round(d,5)])
    event.sort()
    cues=[(x['t'],x['label']) for x in m.get('markers',[])]
    pad=clamp(decay*1.29,2.05,4.02)
    if p=='21f':pad=3.8
    if p=='24f':pad=5.3
    length=max(clock(final)+pad,max(e[1] for e in event)+1.95)
    result=dict(p=p,edition=edition,scoreTime=clock(final),seconds=length,room=[wet,decay,tint],meter=bar,notes=event,voices=[w['name'] for w in v],end=final,clock=[round(clock(i/2),5) for i in range(math.ceil(final*2)+1)],entries=marker,cues=cues,changes=log,title=m['subtitle'],composer=m.get('composer','Sam and Claude'))
    if air and p in ('07f','11f'):
        import comedy
        result=comedy.revise(result,p)
    if air and p=='24f':
        import finale
        result=finale.revise(result)
    return result
def limitdir(x):return 1 if x>0 else -1 if x<0 else 0
