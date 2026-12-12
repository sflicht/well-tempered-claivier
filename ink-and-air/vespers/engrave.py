"""Performing scores for Vespers, from the same four manuscripts as the records.

Run python3 engrave.py in this directory once the four JSON scores exist.
Pass --source to retain the LilyPond sources in edition/plates/.
"""
from pathlib import Path
from io import BytesIO
import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile

import fitz
from fontTools.ttLib import TTFont as Font
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'edition'
PIECES = ['mirror','prelude','fugue','after']
NAMES = ['Mirror','Prelude-IX','Fugue-IX','After']
BOOK = 'The Well-Tempered clAIvier'
W,H = 612,792
GOLD = '#986926'
RED = '#9b422a'
INK = '#192f38'
PAPER = '#fcfaf2'

# Divide the work into openings the player can see at a glance.
# Each inner list contains the last bar of each system on one page.
BREAKS = dict(
    mirror=[[4,7,10,13,17],[20,23,26,29,33],[36,39,42,44]],
    prelude=[[3,6,9,12],[15,18,21,24]],
    fugue=[[8,14,20,28],[36,44,51,58]],
    after=[[8,14,20,27]],
)
SIZE = dict(mirror=18, prelude=17.5, fugue=17.5, after=18)
# Voice sent to each stave, top to bottom. Keep the octave of the
# encoded note when changing hands or moving between manual and pedal.
def desks(work,bar):
    if work=='mirror':
        if bar in (3,4,5,20,21,22,23):return [[0],[1,2,3]]
        if bar in (27,28,29):return [[0,1,2],[3]]
        return [[0,1],[2,3]]
    if work=='fugue':
        return [[0],[1,2],[3]] if 50<=bar<=53 else [[0,1],[2],[3]]
    if work=='prelude':
        return [[0,1],[2],[3,4]]
    return [[0],[1],[2]]

def clefs(work,staff):
    if staff==0: return {1:'treble'}
    if staff==2: return {1:'bass'}
    if work=='prelude': return {1:'bass',9:'treble',13:'bass',18:'treble',23:'bass'}
    if work=='fugue': return {1:'bass',9:'treble',16:'bass',26:'treble',32:'bass',37:'treble',47:'bass',50:'treble',54:'bass'}
    if work=='after':return {1:'treble'}
    if work=='mirror':return {1:'bass',6:'treble',8:'bass',22:'treble',25:'bass',35:'treble',37:'bass'}
    return {1:'bass'}

# First eighth of each change of hand in the middle line. A vertical
# transfer between staves never breaks a tie or changes a sounding pitch.
ALTO={2:[0],5:[0],6:[0,6],7:[0,6,9],8:[6],9:[9],12:[6],14:[9],15:[6],
      16:[9],17:[0,3,6],18:[6],19:[0,11],21:[6,9],22:[3]}

def tick(t):
    z=round(t*4)
    assert abs(z-t*4)<1e-5, t
    return z

def pitch(e):
    sp=e['spell']
    assert re.fullmatch('[a-g](is|es)?',sp),sp
    rel=e['p']-dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)[sp[0]]+sp.count('es')-sp.count('is')
    assert rel%12==0,(rel,e)
    z=rel//12-4
    return sp+("'"*z if z>0 else ','*(-z))

def atoms(start,stop,n,rest):
    # Count compound beats in the Pastorale. A half bar belongs together,
    # and a syncopation should still let the reader see across the middle.
    if start==0 and stop==n and rest:
        yield n,{12:'2.',16:'1',24:'1.'}[n]
        return
    unit=6 if n==24 else 4
    while start<stop:
        for size,shape in [(24,'1.'),(16,'1'),(12,'2.'),(8,'2'),(6,'4.'),(4,'4'),(3,'8.'),(2,'8'),(1,'16')]:
            if start+size>stop:continue
            if start%2 and size>1:continue
            if start%unit and start%unit+size>unit:continue
            if n==24 and size>6 and (size not in (12,24) or start%12):continue
            if n==16 and size>4 and (start%8 or (size==12 and rest)):continue
            if n==12 and size>4 and (rest or start%4):continue
            if rest and size not in (1,2,4,6,8,12):continue
            if rest and n!=24 and size==6:continue
            break
        yield size,shape
        start+=size

