"""Translate one hand-written five-part manuscript into performance events."""
import sys,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=Path(os.getenv('CLAVIER_REPO') or next((p for p in HERE.parents if (p/'tools/render_music.py').is_file()),HERE.parent))
sys.path.insert(0,str(REPO/'tools'))
from render_music import seconds_at,tempo_points
names=['Soprano','Alto','Tenor','Baritone','Bass']
def decode(bars):
    voices=[dict(name=n,clef='treble' if i<3 else 'bass',events=[])for i,n in enumerate(names)]
    for j,bar in enumerate(bars):
        for i,row in enumerate(bar):
            q=3*j;seq=voices[i]['events']
            for tok in (row or '-/6').split():
                a,_,d=tok.partition('/');d=float(d or 1)*.5
                if a=='~':
                    assert seq and seq[-1]['t']+seq[-1]['d']==q,(j+1,row)
                    seq[-1]['d']+=d
                elif a!='-':
                    name,alt,octave=re.fullmatch('([a-g])([#b]?)([0-8])',a.rstrip('!')).groups()
                    p=12*(1+int(octave))+{'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}[name]+{'':0,'#':1,'b':-1}[alt]
                    seq.append(dict(t=q,d=d,p=p,v=62,spell=name+{'':'','#':'is','b':'es'}[alt]))
                q+=d
            assert q==3*(j+1),(j+1,i,row,q-3*j)
    return voices
