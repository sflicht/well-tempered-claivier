"""A device-independent concert score. Audio level is calibrated using the same DSP on Node."""
import json, subprocess, sys, os
from pathlib import Path
from data import R,landmarks,fmarks,titles
from catalogue import names,roman,gaps
def build(calibrate=False):
    data={}
    fmarks[15]=[[20,'The first foot'],[26.5,'The answer'],[152,'Silence'],[225.5,'The Hamburg guest'],[238,'Almost together'],[260,'Major']]
    levels=R/'stage/levels.json'
    gain={} if not levels.is_file() else json.loads(levels.read_text())
    for ed in ('air','ink'):
        data[ed]=[]
        for no in [*range(1,29+(ed=='air'))]+([31] if ed=='air' else []):
            i=no-1
            track=dict(no=no,ed=ed,roman=roman[i],key=names[i],m=[],cut=0)
            for k in ('pf' if no<=24 else 'f'):
                key=f'{no:02d}{k}'
                s=json.loads((R/ed/(key+'.json')).read_text())
                pre=k=='p'
                if pre: track['cut']=round(round((s['scoreTime']+gaps[i])*44100)/44100,6)
                else: track['seconds']=round(track['cut']+s['seconds'],6)
                cues=s['cues'] if no==31 else [x[:] for x in (landmarks if pre else fmarks)[i] if x[0]<s['end']]
                if ed=='air' and k=='f':
                    if no==7:cues=[[72,'Quarrel'],[107,'The theft'],[112,'The tenor steals it back'],[178,'One last E♭']]
                    if no==11:cues=[[148,'Stuck on C'],[167,'Wrong entrance'],[172,'Correction'],[226,'The last lesson']]
                    if no==24:cues=[[134,'Two visitors'],[168,'The slow subject'],[171.5,'I interrupts V'],[184,'VIII'],[191.5,'Back in C'],[208,'Arrival'],[211.5,'Three octaves'],[236,'Mirror wedge'],[244,'All twenty-five'],[249,'The last two']]
                if ed=='ink':
                    repl={'Missing bass':'Evasions','Anticipation':'F♯','F before the cadence':'Third station'}
                    for c in cues:c[1]=repl.get(c[1],c[1])
                ev=[[round(t,4),round(end,4),p,round(vel*amp,1),voice,q,d,sub,round(cents,3),z-128 if z>=128 else 15,round(amp,4),round(pan,3),round(shade,3)] for t,end,p,vel,cents,z,amp,pan,shade,voice,q,sub,d in s['notes']]
                label=ed+key
                track['m'].append(dict(ed=ed,no=no,key=names[i],roman=roman[i],pre=pre,title=s['title'] if no==31 else titles[i][not pre],bar=s['meter'],end=s['end'],duration=track['cut'] if pre else s['seconds'],b=s['clock'],e=ev,voices=s['voices'],cues=cues,room=s['room'],id=label,gain=gain.get(label,1),entries=[[e['t'],e['voice'],e.get('label','')] for e in s['entries']]))
            data[ed].append(track)
    routes={}
    for file in sorted((R/'garden').glob('???.json')):
        s=json.loads(file.read_text());n=file.stem
        ev=[[round(t,4),round(end,4),p,round(vel*amp,1),voice,q,d,sub,round(cents,3),z-128 if z>=128 else 15,round(amp,4),round(pan,3),round(shade,3)] for t,end,p,vel,cents,z,amp,pan,shade,voice,q,sub,d in s['notes']]
        name='The Forking Garden'
        m=dict(ed='air',no=30,key='G minor',roman='G',pre=False,title=name,bar=3,end=120,duration=s['seconds'],b=s['clock'],e=ev,voices=s['voices'],cues=s['cues'],room=s['room'],id='garden'+n,gain=3.05,entries=[[e['t'],e['voice'],e['label']]for e in s['entries']],forks=list(map(int,n)))
        routes[n]=dict(ed='air',no=30,key=name,roman='G',m=[m],seconds=s['seconds'],cut=0,path=n)
    (R/'stage/routes.json').write_text(json.dumps(routes,ensure_ascii=False,separators=(',',':')))
    file=R/'stage/data.json' 
    file.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    if calibrate:
        subprocess.run(['node',R/'code/calibrate.cjs'],check=True)
        build()
if __name__=='__main__':build('--calibrate' in sys.argv)
