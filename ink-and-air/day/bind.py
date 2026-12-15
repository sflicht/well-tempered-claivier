"""Print the open score and index the exact same systems for the piano."""
import io, json, shutil, subprocess
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from day import HERE, OUT, WEB, BANK, CODES, TITLE, BOOKS, RANGES, new
from edition import prepare, engrave, finish, f, W, H, RED, GOLD, DARK, MUTED, txt, center, rule

BIRDS=[HERE/'morning.svg', HERE/'noon.svg', HERE.parent/'third/watch.svg']
CUES=[16,29,18,32,32,37,23,7,5,25,17,27,19,53,19,30]
NOTES=[
    ['Give the very first bar the ease of a tune that has no one to answer it.',
     'The left hand will want it for itself. By the time it comes round again',
     'in E flat minor it will have to carry the weight of a fugue.'],
    ['There is a way of bringing out a bass without playing it louder.',
     'Let the other voices part a little before it moves. Try this first in F minor,',
     'then in G minor, where the line has found its way into the middle.'],
    ['Keep the first few notes of the A major dance in mind as you begin',
     'the A minor prelude. There is a quiet place for them between strokes',
     'of the bow. Save a full beat of silence for bar 30 of the last fugue.']
]

def section(m):
    b=(int(m['code'][:2])-1)//8
    return BOOKS[b],2+b

def bind(items):
    f.fonts()
    buffer=io.BytesIO()
    c=canvas.Canvas(buffer,pagesize=(W,H),invariant=True)
    c.setTitle(TITLE+' · The Well-Tempered clAIvier')
    c.setAuthor('OpenAI Codex for Sam')
    c.setFillColor(HexColor('#faf6ed'))
    c.rect(0,0,W,H,fill=1,stroke=0)
    center(c,101,'THE WELL-TEMPERED clAIvier',13,'Roman',DARK,2)
    rule(c,244,131,W-244)
    center(c,235,TITLE,60,'Italic')
    center(c,278,'Twenty-four preludes and fugues for one keyboard',18)
    links=[]
    toc=[[1,TITLE,1]]
    for j,name in enumerate(BOOKS):
        x=125+181*j
        txt(c,x,497,name,17,'Italic',DARK,0,.5)
        txt(c,x,523,RANGES[j],11,'Roman',RED,1.2,.5)
        links.append((1,fitz.Rect(x-87,350,x+87,544),j+2))
    center(c,655,'Open score',18,'Italic')
    center(c,692,'OpenAI Codex   ·   for Sam',13)
    c.showPage()
    for j,name in enumerate(BOOKS):
        toc.append([1,name,2+j])
        center(c,75,name,33,'Italic')
        center(c,104,RANGES[j],12,'Roman',RED,1.8)
        for x,t in [(62,'KEY'),(203,'PRELUDE'),(387,'FUGUE')]:
            txt(c,x,152,t,10,'Roman',RED,1.5)
        rule(c,62,163,550)
        for i in range(8):
            y=193+i*42
            p,g=[items[16*j+2*i+h][0] for h in range(2)]
            txt(c,62,y,p['label'].split()[-1],12,'Roman',RED)
            txt(c,103,y,p['key'],14)
            for x,m in [(203,p),(387,g)]:
                txt(c,x,y,m['title'],14.6,'Italic',DARK,0,0,131)
                txt(c,x+158,y,str(m['page']),13,'Roman',RED,0,1)
                links.append((j+2,fitz.Rect(x-4,y-21,x+162,y+11),m['page']))
            toc.extend([[2,p['label'].split()[-1]+' · '+p['key'],p['page']]]+
                       [[3,m['label'].split()[0]+' · '+m['title'],m['page']] for m in (p,g)])
            rule(c,62,y+14,550)
        for i,line in enumerate(NOTES[j]):
            center(c,625+i*19,line,14.5,'Italic')
        center(c,707,'Each voice has a staff. Red notes mark entries and returns.',12,'Roman',MUTED)
        for h,title in enumerate(BOOKS):
            x=126+180*h
            txt(c,x,755,title,13,'Italic',RED if j!=h else DARK,0,.5)
            links.append((j+2,fitz.Rect(x-85,729,x+85,776),h+2 if h!=j else 1))
        c.showPage()
    dst,plates=engrave(c,buffer,items,links,section)
    for j,source in enumerate(BIRDS):
        bird=OUT/(source.stem+'.pdf')
        subprocess.run(['inkscape',source,'--export-filename='+str(bird)],check=True)
        art=fitz.open(bird)
        x=125+181*j
        dst[0].show_pdf_page(fitz.Rect(x-84,359,x+84,461),art,0)
        dst[j+1].show_pdf_page(fitz.Rect(238,519,374,602),art,0)
    finish(dst,plates,links,toc,TITLE)

def assets():
    for source in BIRDS+[HERE/'index.html', HERE/'returns.js', HERE/'day.css',
                          HERE.parent/'third/watch.js', HERE.parent/'third/watch.css']:
        if source.is_file():shutil.copy(source,WEB)
    for file in (HERE.parent/'type').glob('*'):
        if file.is_file():shutil.copy(file,WEB)
    shutil.copy(BANK/'CREDITS.txt',WEB)

def web(items):
    for n,(m,*_) in enumerate(items):
        m['listen']=new(m['code'])['listen'] if n<32 else CUES[n-32]
        assert 1<=m['listen']<=m['end']/m['meter']
    (WEB/'music.js').write_text('window.Tracks='+json.dumps([m[0] for m in items],ensure_ascii=False,separators=(',',':'))+';\n')
    assets()

if __name__=='__main__':
    items=prepare(CODES,5)
    bind(items)
    web(items)
