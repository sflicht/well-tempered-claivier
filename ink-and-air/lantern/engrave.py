"""The Clock and the Moth • a performing edition, with both keyboard parts.

Run python engrave.py song.json output.pdf. Requires lilypond 2.24.3,
reportlab, fonttools, pymupdf. A system installation or the lilypond
Python wheel works. The optional --source folder retains LilyPond files.
"""
from pathlib import Path
import argparse, json, math, re, shutil, subprocess, tempfile
from io import BytesIO
from math import cos, sin, pi
from statistics import mean

import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from fontTools.ttLib import TTFont as Font

HERE = Path(__file__).resolve().parent
W,H = 612,792
INK='#152d33'
SEA='#256769'
GOLD='#956325'
IVORY='#fcfaf2'
TITLE='The Clock and the Moth'
CYCLE='The Well-Tempered clAIvier'
TITLES=['Score', 'The Moth', 'The Clock']

def unit(t):
    q = round(t*4)
    assert abs(q-4*t)<1e-5
    return q

def pitch(e):
    spelling = e['spell']
    assert re.fullmatch('[a-g](is|es)?', spelling)
    n = e['p'] - {'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}[spelling[0]]
    n += spelling.count('es') - spelling.count('is')
    assert n%12==0, e
    steps = n//12 - 4
    return spelling + ("'" * steps if steps>0 else "," * -steps)

def atoms(start,stop,beat,rest):
    # Keep the crossing of a barline audible. In the two hands the same
    # six eighth notes split differently. Break over a pulse when needed.
    if rest and start==0 and stop==12:
        yield 12, '2.'
        return
    while start<stop:
        for ticks,shape in [(12,'2.'),(8,'2'),(6,'4.'),(4,'4'),(3,'8.'),(2,'8'),(1,'16')]:
            if start+ticks>stop: continue
            if start%beat+ticks>beat and start%beat: continue
            if rest and ticks>beat and (beat==6 or ticks!=8): continue
            if beat==6 and ticks==8: continue
            if start%2 and ticks>1: continue
            break
        yield ticks,shape
        start+=ticks

def express(events):
    # Dynamic letters for the long arc of each line. Suppress fluctuations
    # from the emphasis of a single attack or the lean into a short note.
    marks={}
    prev=None
    for t in range(0,1+int(events[-1]['t']),6):
        group=[n for n in events if t<=n['t']<t+6]
        if not group: continue
        v=mean(n['v'] for n in group)
        if prev is None or abs(v-prev)>6:
            label=['pp','p','mp','mf','f','ff'][sum(v>u for u in (40,49,57,67,75))]
            if not marks or label!=list(marks.values())[-1]:
                marks[unit(group[0]['t'])]=label
                prev=v
    return marks

def bars(voice,n,i):
    row=[[] for _ in range(n)]
    beat=6 if i>=2 else 4
    cursor=0
    events=voice['events']
    letters=express(events) if events else {}
    def put(a,b,e):
        while a<b:
            end=min(12-a%12,b-a)+a
            for ticks,dur in atoms(a%12, end-a+a%12, beat, e is None):
                if e is None:
                    s=('R' if ticks==12 else 'r')+dur
                else:
                    s=pitch(e)+dur
                    if a==unit(e['t']):
                        if e.get('short'): s+='-.'
                        if e.get('accent'): s+='->'
                        if a in letters:s+='\\'+letters[a]
                    if a+ticks<b:s+='~'
                row[a//12].append(s)
                a+=ticks
    for e in events:
        a=unit(e['t']);b=a+unit(e['d'])
        assert cursor<=a<b<=12*n
        put(cursor,a,None)
        put(a,b,e)
        cursor=b
    put(cursor,12*n,None)
    return [' '.join(x) for x in row]

def quoted(t):
    return '"'+str(t).replace('\\','').replace('"',"'")+'"'

def source(song,part,n):
    meta=song['metadata']
    groups=[[0,2],[0],[2]][part]
    # A page-turn is a decision for a pair of hands. Keep each player’s
    # print layout independent of the conductor's line endings.
    nsys = max(1,round(n/(6.8 if part else 5.3)))
    pages = math.ceil(nsys/(6 if part else 3))
    if n>24:
        nsys = pages*(6 if part else 3)
    # On the music stand both parts open at the same 40-bar span. Each
    # conductor's page starts at one of the five changes of character.
    turns=range(40 if part else 16,n,40 if part else 16) if n==80 else ()
    sections={int(m['t']/3):m['label'] for m in meta.get('markers',[])}
    lines=[r'''\version "2.24.3"
#(set-global-staff-size 18.0)
\header { tagline = ##f }
\paper {
  #(set-paper-size "letter")
  print-page-number = ##f
  indent = 12\mm
  short-indent = 5\mm
  top-margin = 21\mm
  bottom-margin = 19\mm
  left-margin = 15\mm
  right-margin = 15\mm
  ragged-last = ##f
  ragged-last-bottom = ##f
  system-system-spacing = #'((basic-distance . 14) (minimum-distance . 11) (padding . 2) (stretchability . 24))
  top-system-spacing = #'((basic-distance . 7) (minimum-distance . 6) (padding . 1))
  last-bottom-spacing = #'((basic-distance . 7) (minimum-distance . 5) (padding . 1))
''',f'  page-count = #{pages}\n  system-count = #{nsys}',r'''}
\score {
  <<
''']
    for idx in groups:
        name=['Moth','Clock'][idx//2]
        lines.append(r'\new PianoStaff \with { instrumentName = \markup \small \italic '+quoted(name)+
                     r' shortInstrumentName = \markup \small \italic '+quoted(name[0]+'.')+' } <<')
        for i in (idx,idx+1):
            filled=bars(song['voices'][i],n,i)
            lines.append(r'\new Staff ' + (r'\with { \consists Bar_number_engraver }' if i==groups[0] else '') + r' { \clef '+('bass' if i%2 else 'treble') +
                     r' \key d \minor \time '+('6/8' if i>=2 else '3/4'))
            if i<2:lines.append(r"\set Timing.beamExceptions = #'() \set Timing.beatStructure = 1,1,1")
            if i==groups[0]:
                unit_mark='4.' if i==2 else '4'
                tempo=round(meta['bpm']*(2/3 if i==2 else 1))
                lines.append(r'\tempo '+quoted(meta['tempo_text'])+f' {unit_mark} = {tempo}')
            for m,bar in enumerate(filled):
                if i==groups[0] and m in turns:
                    lines.append(r'\pageBreak')
                if i==groups[0] and m in (32,48):
                    motion='Pochissimo più mosso' if m==32 else 'Tempo primo'
                    lines.append(r'\tempo \markup \small \bold '+quoted(motion))
                if i==groups[0] and m in sections and m:
                    lines.append(r'\mark \markup \italic \small '+quoted(sections[m]))
                lines.append(f'  {bar} |')
            lines.append(r'\bar "|." }')
        lines.append('>>')
    lines.append(r''' >>
  \layout {
    \enablePolymeter
    \context {
      \Score
      \remove Bar_number_engraver
      \override BarNumber.font-size = #-1
      \override BarNumber.padding = #1.3
      \override RehearsalMark.self-alignment-X = #LEFT
      \override RehearsalMark.extra-spacing-height = #'(+inf.0 . -inf.0)
      \override RehearsalMark.padding = #1.6
      \override RehearsalMark.color = #(rgb-color 0.13 0.34 0.34)
      \override MetronomeMark.font-size = #0
    }
    \context {
      \Staff
      \override DynamicText.font-size = #-1
      \override Stem.thickness = #1.15
    }
  }
}''')
    return '\n'.join(lines)

def body(folder,song,part):
    n=math.ceil(max(e['t']+e['d'] for v in song['voices'] for e in v['events'])/3)
    name=('full','moth','clock')[part]
    path=folder/(name+'.ly')
    path.write_text(source(song,part,n),encoding='utf-8')
    binary=shutil.which('lilypond')
    if not binary:
        import lilypond
        binary=lilypond.executable()
    result=subprocess.run([str(binary),'-dno-point-and-click',path.name],cwd=folder,
                         stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if result.returncode or 'warning:' in result.stdout:
        print(result.stdout)
    result.check_returncode()
    return fitz.open(path.with_suffix('.pdf'))

def fonts():
    for key in ['Roman','Italic']:
        font=Font(HERE.parent/'type'/(key+'.woff'))
        font.flavor=None
        dst=BytesIO()
        font.save(dst)
        dst.seek(0)
        pdfmetrics.registerFont(TTFont(key,dst))

def face(c,x,y,text,size=12,font='Roman',color=INK,space=0,align=0.5):
    length=pdfmetrics.stringWidth(text,font,size)+space*(len(text)-1)
    t=c.beginText(x-align*length,y)
    t.setFont(font,size)
    t.setCharSpace(space)
    t.setFillColor(HexColor(color))
    t.textOut(text)
    c.drawText(t)
    return length

def pen(c,color=INK,width=.45):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))
    c.setLineCap(1)
    c.setLineJoin(1)

def orb(c,x,y,r,fill=None,line=True):
    if fill:c.setFillColor(HexColor(fill))
    c.circle(x,y,r,stroke=line,fill=bool(fill))

def star(c,x,y,r,color=GOLD):
    c.saveState()
    c.translate(x,y)
    pen(c,color,.55)
    for j in range(4):
        c.rotate(45)
        a=r*(.48 if not j%2 else 1)
        c.line(0,-a,0,a)
    orb(c,0,0,r*.18,color)
    c.restoreState()

def dial(c):
    # Two concentric trains of marks, one of 36 and one of 24. The
    # hour ring is shared, just as the different pulses share a barline.
    for r,k,w in [(137,GOLD,1.15),(134,GOLD,.38),(123,GOLD,.35),(106,SEA,.5),(103,GOLD,.7),(90,GOLD,.33)]:
        pen(c,k,w)
        orb(c,0,0,r)
    for j in range(144):
        c.saveState()
        c.rotate(j*2.5)
        if j%12==0:
            pen(c,GOLD,.5)
            c.line(0,125,0,145)
            orb(c,0,134,2,IVORY)
            orb(c,0,145,1.2,GOLD)
            star(c,0,137,6)
        else:
            pen(c,GOLD,.36)
            c.line(0,125,0,129 if j%4 else 132)
        if j%4==0:orb(c,0,97,1.5,GOLD if j%12 else IVORY)
        if j%6==0:orb(c,0,110,1.35,SEA if j%12 else IVORY)
        c.restoreState()
    for j,numeral in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()):
        ang=pi*j/6
        face(c,116.4*sin(ang),116.4*cos(ang)-3,numeral,9.5,'Roman',GOLD,.28)
    for j in range(48):
        c.saveState()
        c.rotate(j*7.5)
        pen(c,GOLD,.25)
        c.line(0,37,0,82 if j%3 else 90)
        if j%6==0: star(c,0,76,4)
        c.restoreState()
    for x,y,r,z in [(-26,40,29,24),(19,49,16,17),(12,-54,29,26),(-23,-35,11,12)]:
        c.saveState()
        c.translate(x,y)
        pen(c,GOLD,.5)
        orb(c,0,0,r,IVORY)
        for i in range(z):
            c.rotate(360/z)
            pen(c,GOLD,2.2)
            c.line(0,r,0,r+2.5)
            if not i%4:
                pen(c,GOLD,.8)
                c.line(0,3,0,r-3)
        pen(c,GOLD,.48)
        for u in [3,5,r-3,r-.8]:orb(c,0,0,u)
        c.restoreState()
    c.saveState()
    c.rotate(-23)
    pen(c,SEA,1.23)
    c.line(0,-91,0,91)
    orb(c,0,84,3.5,IVORY)
    orb(c,0,-75,5,IVORY)
    c.restoreState()

def moth(c):
    # An original copperplate vignette. Radial curves split into fine
    # veins at their tips. The two ocelli pick up the circular hour ring.
    def wing(hind):
        if hind:
            a=(0,2)
            edges=[(30,4,79,8,90,-15),(85,-49,43,-38,41,-58),
                   (37,-73,61,-85,26,-116),(45,-73,10,-86,0,-16)]
            points=[(14,-58),(24,-71),(32,-94),(39,-56),(47,-48),(60,-43),(72,-37),(82,-28)]
            eye=(40,-25)
        else:
            a=(0,1)
            edges=[(38,57,139,52,173,51),(150,44,145,23,123,18),
                   (110,15,106,5,94,4),(84,3,71,-12,61,-9),
                   (42,-14,12,-14,0,1)]
            points=[(160,46),(152,39),(144,34),(131,25),(117,19),
                    (105,13),(94,7),(82,2),(74,-2),(60,-6),(45,-7)]
            eye=(72,20)
        def trace():
            path=c.beginPath()
            path.moveTo(*a)
            for b in edges:path.curveTo(*b)
            path.close()
            return path
        path=trace()
        c.saveState()
        pen(c,INK,1.2)
        c.setFillColor(HexColor('#e3f0e3' if hind else '#f3f6e9'))
        c.drawPath(path,fill=1)
        c.clipPath(path,stroke=0)
        pen(c,SEA,.35)
        for j,(x,y) in enumerate(points):
            y0=-4 if hind else 9
            c.bezier(1,0,17,y0,.55*x,.45*y+y0,x,y)
            for h in range(7):
                u=.9*h-2.8
                pen(c,SEA,.13)
                c.bezier(2,0,12,y0+u*.8,.58*x,.38*y+y0+u,x+u*.63,y+u*.85)
            pen(c,SEA,.44)
        pen(c,INK,.96)
        if not hind:
            c.bezier(0,2,31,39,103,52,166,49)
            c.bezier(0,1,19,14,62,4,101,45)
            c.bezier(99,3,106,21,130,31,140,51)
            c.bezier(27,-9,84,-1,131,23,155,38)
            pen(c,GOLD,2)
            c.bezier(3,0,40,55,107,51,167,51)
            pen(c,SEA,.55)
            for i in range(10):
                orb(c,37+10*i,-8+i*.85+i*i*.28,.98,IVORY)
        else:
            c.bezier(18,-30,37,-51,46,-83,32,-112)
            pen(c,GOLD,.87)
            c.bezier(14,-28,33,-49,45,-83,31,-112)
            c.bezier(20,-52,36,-16,67,-39,85,-25)
        c.restoreState()
        x,y=eye
        pen(c,SEA,.6)
        for rad,col in [(9,IVORY),(7,GOLD),(5,INK),(3,'#cfebe2')]:
            orb(c,x,y,rad,col)
        orb(c,x-1,y+1,1.8,IVORY,False)
    for reflect in [1,-1]:
        c.saveState()
        c.scale(reflect,1)
        wing(True)
        wing(False)
        pen(c,INK,.7)
        c.bezier(0,8,0,18,19,32,28,37)
        for j in range(12):
            k=j/12
            x,y=k*21+5,17+k*18
            c.bezier(x,y-1,x+1,y+3,x+3,y+3,x+2,y+5)
        c.restoreState()
    pen(c,INK,.8)
    c.setFillColor(HexColor(INK))
    c.ellipse(-4,-32,4,3,fill=1)
    for j in range(7):
        pen(c,GOLD,.45)
        w=math.sqrt(16-((j-2)/2)**2)
        c.line(-w,-7-j*3.2,w,-7-j*3.2)
    orb(c,0,2,7,INK)
    orb(c,0,11,4,INK)
    star(c,0,3,4,IVORY)

def flourish(c,y):
    pen(c,GOLD,.42)
    c.line(236,y,295,y)
    c.line(317,y,376,y)
    star(c,W/2,y,6)

def cover(c):
    c.saveState()
    c.setFillColor(HexColor(IVORY))
    c.rect(0,0,W,H,fill=1,stroke=0)
    pen(c,GOLD,.6)
    c.rect(26,26,W-52,H-52)
    pen(c,GOLD,.25)
    c.rect(30,30,W-60,H-60)
    for x in (30,W-30):
        for y in (30,H-30):star(c,x,y,8)
    face(c,W/2,710,CYCLE,15,'Roman',SEA,2.0)
    flourish(c,680)
    face(c,W/2,610,TITLE,48,'Roman',INK,-.64)
    face(c,W/2,569,'Two inventions for two keyboards',23,'Italic',SEA)
    c.saveState()
    c.translate(W/2,356)
    c.scale(1.12,1.12)
    dial(c)
    c.rotate(11)
    c.scale(.92,.92)
    moth(c)
    c.restoreState()
    face(c,W/2,131,'SCORE   &   PARTS',11,'Roman',GOLD,2.8)
    flourish(c,107)
    face(c,W/2,72,'OpenAI Codex for Sam',15.5,'Italic',INK)
    c.restoreState()

def margin(c,folio,label):
    pen(c,GOLD,.4)
    c.line(42,744,570,744)
    face(c,42,754,TITLE,15,'Italic',INK,0,0)
    face(c,570,755,label.upper(),10,'Roman',SEA,1.4,1)
    right=(folio%2)==1
    face(c,42 if right else 570,28,CYCLE+'  ·  OpenAI Codex for Sam',10.5,
         'Roman',INK,.27,0 if right else 1)
    x=562 if right else 50
    face(c,x,27,str(folio),13,'Roman',INK)
    star(c,x+(-21 if right else 21),31,4)

def paragraph(c,text,x,y,width,size=15,lead=19):
    line=''
    for word in text.split()+['']:
        if not word or pdfmetrics.stringWidth(line+' '+word,'Roman',size)>width:
            face(c,x,y,line,size,align=0)
            line=''
            y-=lead
        line=(line+' '+word).strip()
    return y

def key_page(c,song,refs):
    margin(c,2,'For the players')
    links=[]
    x=69
    face(c,x,677,'A bar in common',32,'Roman',INK,-.4,0)
    paragraph(c,'The Clock counts two beats to a bar. The Moth counts three. '
                'Agree on the length of an eighth note and meet on each downbeat.',
              x,644,471,15.5,20)
    xs=[218+i*54 for i in range(6)]
    for j,(name,meter,group,col) in enumerate([('Moth','34',2,SEA),('Clock','68',3,GOLD)]):
        y=540-j*57
        face(c,x,y-5,name,18,'Italic',col,0,0)
        for i,d in enumerate(meter):
            face(c,x+78,y+2-13*i,d,16,'Roman',INK)
        for i,X in enumerate(xs):
            pen(c,col,.55)
            if i%group==0:
                a=X-13
                b=xs[i+group-1]+13
                c.bezier(a,y+8,a+3,y+25,b-3,y+25,b,y+8)
                c.line(a,y,a+10,y)
                orb(c,X,y,5.2,col)
            else:
                orb(c,X,y,3.1,None)
            if i%group!=group-1:c.line(X+5,y,X+54-5,y)
        c.line(507,y-12,507,y+12)
    face(c,x,423,'Playing together',19,'Italic',SEA,0,0)
    y=paragraph(c,'Let the Clock release each tooth cleanly. The Moth should carry the '
                'sound from one finger to the next, even over a barline. The dynamics below each '
                'staff suggest how much weight to give that hand.',x,399,471,14.3,18)
    y=paragraph(c,'Try the two inventions separately first. On the next pass, let the other '
                'player join. When the Clock falls silent, keep counting with the Moth.',x,y-8,471,14.3,18)
    y-=21
    face(c,x,y,'Rehearsal points',19,'Italic',SEA,0,0)
    sections=song['metadata']['markers']
    count=math.ceil(len(sections)/2)
    for j,m in enumerate(sections):
        X=x+(j//count)*241
        Y=y-25-(j%count)*min(20,(y-140)/count)
        links.append(fitz.Rect(X,H-Y-14,X+231,H-Y+5))
        face(c,X+16,Y,str(1+int(m['t']//3)),13.5,'Roman',GOLD,0,1)
        face(c,X+31,Y,m['label'],13.5,'Roman',INK,0,0)
    pen(c,GOLD,.4)
    c.line(x,118,W-x,118)
    for j,ref in enumerate(refs):
        X=x+157*j
        face(c,X,93,'p. '+str(ref),13,'Italic',GOLD,0,0)
        face(c,X+39,93,TITLES[j],15,'Roman',INK,0,0)
    face(c,x,62,'The first gesture of the Moth recalls the subject of J. S. Bach’s Fugue VIII, BWV 853.',12,'Italic',SEA,0,0)
    return links

def jump(page,rect,folio,y=0):
    page.insert_link({'kind':fitz.LINK_GOTO,'from':rect,'page':folio-1,'to':fitz.Point(0,y)})

def rehearsals(book,markers,start):
    # Locate the actual typeset headings. Systems wrap differently in each part.
    for m in markers:
        bar=1+int(m['t']//3)
        if bar==1:
            yield bar,m['label'],start,0
            continue
        for i,page in enumerate(book):
            hits=page.search_for(m['label'])
            if hits:
                y=hits[0].y0
                yield bar,m['label'],start+i,0 if y<110 else y-16
                break
        else:
            raise ValueError('Missing rehearsal mark '+m['label'])

def edition(song,output,folder):
    fonts()
    books=[body(folder,song,i) for i in range(3)]
    refs=[3,3+len(books[0]),3+len(books[0])+len(books[1])]
    dst=BytesIO()
    c=canvas.Canvas(dst,pagesize=(W,H),invariant=True)
    cover(c)
    c.showPage()
    links=key_page(c,song,refs)
    c.showPage()
    for i,book in enumerate(books):
        for j in range(len(book)):
            margin(c,refs[i]+j,TITLES[i])
            c.showPage()
    c.save()
    doc=fitz.open(stream=dst.getvalue(),filetype='pdf')
    outline=[[1,TITLE,1],[1,'For the players',2]]
    for i,book in enumerate(books):
        outline.append([1,TITLES[i],refs[i]])
        jump(doc[1],fitz.Rect(69+i*157,H-110,69+(i+1)*157,H-87),refs[i])
        for k,(bar,label,folio,y) in enumerate(rehearsals(book,song['metadata']['markers'],refs[i])):
            outline.append([2,f'{bar}  {label}',folio,y])
            if i==0:
                jump(doc[1],links[k],folio,y)
        for j,page in enumerate(book):
            dest=doc[refs[i]+j-1]
            dest.show_pdf_page(dest.rect,book,j)
            jump(dest,fitz.Rect(42,19,570,48),2)
    doc.set_toc(outline)
    doc.set_metadata(dict(title=TITLE+' · Score and parts',author='OpenAI Codex for Sam',subject=CYCLE,
                          creator='LilyPond / ReportLab',creationDate='',modDate=''))
    doc.save(output,garbage=4,deflate=True)
    doc.close()
    print(output, '·',len(books[0]),'score pages +',len(books[1]),'+',len(books[2]),'part pages.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('song',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--source',type=Path,help='Keep editable LilyPond files in this directory')
    args=parser.parse_args()
    args.output.parent.mkdir(exist_ok=True,parents=True)
    song=json.loads(args.song.read_text(encoding='utf8'))
    with tempfile.TemporaryDirectory() as tmp:
        folder=args.source or Path(tmp)
        folder.mkdir(exist_ok=True,parents=True)
        edition(song,args.output,folder)
