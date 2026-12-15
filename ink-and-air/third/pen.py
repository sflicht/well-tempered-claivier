"""A little copyist. Lower case starts at the specified octave, capitals one above.
A comma lowers by one octave. + and - are accidentals. Durations are sixteenths."""
import re
def copy(text,octaves,beats,units):
    voices=[[] for _ in octaves]; bar=0
    for line in text.splitlines():
        line=line.split('%')[0].strip()
        if not line:continue
        cells=line.split('|')
        assert len(cells)==len(voices),line
        for i,(cell,v) in enumerate(zip(cells,voices)):
            q=bar*beats
            for tok in re.findall(r"[a-gA-G._][+^,-]*\d*",cell):
                lett,octave=tok[0],octaves[i]
                d=int(re.search(r'\d+$',tok)[0]) if tok[-1].isdigit() else units[i]
                if lett=='_':
                    a,b,c=v[-1]; assert a+b==q,(bar,cell);v[-1]=(a,b+d/4,c)
                elif lett!='.':
                    p=12*(1+octave+int(lett.isupper())+tok.count('^')-tok.count(','))+'c d ef g a b'.index(lett.lower())+tok.count('+')-tok.count('-')
                    v.append((q,d/4,p))
                q+=d/4
            assert q==(bar+1)*beats, (bar+1,i,q-bar*beats,cell)
        bar+=1
    return voices
