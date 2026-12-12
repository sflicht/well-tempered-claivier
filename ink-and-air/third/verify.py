"""Check the published reading against the written music. Run after edition.py."""
from collections import Counter
from pathlib import Path
import json
import sys
import subprocess
import fitz
from PIL import Image
from recital import CODES, WEB, OUT, data, new, proof, notation, folios

def measures(s):
    n,d=s['metadata']['meter']
    b=4*n/d
    bars={}
    for v in s['voices']:
        for e in v['events']:
            if e.get('p') is not None:
                bars.setdefault(int(e['t']//b),[]).append((e['t']%b,e['p'],e['d']))
    return Counter(tuple(sorted(x)) for x in bars.values())

def phrase(k,voice,start,length):
    line=new(k)['voices'][voice]
    cells=[(q-start,d,p) for q,d,p in line if q>=start][:length]
    assert len(cells)==length and cells[0][0]==0
    return cells

def melody(k,voice,start,length):
    return [p for _,_,p in phrase(k,voice,start,length)]

def recollections():
    # Preserve both the relative attacks, including rests, and held lengths.
    for k,first,q,octaves in [('17f',1,112,1),('18f',0,124,2),('22f',1,104,1)]:
        head=phrase(k,first,0,13)
        assert [(2*t,2*d,p-12*octaves) for t,d,p in head]==phrase(k,-1,q,13),k
    assert min(t for t,d,p in new('17f')['voices'][-1])==112
    invitation=[64,69,71,73,71,69,68]
    for k,v,q in [('19p',0,0),('19f',1,0),('19f',1,144),('19f',0,150)]:
        assert melody(k,v,q,7)==invitation
    invitation[3]-=1
    for k,v,q in [('20p',0,66.5),('20f',1,0)]:
        assert melody(k,v,q,7)==invitation
    for k,v,q in [('21p',0,24),('21p',1,48),('21f',0,0),('21f',0,96)]:
        assert all(p%12==7 for p in melody(k,v,q,4))
    assert [(t*1.5,d*1.5,p) for t,d,p in phrase('23p',-1,0,6)]==phrase('23f',-1,156,6)
    for k,q,d in [('24p',0,3),('24p',54,1.5),('24f',118,2)]:
        assert phrase(k,-1,q,6)==[(j*d,d,47-j) for j in range(6)]
    assert phrase('24f',1,1,8)==phrase('24f',1,118,8)
    assert all(q+d<=117 or q>=118 for line in new('24f')['voices'] for q,d,p in line)

def check(old=None):
    recollections()
    verify_programme(old,CODES,new,'The-Last-Watch.pdf',28,42,7423,587)

def verify_programme(old,codes,written,pdf,pages,links,notes,bars):
    program=json.loads((WEB/'music.js').read_text().removeprefix('window.Tracks=').strip().removesuffix(';'))
    assert [m['code'] for m in program]==codes
    book=fitz.open(WEB/pdf)
    assert len(book)==pages and sum(len(p.get_links()) for p in book)==links
    n=b=match=0
    for m in program:
        k=m['code']
        w=written(k)
        parallels,wide=proof.scan(w)
        assert not parallels and not wide
        s=data('scores',k)
        a=data('performances',k)
        assert all(m[x]==y for x,y in data('catalogue',k).items())
        expected=sorted((q,d,p,i) for i,line in enumerate(w['voices']) for q,d,p in line)
        assert expected==sorted((e['t'],e['d'],e['p'],i) for i,v in enumerate(s['voices']) for e in v['events'])
        assert expected==sorted((r[10],r[12],r[2],r[9]) for r in a['notes'])
        assert all(0<=r[0]<r[1]<=a['seconds'] for r in a['notes'])
        assert all(x<y for x,y in zip(m['clock'],m['clock'][1:]))
        assert len(m['clock'])==m['end']*2+1
        assert m['title'] in book[m['page']-1].get_text()
        notation.verify_xml(OUT/'parts'/(k+'.musicxml'),a)
        notation.verify_midi(OUT/'parts'/(k+'.mid'),a)
        n+=folios.readback(OUT/'engraving'/('W'+k+'.midi'),s)
        start=1
        for j,system in enumerate(m['systems']):
            assert start==system['first']
            edges=system['edges']
            assert all(0<x<y<=100 for x,y in zip(edges,edges[1:]))
            with Image.open(WEB/'score'/f'{k}-{j}.webp')as pic:
                pic.load()
                assert pic.size==(system['w'],system['h'])
            start+=len(edges)-1
        assert (start-1)*m['meter']==m['end']
        b+=start-1
        # Count frames after removing encoder padding.
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',WEB/(k+'.mp3'),'-f','s16le','-'])
        assert len(raw)==4*round(a['seconds']*44100)
        if old:
            code='eight' if k=='08f' and (Path(old)/'scores/eight.json').exists() else k
            x=measures(json.loads((Path(old)/'scores'/(code+'.json')).read_text()))
            match+=sum((x & measures(s)).values())
    if old:print(match,'bars match an earlier bar in the corresponding movement, ignoring part labels.')
    print(n,'attacks across',b,'bars,',len(book),'pages checked')
    assert n==notes and b==bars

if __name__=='__main__':
    check(*sys.argv[1:])