def divide(voice,n,bars):
    seq=[[] for _ in range(bars)]
    cursor=0
    def fragment(a,b,e):
        while a<b:
            stop=min(n-a%n,b-a)+a%n
            for k,length in atoms(a%n,stop,n,e is None):
                if e is None:
                    txt=('R' if k==n else 'r')+length
                else:
                    txt=pitch(e)+length
                    if a+k<b:txt+='~'
                seq[a//n].append(txt)
                a+=k
    for e in voice['events']:
        a,b=tick(e['t']),tick(e['t']+e['d'])
        assert cursor<=a<b<=n*bars,(cursor,a,b,e)
        fragment(cursor,a,None)
        fragment(a,b,e)
        cursor=b
    fragment(cursor,n*bars,None)
    return [' '.join(row) for row in seq]

def quote(t):
    return '"'+t.replace('"',"'").replace('\\','')+'"'

def source(work,song):
    m=song['metadata']
    nn,dd=m['meter']
    n=nn*16//dd
    bars=math.ceil(max(tick(e['t']+e['d']) for v in song['voices'] for e in v['events'])/n)
    pages=BREAKS[work]
    assert pages[-1][-1]==bars,(work,bars,pages)
    cuts=[z for pg in pages for z in pg]
    full={12:'2.',16:'1',24:'1.'}[n]
    tokens=[divide(v,n,bars) for v in song['voices']]
    if work=='prelude':
        left=False
        transits={}
        start_left={}
        for b in range(1,bars+1):
            row=tokens[1][b-1].split()
            parts=[]
            t=0
            assigned={left}
            for note in row:
                if t/2 in ALTO.get(b,()):
                    left=not left
                    parts.append(r'\change Staff = "lh" \voiceOne' if left else r'\change Staff = "rh" \voiceTwo')
                if not t:
                    assigned={left}
                    start_left[b]=left
                assigned.add(left)
                parts.append(note)
                d=re.search(r'(\d+)(\.?)',note)
                t+=16//int(d[1])*(1.5 if d[2] else 1)
            assert t==n
            transits[b]=assigned
            tokens[1][b-1]=' '.join(parts)
        assert not left
    if work=='mirror':
        # In the first descending sequence split the running line
        # between two hands, keeping each group of four together.
        for line,bar,changes in [(1,6,{3:'lh',4:'rh'}),(2,10,{0:'rh',4:'lh'}),(2,12,{0:'rh',4:'lh',8:'rh'}),
                                 (2,29,{2:'lh'}),(1,36,{4:'lh'}),(2,38,{1:'rh',4:'lh'})]:
            joined=[]
            for j,t in enumerate(tokens[line][bar-1].split()):
                if j in changes:
                    dest=changes[j]
                    up=dest=='lh' and bar!=6
                    joined.append(r'\change Staff = "'+dest+'" '+(r'\voiceOne' if up else r'\voiceTwo'))
                joined.append(t)
            tokens[line][bar-1]=' '.join(joined)
    # Keep voices on their own stems where the contrapuntal motion meets.
    # Give a solo its natural stem direction and avoid phantom whole rests.
    def stave(k,layer,bar):
        group=desks(work,bar)[k]
        if len(group)>2:
            group=[i for i in group if tokens[i][bar-1]!='R'+full]
            assert 1<=len(group)<=2,(work,bar,group)
        if len(group)>1 and layer==1:
            z=tokens[group[1]][bar-1]
            if z=='R'+full:return 's'+full
        if len(group)<=layer:return 's'+full
        if layer==0 and len(group)>1 and tokens[group[0]][bar-1]=='R'+full and tokens[group[1]][bar-1]!='R'+full:
            return 's'+full
        i=group[layer]
        other=group[1-layer] if len(group)==2 else None
        z=tokens[i][bar-1]
        duo=other is not None and tokens[other][bar-1]!='R'+full
        sign=(r'\voiceOne' if not layer else r'\voiceTwo') if duo else r'\oneVoice'
        if work=='mirror':
            if (i==1 and bar in (10,12,38)) or (i==2 and bar==6):sign=r'\voiceOne'
            if (i==3 and bar==29) or (i==2 and bar==36):sign=r'\voiceTwo'
            sign=r'\change Staff = "'+['rh','lh'][k]+'" '+sign
        if work=='prelude' and i==0 and transits[bar]=={True}:sign=r'\oneVoice'
        if work=='prelude' and i==1 and start_left[bar]:sign=r'\voiceOne'
        if work=='prelude' and i==2 and True in transits[bar]:sign=r'\voiceTwo'
        if work=='prelude' and i==4:
            z=r"\tiny \override NoteHead.style = #'cross "+z
        return sign+' '+z
    result=[r'''\version "2.24.3"
#(set-global-staff-size '''+str(SIZE[work])+r''')
\header { tagline = ##f }
\paper {
  #(set-paper-size "letter")
  indent = 0
  short-indent = 0
  top-margin = 8\mm
  bottom-margin = 10\mm
  left-margin = 15\mm
  right-margin = 15\mm
  print-page-number = ##f
  ragged-right = ##f
  ragged-last = ##f
  ragged-bottom = ##t
  ragged-last-bottom = ##t
}
\score {
  <<
  \new PianoStaff <<
''']
    for k in range(len(desks(work,1))):
        if k==2:result.extend([r'  >>'])
        result.extend([r'  \new Staff = "'+['rh','lh','ped'][k]+'" <<',r'    \new Voice {'])
        result.append(r'    \clef '+clefs(work,k)[1]+r' \key '+m['key'].lower()+' \\'+m['mode']+r' \time '+f'{nn}/{dd}')
        if k==0:
            bpm=float(m['bpm'])
            shape,rate={'fugue':('2',bpm/2),'prelude':('4.',bpm/1.5)}.get(work,('4',bpm))
            tempo=m.get('tempo_text','').split(', dotted')[0]
            result.append('    \\tempo '+quote(tempo)+f' {shape} = {round(rate)}')
        for b in range(1,bars+1):
            if b!=1 and b in clefs(work,k):
                result.append('    \\clef '+clefs(work,k)[b])
            markings=m.get('markers',[])
            if work=='mirror':
                # Set the signatures over their first notes. A shorter
                # text for these two interjections fits inside each seam.
                markings=[dict(t=t,label=label) for t,label in
                          [(64.5,'B A C H'),(68,'Inversus'),(128.5,'In speculo'),(132,'Stretto'),(168,'Coda')]]
            mark=[z for z in markings if z['t'] and n*(b-1)<=tick(z['t'])<n*b] if k==0 else []
            if mark:
                z=mark[0]
                offset=tick(z['t'])-n*(b-1)
                if offset:result.append(f'    s16*{offset}')
                result.append('    \\mark \\markup \\italic '+quote(z['label']))
                result.append(f'    s16*{n-offset} |')
            else:result.append('    s'+full+' |')
            if k==0 and b==bars and work=='prelude':
                result.append(r'    \once \override Score.RehearsalMark.self-alignment-X = #RIGHT')
                result.append(r'    \once \override Score.RehearsalMark.break-visibility = #end-of-line-visible')
                result.append(r'    \mark \markup \italic "attacca"')
            if k==0 and b in cuts and b<bars:result.append(r'    \pageBreak')
        result.extend([r'    \bar "|." }'])
        for layer in range(1+any(len(desks(work,b)[k])>=2 for b in range(1,bars+1))):
            result.append(r'    \new Voice {')
            for b in range(1,bars+1):
                result.append('      '+stave(k,layer,b)+' |')
            result.append('    }')
        result.append('  >>')
    if len(desks(work,1))==2:result.append('  >>')
    result.append(r'''  >>
  \midi {
    \context { \Staff \remove Staff_performer }
    \context { \Voice \consists Staff_performer }
  }
  \layout {
    \context {
      \Score
      \override BarNumber.font-size = #-1
      \override BarNumber.padding = #1.2
      \override MetronomeMark.font-size = #0
      \override MetronomeMark.padding = #2.0
      \override RehearsalMark.font-size = #-1
      \override RehearsalMark.padding = #1.3
      \override RehearsalMark.self-alignment-X = #LEFT
      \override RehearsalMark.color = #(rgb-color 0.58 0.24 0.15)
    }
    \context {
      \PianoStaff
      \override StaffGrouper.staff-staff-spacing.minimum-distance = #10
      \override StaffGrouper.staff-staff-spacing.padding = #1.7
    }
    \context {
      \Staff
      \override VerticalAxisGroup.staff-staff-spacing.minimum-distance = #10
      \override VerticalAxisGroup.staff-staff-spacing.padding = #1.7
      \override Stem.thickness = #1.15
    }
  }
}''')
    return '\n'.join(result)

def check_typesetting(path,song):
    """Read back LilyPond's own performance of the print file.

    Each notated voice receives a separate MIDI channel so that two
    coincident notes remain two distinct events, including the unison
    in the mirror. This checks every pitch, attack and tied duration.
    """
    from collections import Counter
    import mido
    midi=mido.MidiFile(path)
    actual=Counter()
    for track in midi.tracks:
        tick=0
        held={}
        for item in track:
            tick+=item.time
            if item.type not in ('note_on','note_off'):continue
            if item.type=='note_on' and item.velocity:
                assert item.note not in held
                held[item.note]=tick
            else:
                start=held.pop(item.note)
                actual[start/midi.ticks_per_beat,(tick-start)/midi.ticks_per_beat,item.note]+=1
        assert not held
    expected=Counter((e['t'],e['d'],e['p']) for v in song['voices'] for e in v['events'])
    assert actual==expected,(path,expected-actual,actual-expected)
    print(path.stem,sum(expected.values()),'notes checked')

def plates(work,song,tmp):
    src=tmp/(work+'.ly')
    src.write_text(source(work,song))
    binary=shutil.which('lilypond')
    if not binary:
        import lilypond
        binary=lilypond.executable()
    log=subprocess.run([binary,'-dno-point-and-click',src.name],cwd=tmp,
                       text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if log.returncode or 'warning:' in log.stdout or 'error:' in log.stdout:print(log.stdout)
    log.check_returncode()
    check_typesetting(src.with_suffix('.midi'),song)
    src.with_suffix('.midi').unlink()
    book=fitz.open(src.with_suffix('.pdf'))
    assert len(book)==sum(map(len,BREAKS[work])),(work,len(book))
    return book

def crop(page):
    rect=fitz.Rect()
    for kind,bounds in page.get_bboxlog():
        if kind in ('fill-text','fill-path','stroke-path'):
            rect|=fitz.Rect(bounds)
    return rect


def fonts():
    for key in ['Roman','Italic']:
        font=Font(ROOT.parent/'type'/(key+'.woff'))
        font.flavor=None
        dst=BytesIO()
        font.save(dst)
        dst.seek(0)
        pdfmetrics.registerFont(TTFont(key,dst))

def write(c,x,y,words,size=13,style='Roman',ink=INK,tracking=0,anchor=0):
    length=pdfmetrics.stringWidth(words,style,size)+tracking*(len(words)-1)
    t=c.beginText(x-length*anchor,y)
    t.setFillColor(colors.HexColor(ink))
    t.setFont(style,size)
    t.setCharSpace(tracking)
    t.textOut(words)
    c.drawText(t)
    return length

def rule(c,x,y,x1,y1,color=GOLD,w=.45):
    c.setStrokeColor(colors.HexColor(color))
    c.setLineWidth(w)
    c.line(x,y,x1,y1)

def line(c,pts,color=INK,w=.5,fill=None):
    p=c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:p.lineTo(*pt)
    c.setStrokeColor(colors.HexColor(color))
    c.setLineWidth(w)
    if fill:
        p.close()
        c.setFillColor(colors.HexColor(fill))
    c.drawPath(p,fill=bool(fill),stroke=bool(w))

def swallow(c,x,y,scale,angle=0):
    # A forked tail extended with two long rectrices. The head, wings
    # and the fine white line of the breast are one silhouette.
    c.saveState()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(scale,scale)
    c.setLineCap(1)
    p=c.beginPath()
    p.moveTo(-10,-2)
    p.curveTo(-15,-1,-26,5,-40,8)
    p.curveTo(-27,8,-17,5,-9,3)
    p.curveTo(-6,3,-3,5,0,6)
    p.curveTo(-2,19,-20,31,-33,37)
    p.curveTo(-15,37,5,28,11,8)
    p.curveTo(14,8,18,10,21,6)
    p.lineTo(27,5)
    p.lineTo(21,4)
    p.curveTo(18,0,13,-2,8,-3)
    p.curveTo(-2,-17,-19,-23,-39,-18)
    p.curveTo(-27,-18,-8,-9,-4,-4)
    p.lineTo(-12,-3)
    p.curveTo(-20,-6,-31,-8,-47,-7)
    p.curveTo(-32,-7,-18,-4,-10,-2)
    c.setFillColor(colors.HexColor(INK))
    c.drawPath(p,fill=1,stroke=0)
    c.setStrokeColor(colors.HexColor(PAPER))
    c.setLineWidth(.65)
    c.bezier(19,3,14,-1,6,-2,-7,-1)
    c.bezier(-35,-18,-20,-19,-6,-13,2,-5)
    c.bezier(-26,35,-14,32,3,21,5,10)
    c.setFillColor(colors.HexColor(RED))
    c.circle(16,4,1.4,fill=1,stroke=0)
    c.restoreState()

def fold(c):
    """Project the ruled copperplate directly into the PDF.

    At a full turn the five rulings meet themselves in reverse order.
    This small, schematic plate carries the five-note Royal head and
    its reflected answer, with the one pivot note in red.
    """
    from math import sin,cos,pi
    def f(t,v):
        r=157+v*cos(t/2-.49)
        return (1.10*r*cos(t),.51*r*sin(t)+.86*v*sin(t/2-.49))
    c.saveState()
    c.translate(W/2,361)
    c.rotate(13)
    c.setLineCap(1)
    c.setLineJoin(1)
    def arc(a,b,y,n=64):return [f(a+(b-a)*j/n,y) for j in range(n+1)]
    # The far half of the fold lies beneath the return.
    for start,end in [(-.18,pi+.10),(pi+.10,2*pi-.18)]:
        border=arc(start,end,42)+arc(end,start,-42)
        line(c,border,INK,0,PAPER)
        for y in (-42,42):line(c,arc(start,end,y),INK,.72)
        for y in (-39,39,-34,34):
            line(c,arc(start,end,y),GOLD,.73 if abs(y)==39 else .30)
        for y in range(-2,3):line(c,arc(start,end,7*y),INK,.46)
        for i in range(330):
            t=start+(i+.5)*(end-start)/330
            a=.5+.5*sin(2*t+.56)
            d=4+21*a**3
            for sign in (1,-1):
                line(c,[f(t,sign*37),f(t+.019,sign*(37-d*.73))],GOLD,.23)
        # The head of the subject, shown by scale step. Its mirror
        # exchanges C and G. E flat alone remains on the same ruling.
        for flank in range(2):
            mid=(pi*.50 if start<0 else pi*1.50)+(flank-.5)*.87
            degrees=[-2,0,2,3,-3]
            if start<0:degrees=[-a for a in degrees]
            for j,degree in enumerate(degrees):
                t=mid+[-.32,-.13,-.025,.09,.28][j]
                pos=3.5*degree
                color=RED if j==1 else INK
                edge=[f(t+.035*cos(a*pi/20),pos+3.3*sin(a*pi/20)+1.4*cos(a*pi/20)) for a in range(40)]
                line(c,edge,color,.4,color)
                line(c,[f(t+.032,pos+1.3),f(t+.032,pos+20)],color,.75)
            a,b=mid-.13+.032,mid-.025+.032
            p,q=degrees[1]*3.5+20,degrees[2]*3.5+20
            line(c,[f(a,p),f(b,q),f(b,q-2.6),f(a,p-2.6)],INK,.22,INK)
    c.restoreState()

def cover(c):
    c.setFillColor(colors.HexColor(PAPER))
    c.rect(0,0,W,H,fill=1,stroke=0)
    write(c,W/2,708,BOOK,16,'Roman',INK,1.7,.5)
    write(c,W/2,611,'Vespers',76,'Roman',INK,-1.1,.5)
    write(c,W/2,566,'Four pieces for the keyboard',21,'Italic',RED,.25,.5)
    fold(c)
    swallow(c,301,355,1.04,17)
    swallow(c,448,500,.45,8)
    swallow(c,482,530,.26,26)
    write(c,W/2,143,'PERFORMING SCORE',11.7,'Roman',RED,2.9,.5)
    rule(c,260,121,352,121)
    write(c,W/2,86,'OpenAI Codex for Sam',17,'Italic',INK,0,.5)

HEADINGS=['The name in the fold','The sinking bell','Ricercar in circulo','The last swallow']
GENRES=['Möbius fugue in C minor','Prelude IX in E major','Fugue IX in E major','Canon at the octave']
NOTES=[
    'B flat, A, C, B natural spell B–A–C–H in German. Give bar 17 the weight of a signature. '
    'Keep the beat through the rest, and let the next entry turn the opening phrase upside down. The right hand answers the signature at 33.',
    'The crosses are an optional bell on E at the original pitch. At beat three of bar 11, take both As in the right hand. '
    'At a wide reach, release the tenor F sharp early and let the room carry it.',
    'Pass straight from the B in the last bar of the prelude to the first B of the fugue. '
    'The old subject from Fischer and Bach enters in the soprano halfway through bar 11. '
    'Give its long notes the same breath when they return at 48.',
    'Play on two quiet stops of different colours. The left hand follows the right exactly, two bars later and an octave below. '
    'Let the right hand lift at 25. In the last bar the left hand lifts one beat before the pedal.'
]
HINTS=[
    'The two signatures in bars 17 and 33 are exact mirrors.',
    'The small crosses mark an optional bell on E. The bass belongs to the pedal.',
    'Keep the two manuals distinct as the answers draw closer.',
    'Two manuals and pedal. The left hand follows two bars later.'
]

def para(c,x,y,text,width=460,size=14.5,leading=17.7):
    line=''
    for word in text.split()+['']:
        if not word or pdfmetrics.stringWidth(line+' '+word,'Roman',size)>width:
            write(c,x,y,line,size)
            y-=leading
            line=''
        line=(line+' '+word).strip()
    return y

def page_heading(c,page,section,title):
    write(c,43,749,section,15,'Italic')
    write(c,W-43,750,title,11,'Roman',RED,1.3,1)
    rule(c,43,739,W-43,739)
    if page%2:
        write(c,43,27,BOOK,11.6,'Roman',INK,.55)
        write(c,W-43,26,str(page),14,'Roman',RED,0,1)
    else:
        write(c,W-43,27,BOOK,11.6,'Roman',INK,.55,1)
        write(c,43,26,str(page),14,'Roman',RED)

def contents(c,refs):
    page_heading(c,2,'Vespers','AT THE KEYBOARD')
    links=[]
    write(c,65,686,'For the player',33)
    swallow(c,512,690,.52,15)
    for i,(title,desc,notes) in enumerate(zip(HEADINGS,GENRES,NOTES)):
        y=628-i*123
        write(c,66,y,title,21)
        write(c,545,y+2,desc,14.2,'Italic',RED,0,1)
        write(c,48,y+3,str(refs[i]),13,'Roman',RED,0,1)
        links.append(fitz.Rect(35,H-y-22,548,H-y+64))
        bottom=para(c,67,y-23,notes,478)
        assert bottom>=y-102,(title,bottom)
    rule(c,67,163,545,163)
    write(c,66,137,'One E, two names',18.5,'Italic',RED)
    z=para(c,67,115,'In the retuned performance the prelude sinks by four syntonic commas. Hold the high E from bar 22. '
         'When the bass changes to B at 24, the same pitch serves as D sharp. On a fixed keyboard, '
         'step down to D sharp at 24 and hold it for the whole bar.',477,14.1,17.4)
    assert z>45
    return links

def jump(page,rect,folio,y=0):
    page.insert_link({'kind':fitz.LINK_GOTO,'from':rect,'page':folio-1,'to':fitz.Point(0,y)})

def assembly(books,dest,ids):
    combined=len(ids)>1
    front=2 if combined else 0
    refs=[front+1+sum(len(BREAKS[PIECES[j]]) for j in ids if j<i) for i in ids]
    dst=BytesIO()
    c=canvas.Canvas(dst,pagesize=(W,H),invariant=True)
    table=[]
    if combined:
        cover(c)
        c.showPage()
        links=contents(c,refs)
        c.showPage()
        table=[[1,'Vespers',1],[1,'For the player',2]]
    layout=[]
    for i,ref in zip(ids,refs):
        work=PIECES[i]
        book=books[work]
        table.append([1,HEADINGS[i],ref])
        idx=0
        first=1
        for j,pg in enumerate(BREAKS[work]):
            page_heading(c,ref+j,'Vespers' if not j else HEADINGS[i],GENRES[i].upper())
            if not j:
                write(c,43,696,HEADINGS[i],30)
                if i==3:
                    swallow(c,532,706,.52,18)
                start=113
            else:start=73
            bound=721 if (j==0 or work=='prelude') else 735
            rects=[crop(book[q]) for q in range(idx,idx+len(pg))]
            total=sum(r.height for r in rects)
            gap=(bound-start-total)/(len(pg)-1)
            if gap<9:
                # Use the same scale for every system on this page.
                shrink=(bound-start-9*(len(pg)-1))/total
                assert shrink>.93,(work,j,gap)
                gap=9
            else:shrink=1
            y=start
            for bar,rect in zip(pg,rects):
                table.append([2,f'Bars {first}–{bar}',ref+j,y-10])
                x=(W-W*shrink)/2
                layout.append((ref+j,book,idx,fitz.Rect(x,y,W-x,y+rect.height*shrink),fitz.Rect(0,rect.y0,W,rect.y1)))
                idx+=1
                first=bar+1
                y+=gap+rect.height*shrink
            if not j:
                write(c,W/2,50,HINTS[i],12.5,'Italic',RED,0,.5)
            elif work=='prelude':
                write(c,W/2,50,'On a fixed keyboard, move from E to D sharp at bar 24 and sustain it to the end.',12.5,'Italic',RED,0,.5)
            c.showPage()
    c.save()
    doc=fitz.open(stream=dst.getvalue(),filetype='pdf')
    for p,book,idx,rect,clip in layout:
        doc[p-1].show_pdf_page(rect,book,idx,clip=clip)
    if combined:
        jump(doc[0],doc[0].rect,2)
        for link,ref in zip(links,refs):jump(doc[1],link,ref)
        for k in range(2,len(doc)):jump(doc[k],fitz.Rect(35,19,577,57),2)
    doc.set_toc(table,collapse=1)
    title='Vespers' if combined else 'Vespers · '+HEADINGS[ids[0]]
    doc.set_metadata(dict(title=title,subject=BOOK,author='OpenAI Codex for Sam, after Sam and Claude',
                      creator='LilyPond / ReportLab',creationDate='',modDate=''))
    doc.save(dest,garbage=4,deflate=True)
    print(dest,len(doc),'page' if len(doc)==1 else 'pages')
    doc.close()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        fonts()
        plates_dir=OUT/'plates' if args.source else Path(tmp)
        plates_dir.mkdir(exist_ok=True,parents=True)
        books={}
        for i,work in enumerate(PIECES):
            song=json.loads((OUT/(work+'.json')).read_text())
            books[work]=plates(work,song,plates_dir)
            assembly(books,OUT/(NAMES[i]+'.pdf'),[i])
        assembly(books,OUT/'Vespers.pdf',list(range(4)))

if __name__=='__main__':
    main()
