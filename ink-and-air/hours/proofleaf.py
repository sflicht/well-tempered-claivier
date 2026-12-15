"""The Proofreader. Generate one loose leaf from the fifth Echo.

python3 proofleaf.py /path/to/edition
A paired stave in the upper margin compares pitch only. The chorale
below it is in measured time. LilyPond reads back both sets of notes.
"""
import argparse
from fractions import Fraction
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile

import fitz
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from folios import BOOK,CYCLE,W,H,RED,INK,GOLD,fonts,write,rule,readback,lily,rm

TITLE='The Proofreader'
OCHRE='#aa6511'
TINT=['',r'\tweak color #(rgb-color .667 .396 .067) ',r'\tweak color #(rgb-color .6 .2 .1) ']
VOICES=['Soprano','Alto','Tenor','Bass']
NUCLEUS={'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
NATURAL='c cis d dis e f fis g gis a ais b'.split()
FLAT='c des d ees e f ges g aes a bes b'.split()

def normal(s):
    return s.replace('♯','#').replace('♭','b').replace('♮','').replace(' sharp','#').replace(' flat','b').replace(' natural','')

def spell(s):
    letter=normal(s)
    k=letter[0].lower()
    acc=letter[1:]
    assert k in NUCLEUS and acc in ('#','b','','##','bb'),s
    return k+'is'*acc.count('#')+'es'*acc.count('b')

def note(s):
    m=re.fullmatch('([a-gA-G][#b♭♯♮]*)(-?[0-9])',s)
    assert m,s
    name=spell(m[1])
    n=(int(m[2])+1)*12+NUCLEUS[name[0]]+name.count('is')-name.count('es')
    return n,rm.lily_pitch(n,{},name)

def pitch_name(pair,p,source):
    altered=pair['from'] if source else pair['to']
    if p==pair['a' if source else 'b'][pair['index']]:
        name=spell(altered)
    else:
        # The comparison is at a common octave and without key signatures.
        if pair['left']=='Prelude I':
            name='ces' if p%12==11 else FLAT[p%12]
        elif pair['left']=='Prelude XIII' and p%12==5:
            name='eis'
        else:
            name=NATURAL[p%12]
    return rm.lily_pitch(p,{},name)

def preamble(small):
    return r'''\version "2.24.3"
\language "nederlands"
#(set-global-staff-size '''+('13.5' if small else '17.6')+r''')
\header { tagline = ##f }
\paper {
    #(set-paper-size "letter")
    left-margin = 8\mm
    top-margin = 8\mm
    line-width = '''+('54' if small else '188')+r'''\mm
    print-page-number = ##f
    ragged-last = ##f
    ragged-last-bottom = ##t
    system-system-spacing.basic-distance = #15
    system-system-spacing.padding = #3.2
}
\score {
'''

def vignette(pair):
    a,b,j=pair['a'],pair['b'],pair['index']
    assert len(a)==len(b) and [i for i,(p,q) in enumerate(zip(a,b))if p!=q]==[j],pair
    clef='treble' if np.median(a+b)>=60 else 'bass'
    lines=[]
    expected=[]
    for k,notes in enumerate([a,b]):
        tokens=[]
        for i,p in enumerate(notes):
            name=pitch_name(pair,p,k==0)
            tokens.append((TINT[k+1] if i==j else '')+name+('!' if i==j else '')+'4')
        lines.append(r'\new Staff { \clef "'+clef+r'" \cadenzaOn \omit Staff.TimeSignature \omit Stem '
                     +' '.join(tokens)+r' \bar "" }')
        expected.append(dict(events=[dict(p=n,d=1,t=i)for i,n in enumerate(notes)]))
    text=preamble(True)+'\n  <<\n    '+'\n    '.join(lines)+r'''
  >>
  \layout {
    indent = 0
    \context { \Score
      \remove "Bar_number_engraver"
      proportionalNotationDuration = #(ly:make-moment 1/4)
      \override SpacingSpanner.uniform-stretching = ##t
      \override StaffGrouper.staff-staff-spacing.basic-distance = #23
    }
    \context { \Staff
      \override VerticalAxisGroup.staff-staff-spacing.basic-distance = #23
      \override VerticalAxisGroup.staff-staff-spacing.minimum-distance = #23
    }
  }
  \midi {}
}
'''
    return text,dict(voices=expected)

def voice_line(seq,index,bpm):
    name=VOICES[index]
    clef=['treble','treble','bass','bass'][index]
    out=[r'\new Staff \with { instrumentName = \markup \small \italic "'+name+r'" shortInstrumentName = \markup \small \italic "' +name[0]+r'." } {',
         r'\clef "'+clef+r'" \key g \minor \numericTimeSignature \time 4/4']
    if not index and bpm:out.append(r'\tempo 4 = '+str(round(bpm)))
    cursor=Fraction(0)
    expected=[]
    for pitch,length,mark in seq:
        length=Fraction(str(length))
        rest=pitch in ('r','-','R',None)
        if rest:token='r'
        else:
            midi,token=note(pitch)
            expected.append(dict(p=midi,t=cursor,d=length))
        while length:
            span=min(length,4-cursor%4)
            if cursor%1 and span>1:span=min(span,1-cursor%1)
            for d,value in rm.duration_parts(span):
                length-=d
                cursor+=d
                out.append(TINT[mark]+token+value+('~' if length and not rest else ''))
                if not cursor%4:
                    out.append('|' if cursor<32 else r'\bar "|."')
                    if index==0 and cursor<32:out.append(r'\break' if cursor==16 else r'\noBreak')
    assert cursor==32
    return ' '.join(out+['}']),dict(events=expected)

def chorale(data):
    lines,expected=zip(*(voice_line(seq,i,data.get('bpm'))for i,seq in enumerate(data['voices'])))
    text=preamble(False)+r'''
  \new StaffGroup <<
    '''+'\n    '.join(lines)+r'''
  >>
  \layout {
    indent = 19\mm
    short-indent = 8\mm
    \context { \Score
      \override BarNumber.color = #(rgb-color .6 .2 .1)
      \override BarNumber.break-visibility = ##(#f #f #t)
      \override BarNumber.font-size = #-1
      \override MetronomeMark.font-size = #0
    }
    \context { \StaffGroup
      \override StaffGrouper.staff-staff-spacing.minimum-distance = #9.3
      \override StaffGrouper.staff-staff-spacing.padding = #1.65
    }
  }
  \midi {}
}
'''
    return text,dict(voices=list(expected))

def compile_music(data,path):
    scores=[vignette(pair)for pair in data['pairs']]+[chorale(data)]
    files=[]
    for i,(text,_) in enumerate(scores):
        f=path/f'leaf{i}.ly'
        f.write_text(text)
        files.append(f)
    p=subprocess.run([lily(),'-dno-point-and-click']+[x.name for x in files],
                     cwd=path,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    messages=[line for line in p.stdout.splitlines() if 'error:' in line or 'warning:' in line]
    if p.returncode or messages:raise RuntimeError(p.stdout)
    counts=[readback(f.with_suffix('.midi'),s) for f,(_,s) in zip(files,scores)]
    print(sum(counts[:-1]),'comparison notes and',counts[-1],'chorale notes verified.')
    return [fitz.open(f.with_suffix('.pdf')) for f in files]

def open_rule(c,y):
    # A paired line with the shape of a quill at the join.
    rule(c,39,y,280,y,GOLD,.38)
    rule(c,332,y,573,y,GOLD,.38)
    for i,k in ((-1,OCHRE),(1,RED)):
        p=c.beginPath()
        p.moveTo(306,H-y)
        p.curveTo(306+6*i,H-y+5*i,306+16*i,H-y+4*i,306+20*i,H-y)
        p.curveTo(306+15*i,H-y+2*i,306+10*i,H-y-4*i,306,H-y)
        p.close()
        c.setFillColor(HexColor(k))
        c.drawPath(p,stroke=False,fill=True)

def imprint(c,data):
    write(c,39,35,BOOK,15.2,'Italic',INK)
    write(c,573,34,'A LOOSE LEAF',10.3,'Roman',RED,1.25,1)
    rule(c,39,46,573,46)
    write(c,306,90,TITLE,38,'Roman',INK,-.4,.5)
    write(c,306,116,'Four echoes, each with one altered note',16.4,'Italic',RED,anchor=.5)
    for i,pair in enumerate(data['pairs']):
        x=101.25+136.5*i
        write(c,x,149,pair['left'],12.8,'Italic',INK,anchor=.5,limit=123)
        write(c,x,210,pair['right'],12.8,'Italic',INK,anchor=.5,limit=114)
        write(c,x-11,271,pair['from'],13.4,'Roman',OCHRE,anchor=1)
        write(c,x,271,'to',12.4,'Italic',INK,anchor=.5)
        write(c,x+11,271,pair['to'],13.4,'Roman',RED)
    open_rule(c,293)
    write(c,39,326,'Chorale',22,'Roman',INK)
    write(c,573,324,'G MINOR   ·   FOUR VOICES',10.3,'Roman',RED,1.1,1)
    write(c,306,721,'In bar six the four old notes meet. The alto moves first, then the soprano, then the two lower voices together.',13.4,'Italic',INK,anchor=.5,limit=543)
    write(c,306,739,'The A sharp and C sharp of the echoes sound here as B flat and D flat.',13.4,'Italic',INK,anchor=.5,limit=537)
    rule(c,39,752,573,752,GOLD,.36)
    write(c,39,773,'OpenAI Codex for Sam',12.3,'Italic',INK)
    write(c,573,773,'After the cycle by Sam and Claude',11.5,'Roman',INK,.22,1)

def window(page):
    sheet=page.get_pixmap(colorspace=fitz.csGRAY)
    im=np.frombuffer(sheet.samples,np.uint8).reshape(sheet.height,sheet.width)
    ink=np.where(im<245)
    return fitz.Rect(ink[1].min(),ink[0].min(),
                     ink[1].max(),ink[0].max())

def render(data,doc,filename):
    fonts()
    stream=io.BytesIO()
    c=canvas.Canvas(stream,pagesize=(W,H),invariant=True)
    imprint(c,data)
    c.showPage()
    c.save()
    page=fitz.open(stream=stream.getvalue(),filetype='pdf')
    assert len(doc)==5 and all(len(d)==1 for d in doc)
    for i,d in enumerate(doc[:4]):
        x=101.25+136.5*i
        crop=fitz.Rect(19,22,179,134)
        image=window(d[0])
        assert crop.contains(image),(i,crop,image)
        page[0].show_pdf_page(fitz.Rect(x-64,155,x+64,244.6),d,0,clip=crop)
    crop=fitz.Rect(20,23,558,394)
    image=window(doc[4][0])
    assert crop.contains(image),(crop,image)
    page[0].show_pdf_page(fitz.Rect(37,335,575,706),doc[4],0,clip=crop)
    page.set_metadata(dict(title=TITLE+' · '+BOOK,author='OpenAI Codex for Sam, after Sam and Claude',
                           subject=CYCLE,creator='LilyPond / ReportLab'))
    page.save(filename,garbage=4,deflate=True)
    page.close()
    with fitz.open(filename) as result:
        assert len(result)==1 and '\ufffd' not in result[0].get_text()
        pix=result[0].get_pixmap(matrix=fitz.Matrix(2,2))
        rgb=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)
        assert rgb[:20].min()>240 and rgb[-20:].min()>240
        assert rgb[:,:30].min()>240 and rgb[:,-30:].min()>240
        for section in [rgb[310:490],rgb[670:1410]]:
            red=section[:,:,0]
            green=section[:,:,1]
            for r,g in [(170,101),(153,51)]:
                assert np.sum((red>r-3)&(red<r+3)&(green>g-3)&(green<g+3))>25
    print(filename,filename.stat().st_size,'bytes')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    args=ap.parse_args()
    root=args.root.resolve()
    data=json.loads((root/'echoes.json').read_text())
    assert len(data['pairs'])==len(data['voices'])==4
    for mark,key in [(1,'a'),(2,'b')]:
        source=sorted(p[key][p['index']]%12 for p in data['pairs'])
        found=sorted(note(p)[0]%12 for row in data['voices']for p,d,x in row if x==mark)
        assert source==found,(key,source,found)
    with tempfile.TemporaryDirectory() as tmp:
        docs=compile_music(data,Path(tmp))
        try:
            render(data,docs,root/'The-Proofreader.pdf')
        finally:
            for d in docs:d.close()

if __name__=='__main__':main()
