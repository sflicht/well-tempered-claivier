"""Re-read every Type 1 MIDI and compare its actual note-ons and note-offs with the performance."""
from pathlib import Path
from struct import unpack
from collections import defaultdict
import json
def check(path):
    data=path.read_bytes()
    assert data[:4]==b'MThd'
    length,kind,n,ppq=unpack('>IHHH',data[4:14])
    assert (length,kind,ppq)==(6,1,1920)
    score=path.with_suffix('.json') if path.parent.name=='garden' else path.parent.parent/(path.stem+'.json')
    a=json.loads(score.read_text())
    assert n==len(a['voices'])+1
    def vl():
        nonlocal ix
        v=0
        while True:
            val=data[ix];ix+=1;v=v*128+(val&127)
            if val<128:return v
    ix=14;count=0
    for track in range(n):
        assert data[ix:ix+4]==b'MTrk'
        l=unpack('>I',data[ix+4:ix+8])[0];ix+=8;end=ix+l
        time=0;notes=[];playing={};times=[]
        while ix<end:
            time+=vl();key=data[ix];ix+=1;st=key>>4;channel=key%16
            if key==255:
                tag=data[ix];ix+=1;sz=vl();ix+=sz
                if tag==81:times.append((time,int.from_bytes(data[ix-3:ix],'big')))
            elif st==12:ix+=1
            else:
                p,v=data[ix:ix+2];ix+=2;assert p<128 and v<128
                if st==9:
                    assert channel not in playing
                    playing[channel]=(p,time);notes.append(p);count+=1
                elif st==8:
                    pitch,t=playing.pop(channel);assert pitch==p and time>t
        assert ix==end and not playing
        if track:assert notes==[e[2] for e in a['notes'] if e[9]==track-1]
        else:assert len(times)==len(a['clock'])-1
    assert ix==len(data);return count
if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    paths=sorted(root.glob('*/midi/*.mid'))+sorted(root.glob('garden/*.mid'))
    assert len(paths)==114
    print(len(paths),'MIDI files',sum(map(check,paths)),'note attacks')
