"""The timing of the four readings. A common beat, independent fingers."""
import math, sys, json, copy
from xml.etree import ElementTree as ET
import numpy as np
from river import ROOT,HERE,OUT,TEMP,store,prelude,fugue
sys.path[:0]=[str(HERE.parent/'cantabile/code'),str(HERE.parent/'lantern')]
import notation
from render_music import seconds_at,tempo_points

# Bar / quarter pulse / soprano to bass. The closer the voices, the
# more responsibility for the phrase passes into the inner voices.
shape={
 'prelude':[
 (1,99,61,49,49,48),(3,101,66,50,51,50),(4,100,63,51,48,53),
 (5,100,64,50,51,48),(6.8,101,70,56,50,55),(8.7,94,51,43,42,42),
 (9,100,60,56,46,51),(11,102,64,58,47,53),(12.8,99,58,52,46,49),
 (13,97,48,63,45,44),(15,98,51,67,50,48),(16.9,97,55,59,48,46),
 (17,105,62,54,54,52),(18.6,106,67,61,55,58),(20,105,73,58,56,57),
 (21.5,103,78,62,58,60),(22,101,65,54,52,50),(22.8,98,58,49,46,46),
 (23.6,96,50,41,41,47),(24,96,54,42,42,52),(25,102,53,49,47,49)],
 'fugue':[
 (1,103,55,60,49,48),(2,104,56,63,51,51),(4.5,104,50,51,62,52),
 (6.5,105,54,56,61,51),(8,104,56,54,52,64),(11.5,103,69,60,53,56),
 (13.5,102,68,56,64,55),(16,102,69,58,61,61),(17.6,100,76,62,61,62),
 (19,92,61,56,52,54),(20,100,48,48,44,44),(21,98,52,46,47,45),
 (23.5,98,54,49,48,57),(26.5,101,52,48,61,56),(29.5,102,54,65,53,52),
 (32.7,101,57,54,51,50),(33,108,62,56,54,55),(36.8,108,55,50,60,61),
 (40.9,109,58,66,52,53),(42.9,110,54,52,64,65),(45,112,69,64,66,64),
 (47,111,73,66,70,63),(48,101,77,66,64,62),(49,102,72,64,66,62),
 (50.5,103,76,63,63,68),(51.3,102,81,66,62,71),(53.8,97,72,61,56,60),
 (54,99,72,60,55,60),(55.5,100,69,58,54,59),(56.9,97,65,56,53,54),
 (57,96,60,65,48,53),(58,90,53,48,46,49),(59,82,52,44,43,45)],
 'after':[
 (1,74,58,50,46),(3,75,56,59,48),(5,76,58,53,48),(8,77,65,56,51),
 (9,74,59,55,46),(11,74,54,56,46),(12,76,60,51,48),(14,77,64,58,52),
 (15,77,70,60,54),(16,76,63,58,52),(17,74,55,65,52),(18,74,52,59,47),
 (19,74,61,52,47),(21,73,51,60,47),(22,73,49,54,46),(24,72,57,50,48),
 (25,71,48,56,46),(26,70,45,54,46),(27,65,44,46,43),(28,58,40,43,43)]}
