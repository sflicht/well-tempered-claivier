"""A loose leaf to be found between the hours, after the numbering was closed."""
from house import *
import numpy as np
from render_music import temperament_offsets
import itertools, subprocess as sp
R=44100
def echoes():
    def read(k,i,q,n,stride=1,move=0):
        a=data('performances',k)
        notes=[v for v in a['notes'] if v[9]==i and v[10]>=q][::stride][:n]
        assert notes[0][10]==q and len(notes)==n
        return [z[2]+move for z in notes]
    specs=[
       ('Prelude I','Fugue VIII',read('01p',1,64,8),read('eight',1,0,8),7,'E♭','D'),
       ('Prelude XIII','Prelude XIV',read('13p',0,0,6),read('14p',0,0,6),0,'A♯','A'),
       ('Fugue XIX','Prelude XX',read('19f',1,157.5,7),read('20p',0,88,7,2),5,'C♯','C'),
       ('The Clock and the Moth','The Thirteenth Hour',read('lantern',2,0,6,move=12),read('hour',0,0,6),3,'F','F♯')
    ]
    for _,_,a,b,i,_,_ in specs:
        assert [j for j,(x,y) in enumerate(zip(a,b)) if x!=y]==[i] and abs(a[i]-b[i])==1
    return [dict(left=l,right=r,a=a,b=b,index=i,**{'from':old,'to':new}) for l,r,a,b,i,old,new in specs]
def pitch(s):
    return 12*(int(s[-1])+1)+'C D EF G A B'.index(s[0])+s.count('#')-s.count('b')
# Four pairs of phrases, followed by an eight-bar chorale for four singers.
# 1 and 2 mark the two spellings. Rearticulate the dissonance at the
# beginning of bar six. Give the 6-5 and the 4-3 a beat each.
rows=[
'D4 G4 A4 Bb4 | C5 Bb4 A4 G4 | F4 G4 A4 Bb4 | G4:2 F4:2 | G4 A4 Bb4:2 | Bb4:3:1 A4:1:2 | A4:2 G4:2 | G4 F#4 G4:2',
'Bb3 D4:3 | C4 D4:1.5 C4:.5 D4 | C4 D4 F4:2 | Eb4:2 C4 D4 | Eb4:2 D4 Db4 | Db4:2:1 C4:2:2 | C4:2 Bb3 C4 | Bb3 D4:3',
'G3:2 F#3 G3 | G3:2 F#3 G3 | A3 Bb3 C4 Bb3 | Bb3:2 A3 Bb3 | Bb3:.5 G3:.5 F3:3 | Eb3:4:1 | D3:3:2 Eb3 | G3 A3 B3:2',
'G2 Bb2 A2 G2 | Eb3 D3 C3 Bb2 | A2 G2 F2 Bb2 | Eb3 C3 F2 Bb2 | Eb3 C3 Bb2 Ab2 | F2:4:1 | F#2:2:2 G2 C3 | D3 D2 G2:2'
]
def manuscript():
    pairs=echoes();voices=[]
    for row in rows:
        line=[]
        for bar in row.split('|'):
            elapsed=0
            for item in bar.split():
                fields=item.split(':')
                p,d,m=(fields+['1','0'][len(fields)-1:])
                elapsed+=float(d)
                line.append([p,float(d),int(m)])
            assert elapsed==4,(bar,elapsed)
        voices.append(line)
    old={e['a'][e['index']]%12 for e in pairs}
    new={e['b'][e['index']]%12 for e in pairs}
    for i,pcs in enumerate((old,new),1):
        assert {pitch(n)%12 for v in voices for n,d,x in v if x==i}==pcs
    doc=dict(pairs=pairs,voices=voices,bpm=64)
    put(OUT/'echoes.json',doc)
    return doc
def check(doc):
    for step in (1,2):
        prev=None
        for qi in range(0,64,step):
            current=[sum(([pitch(n)]*int(d*2) for n,d,m in v),[])[qi] for v in doc['voices']]
            assert all(a>b for a,b in zip(current,current[1:]))
            if prev:
                for i,j in itertools.combinations(range(4),2):
                    a,b=(prev[i]-prev[j])%12,(current[i]-current[j])%12
                    assert a!=b or b not in (0,7) or (current[i]-prev[i])*(current[j]-prev[j])<=0
            prev=current
    for q in [20,24]:
        chord={sum(([pitch(n)]*int(d*2) for n,d,m in v),[])[q*2]%12 for v in doc['voices']}
        assert chord==({3,5,10,1} if q==20 else {2,6,9,0}),chord

