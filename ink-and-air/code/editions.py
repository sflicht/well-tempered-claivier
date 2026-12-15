"""MIDI with the performed durations, and optional engraved MusicXML study scores."""
from pathlib import Path
import json,math,struct,sys,bisect
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
# Half-beat timing with enough sub-ticks for articulation and tuning.
ppq=1920
def vl(n):
    b=[n&127];n=n>>7
    while n:b.append((n&127)|128);n=n>>7
    return bytes(reversed(b))
def msg(t,k,p):return (t,k,p)
def tag(kind,s):
    b=s.encode('utf-8');return bytes([255,kind])+vl(len(b))+b
def chunk(seq):
    result=bytearray();cur=0
    for tick,priority,payload in sorted(seq):
        result+=vl(tick-cur)+payload;cur=tick
    result+=b'\x00\xff\x2f\x00'
    return b'MTrk'+struct.pack('>I',len(result))+result
def midi(a,to):
    c=a['clock']
    def tick(t):
        j=max(0,min(len(c)-2,bisect.bisect_right(c,t)-1))
        return max(0,round(.5*ppq*(j+(t-c[j])/(c[j+1]-c[j]))))
    meta=[(0,0,tag(3,a['title']+' / '+a['edition'].title()))]
    for j,(x,y) in enumerate(zip(c,c[1:])):
        b=round(2e6*(y-x))
        meta.append((j*ppq//2,1,b'\xff\x51\x03'+b.to_bytes(3,'big')))
    for t,s in a['cues']:meta.append((round(t*ppq),2,tag(6,s)))
    tracks=[chunk(meta)]
    for i,name in enumerate(a['voices']):
        port=i//7;cs=[c for c in range(16) if c!=9][(i%7)*2:(i%7)*2+2]
        seq=[(0,-9,tag(3,name)),(0,-8,bytes([255,33,1,port]))]
        j=0
        for note in a['notes']:
            t,e,p,vel,cent,inst,amp,pan,_,part=note[:10]
            if part!=i:continue
            ch=cs[j%2];j+=1
            patch=[19,19,20,24,45,73,40,60,79,14,41,10,6,68,56][inst-128] if inst>=128 else inst
            bend=max(0,min(16383,round(8192+cent*40.96)))
            t0=tick(t);t1=max(tick(e),t0+1)
            level=max(1,min(127,round(vel*math.sqrt(amp))))
            seq.extend([(t0,1,bytes([192+ch,patch])),(t0,2,bytes([176+ch,10,round(64+54*pan)])),(t0,3,bytes([224+ch,bend&127,bend>>7])),(t0,4,bytes([144+ch,p,level])),(t1,0,bytes([128+ch,p,0]))])
        tracks.append(chunk(seq))
    to.write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),ppq)+b''.join(tracks))
def notation(a,to):
    from performance import src
    from render_music import create_musicxml
    from arrangement import revise
    p=a['p'];s=json.loads(src(p).read_text())
    if a['edition']=='air':revise(p,s,[])
    m=s['metadata'];m['title']='The Well-Tempered clAIvier • '+a['edition'].title()
    m['subtitle']+=' · '+a['edition'].title()
    if p=='29f':
        for i,w in enumerate(s['voices']):w['clef']=['treble','treble','bass','bass'][i]
    if a['edition']=='air':
        if p in ('07f','11f'):
            import comedy
            comedy.notate(s,a)
        if p=='24f':
            import finale
            finale.notate(s,a)
    # Expose the local change of pace in the printed parts. Small rubato stays in MIDI.
    c=a['clock']
    for u in m.get('tempo_map',[]):
        loc=max(0,min(len(c)-2,int(u[0]*2)-int(len(u)>2)))
        u[1]=round(30/(c[loc+1]-c[loc]),1)
    m['bpm']=round(30/(c[1]-c[0]),1)
    create_musicxml(s,to)
    check_xml(a,to)
def check_xml(a,to):
    doc=ET.parse(to)
    assert len(doc.findall('part'))==len(a['voices'])
    for i,w in enumerate(doc.findall('part')):
        heads=[n for n in w.iter('note')if n.find('pitch') is not None and n.find("tie[@type='stop']") is None]
        pitches=[(1+int(n.findtext('pitch/octave')))*12+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[n.findtext('pitch/step')]+int(n.findtext('pitch/alter','0')) for n in heads]
        ref=[n[2]for n in a['notes']if n[9]==i]
        assert pitches==ref,(a['p'],i,len(pitches),len(ref))
if __name__=='__main__':
    for ed in ['ink','air']:
        for fmt in ['midi','notation']:(ROOT/ed/fmt).mkdir(exist_ok=True)
        for f in sorted((ROOT/ed).glob('??[pf].json')):
            a=json.loads(f.read_text())
            midi(a,f.parent/'midi'/(f.stem+'.mid'))
            if '--xml' in sys.argv and f.stem!='31f':notation(a,f.parent/'notation'/(f.stem+'.musicxml'))
            print(ed,f.stem,flush=True)
