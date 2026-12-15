"""The Clock and the Moth. A double invention in two metres."""
from pathlib import Path
import json,math,os,re,sys
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'cantabile/code'))
from grand import Grand,wav,R
import notation

def manuscript(file='folio.txt'):
    voices=[dict(name=label,clef=clef,events=[]) for label,clef in
            zip(('Moth I','Moth II','Clock I','Clock II'),('treble','bass','treble','bass'))]
    cues=[]
    j=0
    for raw in (HERE/file).read_text(encoding='utf8').splitlines():
        row=raw.strip()
        if not row or row.startswith('#'):continue
        if row.startswith('@'):
            cues.append(dict(t=j*3,label=row[1:].strip()))
            continue
        assert len(row.split('|'))==4,(j+1,row)
        for i,part in zip([0,2,1,3],row.split('|')):
            q=j*3
            events=voices[i]['events']
            if part.strip()=='-':continue
            for token in part.split():
                s,_,length=token.partition('/')
                d=float(length or 1)/2
                if s=='~':
                    assert events[-1]['t']+events[-1]['d']==q
                    events[-1]['d']+=d
                elif s!='-':
                    c,a,n=re.fullmatch('([a-g])([b#]?)([1-6])',s.rstrip('!.')).groups()
                    p=(1+int(n))*12+[9,11,0,2,4,5,7][ord(c)-97]+{'b':-1,'#':1,'':0}[a]
                    pitch=c+{'b':'es','#':'is','':''}[a]
                    events.append(dict(t=q,p=p,d=d,v=60,spell=pitch,accent='!'in s,short='.'in s))
                q+=d
            if q!=j*3+3:raise ValueError((j+1,i,part,2*(q-j*3)))
        j+=1
    m=dict(title='The Well-Tempered clAIvier',subtitle='The Clock and the Moth',composer='OpenAI Codex for Sam',
        key='D',mode='minor',meter=[3,4],bpm=81,tempo_text='Andante, con moto',markers=cues,
        score_layout=dict(staff_meters={'2':[[0,6,8]],'3':[[0,6,8]]}))
    return dict(metadata=m,voices=voices,subject_entries=[]),j

# Bar number, quarter pulse, soprano, tenor, alto, bass.
shaping=[
 (1,81,55,51,61,54),(4,82,51,46,53,55),(5,81,65,51,43,49),(8,82,61,52,52,48),
 (9,82,60,48,49,61),(11,81,57,49,52,50),(13,83,62,49,58,50),(15,82,66,50,52,46),(16,80,56,45,49,49),
 (17,81,62,52,45,45),(20,82,60,52,50,48),(23,81,53,45,46,51),(24,79,52,47,48,47),
 (25,83,61,48,48,61),(27,84,59,52,60,53),(30,84,64,56,60,56),(32,82,53,46,46,48),
 (33,90,53,49,61,54),(35,90,58,49,54,65),(37,91,66,48,46,50),(39,91,57,64,50,52),
 (42,92,64,54,56,56),(46,92,73,59,61,61),(47,90,64,55,48,49),(48,85,52,44,41,47),
 (49,80,54,49,42,41),(51,80,61,51,43,39),(53,81,55,47,46,44),(56,82,62,50,48,50),
 (58,82,63,58,53,54),(61,83,69,60,55,57),(64,84,71,57,59,60),(66,82,78,62,62,68),
 (68,81,67,58,56,59),(69,81,60,50,55,59),(71,81,67,54,55,59),(73,76,51,49,41,47),
 (74,81,55,49,49,44),(76,81,57,50,49,43),(78,80,53,45,45,40),(79,77,49,44,41,38),(80,68,53,43,38,36),
]
def play(score,bars,curve=shaping):
    x=np.asarray(curve)
    q0=(x[:,0]-1)*3
    end=bars*3
    tempo=np.interp(np.arange(end*2)/2+.25,q0,x[:,1])
    clock=np.r_[0,np.cumsum(30/tempo)]
    def time(q):return float(np.interp(q*2,np.arange(len(clock)),clock))
    notes=[]
    for i,line in enumerate(score['voices']):
        for j,e in enumerate(line['events']):
            q,p,d=e['t'],e['p'],e['d']
            # Independent weights under each hand, a shared unforced pulse.
            group=1.5 if i>=2 else 1
            up=(q%group)/group
            v=float(np.interp(q,q0,x[:,i+2]))
            v+= (2.3 if up==0 else -1.4) + (1.4 if not q%3 else 0)
            v+=1.7*math.sin(q*1.31+i*.78)+(2 if d>1 else -2 if d<.5 else 0)
            v+=4 if e['accent'] else 0
            v-=max(0,p-77)*.3
            v=max(27,min(round(v),85))
            gate=[.995,.978,.84,.86][i]
            if i>=2:gate+=.089 if d>=1 else -.11 if up>.5 else 0
            if e['short']:gate=.48
            if j+1<len(line['events']) and line['events'][j+1]['p']==p:gate=min(gate,.865)
            lag=(.002,.006,-.003,-.002)[i]+.004*math.sin(q*2+i)
            on=max(0,time(q)+lag)
            off=min(clock[-1],on+gate*(time(q+d)-time(q)))
            e.update(v=v,gate=gate)
            notes.append([round(on,6),round(float(off),6),p,v,0,0,1,0,0,i,q,int(e['accent']),d])
    return dict(p='lantern',title=score['metadata']['subtitle'],notes=sorted(notes),voices=[v['name']for v in score['voices']],
          end=end,meter=3,clock=list(clock),scoreTime=clock[-1],seconds=clock[-1]+3.8,room=[.19,2.37,0],
          pedal=[],cues=[[m['t'],m['label']]for m in score['metadata']['markers']],entries=[])
def extract(a,ix):
    return dict(a,notes=[x for x in a['notes'] if x[9] in ix])
def instrument():
    return Grand(os.environ.get('BANK',ROOT/'bank'))
if __name__=='__main__':
    s,n=manuscript()
    a=play(s,n)
    folder=ROOT/'work'
    folder.mkdir(exist_ok=True)
    (folder/'song.json').write_text(json.dumps(s,ensure_ascii=False))
    (folder/'timing.json').write_text(json.dumps(a,ensure_ascii=False))
    print(n,'bars',len(a['notes']),'notes',a['seconds'],'seconds')
    if '--draft' in sys.argv:
        wav(folder/'draft.wav',instrument().render(a))