def play(doc):
    from sound import piano,level
    import notation
    part=[];places=[];t=.21
    well=temperament_offsets('bach-lehman')
    def attack(on,off,p,v,i):
        part.append([round(on,6),round(off,6),p,v,well[p%12],0,1.,0,0,i,0,0,1])
    # Remove accompanying parts. Give each pair one pulse on one instrument.
    # The 6th note in XIII is held to the end of the turn in both statements.
    rhythms=[[1,1,1.5,.5,.5,.5,.5,1],[1,1.5,.25,.125,.125,1],[1,.5,.5,.5,.5,.5,1],[1]*6]
    for j,row in enumerate(doc['pairs']):
        for h,who in enumerate('ab'):
            places.append(round(t,5))
            for i,(p,d) in enumerate(zip(row[who],rhythms[j])):
                v=[55,58,54,52][j]+(3 if i==row['index'] else 0)-h*2
                sec=d*[.625,.79,.615,.552][j]
                attack(t,t+sec*(.935 if d>.25 else .9),p,v,0)
                t+=sec
            t+=.41 if h==0 else 1.0
    places.append(round(t,5))
    # The ninth phrase is a chorale. The four corrected pitches enter at
    # different times but meet on the first beat of bar seven.
    q=np.arange(65)*.5
    pace=np.interp(q,[0,3,6,8,11,15,16,18,20,22,24,26,28,29,30,32],
                     [64,65,65,64,65,61,64,63,59,60,58,62,61,58,51,47])
    c=np.r_[0,np.cumsum(30/pace[:-1])]
    parts=[]
    for i,v in enumerate(doc['voices']):
        pos=0;events=[]
        for name,d,mark in v:
            p=pitch(name)
            beat=int(2*pos)
            by=[.0,.008,.014,.006][i]
            on=t+c[beat]+by
            off=t+c[int(2*(pos+d))]+by-(.024 if d>=1 else .04)
            vel=round(np.interp(pos,[0,4,7,11,15,18,20,23,24,26,30],[56,62,54,56,48,55,54,56,53,49,43]))
            attack(on,off,p,vel-[0,8,7,5][i]+(3 if mark else 0),i)
            part[-1][10:]=[pos,0,d]
            events.append(dict(t=pos,p=p,d=d,spell=name[0].lower()+('is' if '#' in name else 'es' if 'b' in name else ''),v=vel))
            pos+=d
        parts.append(dict(events=events,clef='treble' if i<2 else 'bass',name=['Soprano','Alto','Tenor','Bass'][i]))
    piece=dict(metadata=dict(title='The Proofreader',key='G',mode='minor',meter=[4,4],bpm=64,composer='OpenAI Codex for Sam'),voices=parts,subject_entries=[])
    a=dict(p='proofreader',clock=c.tolist(),end=32,meter=4,seconds=c[-1]+3,scoreTime=c[-1],notes=[],voices=[v['name']for v in parts],pedal=[],title='The Proofreader')
    for n in sorted(part):
        if n[0]>=t-1e-4:a['notes'].append([n[0]-t,n[1]-t]+n[2:])
    mid=OUT/'The-Proofreader.mid'
    xml=mid.with_suffix('.musicxml')
    notation.engrave(piece,xml,a)
    import xml.etree.ElementTree as ET
    docxml=ET.parse(xml)
    notation.mark_score(docxml,a,False)
    docxml.find('work/work-title').text='The Well-Tempered clAIvier · The Book of Hours'
    docxml.find('movement-title').text='The Proofreader'
    docxml.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    notation.write_midi(mid,a,sig)
    notation.verify_midi(mid,a)
    places.extend([t+c[40],t+c[44],t+c[46],t+c[48],t+c[52],t+c[60]])
    doc['turns']=[round(float(t+c[2*q]),4) for q in (16,28)]
    doc['times']=[round(float(x),4) for x in places]
    put(OUT/'echoes.json',doc)
    music=dict(seconds=round(t+c[-1]+3.75,5),room=[.30,1.25],notes=sorted(part),pedal=[])
    y=piano().render(music)
    y*=min(.068/level(y),.79/np.max(np.abs(y)))
    y[-R:]*=np.linspace(1,0,R)[:,None]
    out=OUT/'The-Proofreader.mp3'
    sp.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','44100','-ac','2','-i','-',
            '-metadata','title=The Proofreader','-metadata','album=The Book of Hours · Loose leaf',
            '-metadata','artist=OpenAI Codex for Sam','-metadata','comment=Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0. Retuned, voiced and mixed.',
            '-c:a','libmp3lame','-b:a','224k',out],input=y.astype('<f4').tobytes(),check=True)
    print(len(part),'attacks,',round(len(y)/R,3),'seconds.',doc['times'])
if __name__=='__main__':
    doc=manuscript();check(doc);play(doc)
