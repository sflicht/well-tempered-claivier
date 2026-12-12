"""Bind the piano book and index the actual engraved bar lines for the player."""
from recital import OUT, WEB, HERE, CODES, BANK, data, folios as f
import subprocess, json, io, shutil, fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from PIL import Image
W,H=f.W,f.H
RED='#9c422b'
DARK='#2d2822'
MUTED='#675d50'
GOLD='#bd9870'
def txt(c,x,y,t,sz=12,face='Roman',color=DARK,tracking=0,a=0,w=None):
    f.write(c,x,y,t,sz,face,color,tracking,a,w)
def rule(c,x,y,end):
    f.rule(c,x,y,end,y,GOLD,.45)
def center(c,y,t,*args):
    txt(c,W/2,y,t,*args,a=.5)

def prepare(codes=CODES,first=3):
    items=[]
    pages=first
    (WEB/'score').mkdir(exist_ok=True,parents=True)
    for k in codes:
        c=data('catalogue',k)
        doc=fitz.open(OUT/'engraving'/('W'+k+'.pdf'))
        rows=f.systems(doc,data('scores',k),'W'+k)
        drawings=[pg.get_drawings() for pg in doc]
        cuts=f.distribution(rows,W,H)
        c.update(page=pages,systems=[])
        items.append((c,doc,rows,cuts))
        pages+=len(cuts)
        # Each staff carries a segment of the same vertical rule. Eliminate
        # duplicates by x, ignoring the brace at left and double bar at right.
        for j,((i,box,q),until) in enumerate(zip(rows,[s[2] for s in rows[1:]]+[c['end']])):
            xs=sorted({round(d['rect'].x0,1) for d in drawings[i] if
                      box.y0<=d['rect'].y0<box.y1 and d['rect'].height>12 and
                      d['rect'].width<.15 and (d['width'] or 0)>.75 and 105<d['rect'].x0<566})
            assert len(xs)+1==round((until-q)/c['meter']),(k,q,xs)
            xs=[(93.4 if not j else 62.3)]+xs+[575]
            clip=fitz.Rect(26,box.y0,586,box.y1)
            pix=doc[i].get_pixmap(matrix=fitz.Matrix(3,3),clip=clip)
            im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            im.save(WEB/'score'/f'{k}-{j}.webp',lossless=True,method=4)
            edges=[round(100*(x-clip.x0)/clip.width,4) for x in xs]
            c['systems'].append(dict(first=1+round(q/c['meter']),edges=edges,h=pix.height,w=pix.width))
    return items

def bind(items):
    f.fonts()
    buffer=io.BytesIO()
    c=canvas.Canvas(buffer,pagesize=(W,H),invariant=True)
    c.setTitle('The Last Watch · The Well-Tempered clAIvier')
    c.setAuthor('OpenAI Codex for Sam')
    c.setFillColor(HexColor('#faf6ed'))
    c.rect(0,0,W,H,fill=1,stroke=0)
    center(c,99,'THE WELL-TEMPERED clAIvier',13,'Roman',DARK,2)
    rule(c,244,128,W-244)
    center(c,231,'The Last Watch',57,'Italic')
    center(c,275,'Eight preludes and fugues for one keyboard',18)
    center(c,573,'XVII   –   XXIV',15,'Roman',RED,2)
    center(c,656,'Open score',18,'Italic')
    center(c,694,'OpenAI Codex   ·   for Sam',13)
    c.showPage()
    center(c,77,'The Last Watch',32,'Italic')
    center(c,105,'XVII   –   XXIV',12,'Roman',RED,1.8)
    txt(c,62,162,'KEY',10,'Roman',RED,1.5)
    txt(c,203,162,'PRELUDE',10,'Roman',RED,1.5)
    txt(c,387,162,'FUGUE',10,'Roman',RED,1.5)
    rule(c,62,173,550)
    links=[]
    toc=[[1,'The Last Watch',1],[1,'Contents',2]]
    for i in range(8):
        y=203+i*43
        p,g=[items[2*i+j][0] for j in range(2)]
        txt(c,62,y,p['label'].split()[-1],12,'Roman',RED)
        txt(c,103,y,p['key'],14)
        for x,m in [(203,p),(387,g)]:
            txt(c,x,y,m['title'],14.6,'Italic',DARK,0,0,131)
            txt(c,x+158,y,str(m['page']),13,'Roman',RED,0,1)
            links.append((2,fitz.Rect(x-4,y-21,x+162,y+11),m['page']))
        toc.extend([[1,p['label'].split()[-1]+' · '+p['key'],p['page']]]+
                   [[2,m['label'].split()[0]+' · '+m['title'],m['page']] for m in (p,g)])
        rule(c,62,y+14,550)
    center(c,582,'A note to the player',18,'Italic',RED)
    for i,line in enumerate([
        'Let the ear follow a part across the two hands. Each line has its own staff.',
        'A note in red marks an entrance or a return. Give it room by releasing',
        'the preceding note a little early. Often that will be enough.',
        'Save some silence for the rest in bar 30 of the last fugue.']):
        center(c,616+19*i,line,14)
    center(c,741,'The Well-Tempered clAIvier    ·    2026',12,'Roman',MUTED)
    c.showPage()
    dst,plates=engrave(c,buffer,items,links,lambda m: ('The Last Watch',2))
    bird=OUT/'mark.pdf'
    subprocess.run(['inkscape',HERE/'watch.svg','--export-filename='+str(bird)],check=True)
    art=fitz.open(bird)
    dst[0].show_pdf_page(fitz.Rect(148,324,464,516),art,0)
    finish(dst,plates,links,toc,'The Last Watch')

