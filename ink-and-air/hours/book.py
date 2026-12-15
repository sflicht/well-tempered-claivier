"""Assemble the new manuscripts. Write and read back both exchange formats."""
from house import *
import copy, importlib, hashlib, tempfile
from xml.etree import ElementTree as ET
import session, notation, critic

SPECIAL={
    '09p':('The Sinking Bell','Follow the highest E. The bass moves beneath it and a note that sounded like home begins to ask for a resolution.',120),
    '09f':('Ricercar in circulo','The alto remembers the pastorale in the first silence. Catch it again in the final Amen.',75),
    'mirror':('The Name in the Fold','In the bass, four notes spell B–A–C–H. The soprano turns them over sixteen bars later.',64),
    'after':('The Last Swallow','The treble leaves early. Its companion has just two bars of the dance left to sing.',71),
    'lantern':('The Clock and the Moth','Four hands pass the same six notes around the room, entering two bars apart. The moth takes over the winding.',96),
    'hour':('The Thirteenth Hour','One pitch has changed in the clock’s six-note spring. The third has turned from minor to major.',0),
    'return':('The Borrowed Hour','At noon the hands trade parts. Listen underneath them for the bass finding a different way home.',36),
}
def editor(k):
    if k in SPECIAL:return None
    if k not in PAIRS and k!='08f':return 'cabinet'
    n=8 if k=='eight' else int(k[:2])
    return ['dawn','forenoon','afternoon','night'][(n-1)//6]

def from_source(k):
    if k in ('09p','09f','after','mirror'):
        from play import perform, prelude, fugue
        import mirror, swallow
        name={'09p':'prelude','09f':'fugue'}.get(k,k)
        fn=dict(prelude=prelude,fugue=fugue,mirror=mirror.score,after=swallow.score)[name]
        with tempfile.TemporaryDirectory() as tmp:
            import river
            place=river.OUT
            try:
                river.OUT=Path(tmp)
                s=fn()
            finally:river.OUT=place
        a=perform(name,s)
    elif k in ('lantern','hour','return'):
        import hands
        s,a=hands.piece(k)
    else:
        mod=importlib.import_module(editor(k))
        if k=='panes' or k in GARDENS:
            s,a=mod.extra(k)
        else:
            s,a=mod.revise(k,*copy.deepcopy(session.piece(k)))
    return s,a

def write(k):
    where=OUT/'xml';where.mkdir(exist_ok=True,parents=True)
    s,a=from_source(k)
    title,text,q=(SPECIAL if k in SPECIAL else importlib.import_module(editor(k)).NOTES)[k]
    label,key=tag(k)
    a.update(edition='The Book of Hours',title=label+' · '+title)
    assert all(l<r for l,r in zip(a['clock'],a['clock'][1:]))
    assert 0<=q<a['end'], (k,q,a['end'])
    assert all(0<=n[0]<n[1]<a['seconds'] for n in a['notes']),k
    written=sorted((i,round(e['t'],4),e['p'],round(e['d'],4)) for i,l in enumerate(s['voices']) for e in l['events'])
    played=sorted((n[9],round(n[10],4),n[2],round(n[12],4)) for n in a['notes'])
    assert written==played, (k,len(written),len(played),list(set(written)^set(played))[:4])
    xml=where/(k+'.musicxml')
    notation.engrave(s,xml,a)
    doc=ET.parse(xml)
    notation.mark_score(doc,a,False)
    doc.find('work/work-title').text='The Well-Tempered clAIvier · The Book of Hours'
    doc.find('movement-title').text=a['title']
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    mid=xml.with_suffix('.mid')
    notation.write_midi(mid,a,sig)
    notation.verify_midi(mid,a)
    put(OUT/'scores'/(k+'.json'),s)
    path=OUT/'performances'/(k+'.json')
    if not path.exists() or json.loads(path.read_text())!=json.loads(json.dumps(a)):put(path,a)
    info=dict(code=k,label=label,title=title,text=text,key=key,cue=q,seconds=a['seconds'],notes=len(played),voices=len(a['voices']),instruments=takes(k))
    put(OUT/'catalogue'/(k+'.json'),info)
    print(k,title,round(a['seconds'],1),len(played),flush=True)

def index():
    put(OUT/'index.json',[data('catalogue',k) for k in ALL])
if __name__=='__main__':
    for k in sys.argv[1:] or ALL:
        if k=='index':index()
        elif k in ['dawn','forenoon','afternoon','night','cabinet']:
            for c in ALL:
                if editor(c)==k:write(c)
        else:write(k)
    if not sys.argv[1:]:index()