durations=dict(mirror=(4,44),prelude=(6,24),fugue=(4,58),after=(3,27))
def perform(name,s):
    m=s['metadata']
    length,bars=durations[name]
    end=length*bars
    if name in shape:
        table=np.array(shape[name])
        x=(table[:,0]-1)*length
        m['tempo_map']=[[float(q),int(v),'ramp']for q,v in zip(x[1:],table[1:,1])]
        m['bpm']=int(table[0,1])
    clock=tempo_points(m)
    tm=[round(seconds_at(j/2,clock),7) for j in range(2*end+1)]
    def when(q):return float(np.interp(2*q,np.arange(len(tm)),tm))
    notes=[];pedal=[];ring=[]
    for i,line in enumerate(s['voices']):
        events=line['events']
        for j,e in enumerate(events):
            p,d,q=e['p'],e['d'],e['t']
            b=q/length+1
            ct=e.get('cents',TEMP[p%12])
            later=events[j+1] if j+1<len(events) else {}
            rpt=later.get('p')==p
            top=any(a['voice']==i and a['t']==q for a in s['subject_entries'])
            if name=='mirror':
                v=e['v'];gate=e['gate']
            else:
                v=np.interp(q,x,table[:,i+2]) if i<4 else 39
                pulse=1.5 if name=='prelude' else (2 if name=='fugue' else 1)
                if i<4:
                    v+=1.7*math.sin(q*.83+i*1.43)
                    v+=2 if q%pulse==0 else -1.5
                    v+=2.4 if q%length==0 else 0
                    v+=2 if d>=pulse*1.5 else 0
                    if top:v+=1.7
                    if p>=83:v-=(p-82)*.56
                if name=='prelude':
                    gate=[.985,.964,.923,.866,.715][i]
                    if d<=.5:gate-=.075 if q%1.5==1 else .018
                    if i==0 and b>22:gate=1
                    if i==4:v=36+b*.31
                if name=='fugue':
                    gate=.973 if d>=1 else .94
                    if top:gate=.941
                    if b>=33 and b<48:gate=.911 if d>=1.5 else .945
                    if b>=48:gate=.983
                    if b>=58:gate=1
                if name=='after':
                    gate=[.94,.955,.842][i]
                    if d>1:gate=.971
                    if i<2 and q%3==2:gate=.81
                    if b>=25:gate=.95
                if rpt:gate=min(gate,.864)
            vel=max(28,min(round(float(v)),88))
            # One onset for each pitch, a limit to spreading a chord.
            lag=(.004,.001,-.003,-.006,0)[i]+.003*math.sin(q*2.3+i*1.7)
            on=max(0,when(q)+lag)
            off=min(tm[-1],on+(when(q+d)-when(q))*gate)
            if later:off=min(off,when(later['t'])-.014)
            e.update(v=vel,gate=round(gate,4))
            notes.append([round(on,6),round(off,6),p,vel,ct,0,1,0,0,i,q,int(top),d])
    if name=='prelude':
        ring=[3,27,75,123,130.5]
        for b in (1,2,3,4,5,6,8,9,13,14,15,17,18,19,20,21,22,23,24):
            a=(b-1)*6
            pedal.append([a+.15,a+(2.73 if b!=24 else 5.98),.72 if b<21 else .83])
    if name=='fugue':
        ring=[42,66,188,196,200,212,224]
        for b in (8,11.5,13.5,16,17,18,19,23.5,27,33,37,41,43,48,50,51,52,53,54,57,57.5,58):
            a=(b-1)*4
            pedal.append([a+.06,a+(1.78 if b<58 else 3.96),.65 if b<48 else .82])
    if name=='after':
        for b in (1,3,8,12,15,17,19,25,27):
            a=(b-1)*3;pedal.append([a+.04,a+(.91 if b!=27 else 2.97),.59 if b<25 else .80])
    if name=='mirror':
        for b in (1,5,13,16,18,22,30,32,34,41,43,44):
            a=(b-1)*4;pedal.append([a+.04,a+(.91 if b!=44 else 3.98),.58 if b<43 else .85])
    return dict(p=name,title=m['subtitle'],notes=sorted(notes),voices=[v['name']for v in s['voices']],
                meter=length,end=end,clock=tm,scoreTime=tm[-1],seconds=round(tm[-1]+3.5,6),pedal=pedal,ring=ring,
                room=[.18,2.05,0],cues=[[j['t'],j['label']] for j in m['markers']],entries=s['subject_entries'])
def build(name):
    if name=='after':from swallow import score
    if name=='mirror':from mirror import score
    if name=='prelude':score=prelude
    if name=='fugue':score=fugue
    s=score()
    a=perform(name,s)
    xml=OUT/(name+'.musicxml')
    notation.engrave(s,xml,a)
    doc=ET.parse(xml)
    notation.mark_score(doc,a,False)
    for p in ('./work/work-title','movement-title'):
        el=doc.find(p);el.text=el.text.replace('Cantabile','Vespers')
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    mid=OUT/(name+'.mid')
    notation.write_midi(mid,a,sig)
    mid.write_bytes(mid.read_bytes().replace(b'Cantabile',b'Vespers  '))
    notation.verify_midi(mid,a)
    store(name,s)
    store(name+'-take',a)
    print(name,len(a['notes']),a['scoreTime'],a['voices'])
    return a
if __name__=='__main__':
    for name in sys.argv[1:] or durations:build(name)
