"""Bind the six open scores and rasterise the synchronised music pages.

python3 gather.py /path/to/edition
Requires the six books and pages.json from folios.py. The E-book has its
own index and PDF page labels. The player retains local volume numbers.
"""
from pathlib import Path
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import io
import json

import fitz
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from folios import W,H,RED,INK,IVORY,BOOK,CYCLE,LABELS,NUMBERS,fonts,write,rule,jump

# Ten shades keep stems and beams legible at a small size. The other six
# inks antialias the entry marks against white. All fit in a single nibble.
GRAY=[0,24,52,84,118,153,188,213,235,255]
CARMINE=[(134,35,12),(154,51,26),(181,99,79),(203,144,132),(220,183,173),(241,217,212)]
PALETTE=[v for g in GRAY for v in (g,g,g)]+[c for swatch in CARMINE for c in swatch]
NEUTRAL=np.array([min(range(len(GRAY)),key=lambda i:abs(GRAY[i]-v)) for v in range(256)],np.uint8)
RED_INK=np.array([len(GRAY)+min(range(len(CARMINE)),key=lambda i:abs(CARMINE[i][1]-v))
                  for v in range(256)],np.uint8)

def plate(page,output):
    # The A2 fold-outs have up to twenty-five staves running together.
    width=2240 if page.rect.width>900 else 1600
    scale=width/page.rect.width
    p=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csRGB,alpha=False)
    assert abs(p.width-width)<=1
    rgb=np.frombuffer(p.samples,np.uint8).reshape(p.height,p.width,3)
    r,g=rgb[:,:,0],rgb[:,:,1]
    red=(r>>3)>(g>>3)+1
    index=NEUTRAL[g]
    index[red]=RED_INK[g[red]]
    img=Image.fromarray(index)
    img.putpalette(PALETTE)
    img.save(output,format='PNG',bits=4,compress_level=7)
    with Image.open(output) as test:
        assert test.mode=='P' and test.size==img.size
        assert np.array_equal(np.asarray(test),index)
    return output.stat().st_size

def plates(root):
    manifest=json.loads((root/'books/pages.json').read_text())
    pages=defaultdict(list)
    for d in manifest.values():
        pages[d['file']].extend(p for _,p in d['pages'])
    location=root/'web/plates'
    location.mkdir(exist_ok=True,parents=True)
    total=count=0
    for file,nums in sorted(pages.items()):
        assert len(set(nums))==len(nums)
        with fitz.open(root/file) as document:
            for p in sorted(nums):
                filename=f'{Path(file).stem}-{p}.png'
                total+=plate(document[p-1],location/filename)
                count+=1
        print(f'{file} · {len(nums)} music pages',flush=True)
    print(f'{count} page images · {total:,} bytes',flush=True)

def front():
    """One linked leaf made from the six states of the same copperplate."""
    fonts()
    stream=io.BytesIO()
    c=canvas.Canvas(stream,pagesize=(W,H),invariant=True)
    c.setFillColor(HexColor(IVORY))
    c.rect(0,0,W,H,fill=1,stroke=0)
    write(c,W/2,43,CYCLE,14,'Roman',INK,1.4,.5)
    write(c,W/2,96,BOOK,47,'Roman',INK,-.6,.5)
    write(c,W/2,127,'Open score in six volumes',17,'Italic',RED,anchor=.5)
    windows=[]
    labels=['Preludes and fugues '+x for x in ('I–VI','VII–XII','XIII–XVIII','XIX–XXIV')]
    labels+=['Thirteen companion pieces','Eight paths through G minor']
    for i,title in enumerate(LABELS):
        x=176+260*(i%2)
        y=155+179*(i//2)
        picture=fitz.Rect(x-84,y,x+84,y+104)
        write(c,x,y+125,NUMBERS[i]+'   ·   '+title,17.6,'Roman',INK,anchor=.5,limit=230)
        write(c,x,y+144,labels[i],13.8,'Italic',RED,anchor=.5)
        windows.append((picture,fitz.Rect(x-119,y-3,x+119,y+155)))
    rule(c,253,684,359,684)
    write(c,W/2,719,'OpenAI Codex for Sam',17,'Italic',INK,anchor=.5)
    write(c,W/2,755,'Choose a volume. The book title at the foot of each page brings you back here.',
          12.5,'Roman',INK,anchor=.5)
    c.showPage()
    c.save()
    return fitz.open(stream=stream.getvalue(),filetype='pdf'),windows

def gather(root):
    path=root/'The-Book-of-Hours.pdf'
    with ExitStack() as stack:
        dst,windows=front()
        stack.callback(dst.close)
        toc=[[1,BOOK,1]]
        labels=[dict(startpage=0,prefix='Contents')]
        targets=defaultdict(Counter)
        resolutions=[]
        for i,title in enumerate(LABELS):
            roman=NUMBERS[i]
            source=stack.enter_context(fitz.open(root/f'books/Hours-{roman}.pdf'))
            offset=len(dst)
            dst.insert_pdf(source,links=False,annots=True)
            toc.append([1,roman+' · '+title,offset+1])
            for level,heading,p in source.get_toc()[1:]:
                toc.append([level+1,'Contents' if p==2 else heading,offset+p])
            labels.append(dict(startpage=offset,prefix=roman+' · ',style='D',firstpagenum=1))
            picture,hit=windows[i]
            dst[0].show_pdf_page(picture,source,0,clip=fitz.Rect(114,292,498,529))
            jump(dst[0],hit,offset+1)
            targets[0][offset]+=1
            for j,page in enumerate(source):
                loc=j+offset
                for ln in page.get_links():
                    assert ln['kind']==fitz.LINK_GOTO
                    # Reinsert rather than copying annotations. A destination
                    # on a fold-out has a different PDF coordinate origin.
                    jump(dst[loc],ln['from'],ln['page']+offset+1,ln['to'].y)
                    targets[loc][ln['page']+offset]+=1
                    resolutions.append((loc,ln['page']+offset,ln['to'].y))
                if j:
                    w,h=page.rect.width,page.rect.height
                    jump(dst[loc],fitz.Rect(28*w/W,h*746/H,186*w/W,h*780/H),1)
                    targets[loc][0]+=1
        dst.set_toc(toc)
        dst.set_page_labels(labels)
        dst.set_metadata(dict(title=BOOK+' · Complete open score',
                              author='OpenAI Codex for Sam, after Sam and Claude',
                              subject=CYCLE,creator='LilyPond / ReportLab'))
        dst.save(path,garbage=4,deflate=True)
    with fitz.open(path) as proof:
        assert proof.get_toc()==toc
        assert len(set(p.get_label() for p in proof))==len(proof)
        positions=defaultdict(list)
        links=0
        for i,p in enumerate(proof):
            current=p.get_links()
            links+=len(current)
            assert Counter(v['page']for v in current)==targets[i],i
            for x in current:positions[i,x['page']].append(x['to'].y)
        for loc,target,y in resolutions:
            assert min(abs(z-y) for z in positions[loc,target])<.4,(loc,target,y,positions[loc,target])
        print(f'{path.name} · {len(proof)} pages · {len(toc)} bookmarks · {links} links',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--pdf-only',action='store_true')
    action.add_argument('--plates-only',action='store_true')
    args=ap.parse_args()
    if not args.pdf_only:plates(args.root)
    if not args.plates_only:gather(args.root)

if __name__=='__main__':main()
