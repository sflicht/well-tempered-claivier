"""Check the written and performed notes in the completed edition."""
from pathlib import Path
from itertools import combinations
import json
from editions import check_xml
from finale import validate

root=Path(__file__).resolve().parent.parent
def read(name):return json.loads((root/name).read_text())
def check():
    total=0
    for f in root.glob('*/notation/*.musicxml'):
        a=read(f.parent.parent/(f.stem+'.json'))
        check_xml(a,f);total+=1
    assert total==106
    for key,count in [('07',561),('11',1083),('24',1437)]:
        a=read('air/'+key+'f.json')
        assert len(a['notes'])==count
    validate(a)
    garden={f'{i:03b}':read(f'garden/{i:03b}.json') for i in range(8)}
    codas=set()
    for bits,s in garden.items():
        check_xml(s,root/'garden'/(bits+'.musicxml'))
        assert len(s['voices'])==4 and s['end']==120
        coda=tuple((n[9],n[10],n[2],n[12]) for n in s['notes'] if n[10]>=96)
        codas.add(coda)
        chord={n[2]%12 for n in s['notes'] if n[10]==117}
        assert chord=={7,2,10+int(bits[2])}
    assert len(codas)==8
    for x,y in combinations(garden,2):
        first=next(i for i in range(3) if x[i]!=y[i])
        a,b=garden[x],garden[y]
        assert a['clock']==b['clock']
        def prefix(s):return [n for n in s['notes'] if n[10]<24*(first+1)]
        assert prefix(a)==prefix(b)
    # Compare actual written rhythms and pitch contours across all choirs.
    # These checks say nothing about the audibility of individual lines.
    w=read('air/31f.json')
    signatures=set()
    for i in range(25):
        voice=[n for n in w['notes'] if n[9]==i and 80<=n[10]<112]
        assert voice[0][10]==80 and voice[-1][10]+voice[-1][12]==112
        assert all(x[10]+x[12]==y[10] for x,y in zip(voice,voice[1:]))
        assert len(voice)>=16 and len({n[2] for n in voice})>=5
        signatures.add(tuple((n[2]-voice[0][2],n[12])for n in voice))
    assert len(signatures)==25
    print('114 MusicXML files, three Air rewrites, eight Garden codas and 25 lines in Five Windows verified.')
if __name__=='__main__':check()
