"""Bind sounding clocks and the engraved system map. All paths relative for offline use."""
from house import *
from press import span, BROWSING
import base64, zipfile, shutil, subprocess as sp, numpy as np
WEB=OUT/'web'
def keys():
    # A soft single-velocity reduction, separate from the recital instrument.
    measurements=json.loads((BANK/'measurements.json').read_text())
    samples={}
    for root in range(27,97,3):
        k=f'{root}v8'
        info=measurements[k]
        first=max(0,round((info['first_ms']-2)*44.1))
        v=np.fromfile(BANK/'cache'/(k+'.f32'),'<f4').reshape(-1,2)[first:first+44100*10].mean(axis=1)
        v[:70]*=np.linspace(0,1,70)
        v[-22050:]*=np.linspace(1,0,22050)
        v*=min(.78/np.max(np.abs(v)),.114/np.sqrt((v[:19100]**2).mean()))
        raw=sp.check_output(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','1','-i','-','-ar','24000','-b:a','64k','-f','mp3','-'],input=v.tobytes())
        samples[root]=[info['cents'],base64.b64encode(raw).decode()]
    (WEB/'study.js').write_text('window.Keys='+json.dumps(samples)+';')
def catalogue():
    book=json.loads((OUT/'books/pages.json').read_text())
    works={}
    for k in ALL:
        rec=data('catalogue',k)
        a=data('performances',k)
        rec.update({t:a[t] for t in ('clock','voices','meter','end','scoreTime')})
        rec.update(book[k])
        rec['notes']=[[n[i] for i in (0,1,2,3,4,9,10,12)] for n in sorted(a['notes'])]
        rec['span']=span(k,a)
        if k in ('28f','mirror','09p','09f','after'):
            s=data('scores',k)
            rec['score']={t:s[t] for t in ('voices','subject_entries')}
        works[k]=rec
    doc=dict(works=works,order=BROWSING,instruments=TYPES,numbers=ROMAN,keys=KEYS)
    (WEB/'music.js').write_text('window.Hours='+json.dumps(doc,ensure_ascii=False,separators=(',',':'))+';')
def assemble():
    WEB.mkdir(parents=True,exist_ok=True)
    if not (WEB/'study.js').exists():keys()
    catalogue()
    import fitz
    for ext in ('mp3','pdf'):
        name='The-Proofreader.'+ext
        shutil.copyfile(OUT/name,WEB/name)
    with fitz.open(OUT/'The-Proofreader.pdf') as doc:
        doc[0].get_pixmap(matrix=fitz.Matrix(2.45,2.45)).save(WEB/'proof.png')
    (WEB/'music.js').open('a').write('window.Echoes='+(OUT/'echoes.json').read_text()+';')
    for path in (HERE/'room.html',HERE/'room.js',HERE/'room.css',HERE/'play.js'):
        if path.exists():shutil.copyfile(path,WEB/('index.html' if path.suffix=='.html' else path.name))
    js=[AIR/'vespers'/(s+'.js') for s in ('ribbon','bank')]+[AIR/'lantern'/(s+'.js') for s in ('clock','moth','stage','chimes','sequence')]
    js+=[HERE/(s+'.js') for s in ('morning','day','afternoon','night','garden','brass','window')]
    (WEB/'plates.js').write_text('\n;\n'.join(p.read_text() for p in js if p.exists()))
    for path in (AIR/'type').iterdir():
        if path.is_file():shutil.copyfile(path,WEB/path.name)
    for p in (OUT/'books').glob('Hours-*.pdf'):
        (WEB/'books').mkdir(exist_ok=True)
        shutil.copyfile(p,WEB/'books'/p.name)
    (WEB/'credits.txt').write_text((BANK/'CREDITS.txt').read_text()+'\nIn this edition, samples have been trimmed, retuned, mixed, reverberated and encoded. Study instrument reduced to one velocity layer and downmixed to mono.\n')
def wrap(z,p):
    slug=p.relative_to(WEB)
    if p.suffix=='.mp3' and p.parent.name=='audio':
        # A script can be opened by a local page without a server or CORS flags.
        z.writestr(str(slug.with_suffix('.js')),'window.recording("'+p.stem+'","'+base64.b64encode(p.read_bytes()).decode()+'")')
    elif slug.name=='index.html':
        z.writestr('index.html',p.read_text().replace('<script src="music.js">','<script>window.Portable=true</script><script src="music.js">'))
    else:z.write(p,slug)
def pack():
    assert len(list((WEB/'audio').glob('*.mp3')))==139
    with zipfile.ZipFile(OUT/'The-Book-of-Hours.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in sorted(WEB.rglob('*')):
            if p.is_file():wrap(z,p)
        z.writestr('Read me.txt','The Well-Tempered clAIvier  /  The Book of Hours\n\nExtract the whole folder and open index.html in a desktop browser. No server or connection required. Keep the folders together. The six books contain linked, printable scores. The Sources folder contains MIDI and MusicXML for all the pieces. In the programme, VIII uses the score called eight. 08f is its companion. The three digits after garden specify the path from left to right.\n\n')
        for ext in ('mid','musicxml'):z.write(OUT/('The-Proofreader.'+ext),'Sources/The-Proofreader.'+ext)
        for p in (OUT/'xml').iterdir():z.write(p,'Sources/'+p.name)
        for p in HERE.glob('*.md'):z.write(p,'Notes/'+p.name)
        for p in (OUT/'performances').glob('*.json'):z.write(p,'Clocks/'+p.name)
        for p in (OUT/'scores').glob('*.json'):z.write(p,'Manuscripts/'+p.name)
        if os.getenv('PLATES'):
            for p in Path(os.environ['PLATES']).glob('*.ly'):z.write(p,'Engraving/'+p.name)
if __name__=='__main__':
    assemble()
    if 'zip' in sys.argv:pack()