def engrave(c,buffer,items,links,section):
    plates=[]
    for m,doc,rows,breaks in items:
        volume,index=section(m)
        for j,(lo,hi,scale) in enumerate(breaks):
            num=m['page']+j
            txt(c,39,41,m['label']+'    ·    '+m['key'],14,'Roman',RED)
            txt(c,573,41,m['title'] if j else volume,14,'Italic',DARK,0,1)
            rule(c,39,51,573)
            if not j:txt(c,39,85,m['title'],27,'Italic')
            txt(c,39,765,'The Well-Tempered clAIvier',11.7,'Roman',MUTED)
            center(c,765,'Contents',12.5,'Italic',RED)
            links.append((num,fitz.Rect(265,744,347,779),index))
            txt(c,573,765,str(num),13,'Roman',DARK,0,1)
            y=100 if not j else 65
            free=H-52-y-sum(r[1].height for r in rows[lo:hi])*scale
            gap=min(56,free/max(1,hi-lo-1))
            y+=max(0,min(37,(free-gap*(hi-lo-1))*.27))
            for src,box,q in rows[lo:hi]:
                x=W*(1-scale)/2
                target=fitz.Rect(x,y,W-x,y+scale*box.height)
                assert target.y1<=H-49 and gap>=12.9,(m['code'],target,gap)
                plates.append((num,doc,src,target,box))
                y=target.y1+gap
            c.showPage()
    c.save()
    dst=fitz.open(stream=buffer.getvalue(),filetype='pdf')
    return dst,plates

def finish(dst,plates,links,toc,title):
    for num,doc,src,target,box in plates:
        dst[num-1].show_pdf_page(target,doc,src,clip=box)
    for a,r,b in links:dst[a-1].insert_link(dict(kind=fitz.LINK_GOTO,page=b-1,**{'from':r},to=fitz.Point(0,0)))
    dst.set_toc(toc)
    dst.set_metadata(dict(title=title+' · The Well-Tempered clAIvier',author='OpenAI Codex for Sam'))
    file=OUT/(title.replace(' ','-')+'.pdf')
    dst.save(file,garbage=4,deflate=True)
    check=fitz.open(file)
    assert sum(len(p.get_links()) for p in check)==len(links)
    assert len(check.get_toc())==len(toc)
    for page in check:
        assert page.get_text().strip()
    print(len(check),'pages,',len(plates),'systems,',len(links),'internal links')
    shutil.copyfile(file,WEB/file.name)

def web(items):
    (WEB/'music.js').write_text('window.Tracks='+json.dumps([m[0] for m in items],ensure_ascii=False,separators=(',',':'))+';\n')
    for file in ['watch.svg','index.html','watch.js','watch.css']:
        if (HERE/file).is_file():shutil.copy(HERE/file,WEB)
    for file in (HERE.parent/'type').glob('*'):
        if file.is_file():shutil.copy(file,WEB)
    shutil.copy(BANK/'CREDITS.txt',WEB)

if __name__=='__main__':
    items=prepare()
    bind(items)
    web(items)
