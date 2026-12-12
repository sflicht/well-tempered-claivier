"""Open scores for The Book of Hours. Run after the score and performance builds.

python3 folios.py /path/to/edition --plates /path/to/working-directory
Outputs books/Hours-*.pdf, books/pages.json, and LilyPond sources in the working directory.
"""
from pathlib import Path
import argparse, io, json, math, re, sys, subprocess, shutil, copy
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from collections import Counter
from math import sin, cos, pi
import mido, fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from fontTools.ttLib import TTFont as Font

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tools'))
import render_music as rm

RED, INK, GOLD, IVORY = '#99331a', '#172e35', '#9e722c', '#fdfaf2'
CYCLE, BOOK = 'The Well-Tempered clAIvier', 'The Book of Hours'
NUMBERS = 'I II III IV V VI VII VIII'.split()
FORKS = [('Thorns','Orchard'), ('Roots','Leaves'), ('Storm','Moonlight')]

def route(code):
    return [pair[int(bit)] for pair,bit in zip(FORKS,code[-3:])]

LABELS = ['At first light', 'Before noon', 'The long afternoon', 'After dark',
          'The cabinet', 'The forking garden']
NAMES = {'UI':'Upper I','UII':'Upper II','B':'Bass','violin':'Violin',
         'Left-hand figure':'Figure', 'Left-hand ground':'Ground', 'Choral':'Chorale',
         'Bass: Big Ben':'Big Ben', 'Mezzo-soprano':'Mezzo', 'The father':'Father',
         'RH2':'RH inner','LH2':'LH inner'}
SPEEDS = {
    '03f':'Giga, allegro', '05f':'Maestoso', '05p':'Allegro',
    '06f':'Grave', '06p':'Adagio', '10p':'Adagio cantabile',
    '16p':'Fantasia, libero', '16f':'Grave', '18p':'Lento, sempre piano',
    '18f':'Vigilate', '21f':'Con spirito, alla posta', '23p':'Moderato',
    '24p':'Andante', '26f':'Tempo giusto',
}
W,H=612,792

def read(path):
    return json.loads(path.read_text())

def paper(code,parts):
    # A fold-out for the very large scores. Empty players yield the line
    # to the remaining voices. Names on every system retain the assignment.
    large=parts>8
    return ('a2' if large else 'letter', 17 if large else 16.5 if parts<4 else 16)

def opening(a):
    first = min(n[10] for n in a['notes'])
    t = max(0,round(2*first))
    u = min(t+6,len(a['clock'])-1)
    return round((u-t)*30/(a['clock'][u]-a['clock'][t]))

def tempo(m,a,code):
    h=SPEEDS.get(code,m.get('tempo_text','').split(' (')[0])
    h=h.replace(';',',').replace(':',',')
    q=opening(a)
    unit, beats={(12,8):('4.',1.5),(6,8):('4.',1.5),(2,2):('2',2),(3,2):('2',2)}.get(tuple(m['meter']),('4',1))
    return r'\tempo ' + (('"'+rm.escape_lily(h)+'" ') if h else '') + unit+' = '+str(round(q/beats))

def source(s,a,code,tmp):
    s=copy.deepcopy(s)
    v=s['voices']
    m=s['metadata']
    large=len(v)>8
    form,size=paper(code,len(v))
    poly=bool(m.get('score_layout',{}).get('staff_meters'))
    m.update(tempo_map=[],markers=[],bpm=opening(a))
    if code.startswith('garden'):
        # Leading tones into G and D where the manuscript leaves the
        # accidental to the editor. Explicit manuscript spellings win.
        m.setdefault('pitch_spellings',{'6':'fis','1':'cis'})
    m['score_layout']=dict(m.get('score_layout',{}),hide_empty_staves=large)
    # The first head of a thematic entrance is the one dab of colour on
    # the staves. Restrict this to explicitly named, actual attacks.
    for i,part in enumerate(v):
        nm=part.get('name','').split(' (')[0]
        nm=NAMES.get(nm,nm)
        if code=='18p':
            nm=['Song','Knocks','Tenor','Bass'][i]
        if code=='09p' and i==4:nm='Bell'
        if len(nm)>13 and part.get('abbr'):nm=part['abbr']
        if len(nm)>13:nm=nm.split(' ')[0]
        part['name']=nm
        if len(part.get('abbr',''))>6:part['abbr']=nm[:3]
        if not part.get('abbr'):part['abbr']=nm[:3].rstrip() + '.'
        if code=='24p':part['abbr']=['I','II','B'][i]
        if code=='09p' and i==4:part['abbr']='Bell'
        if code=='lantern':part['abbr']=['M. I','M. II','C. I','C. II'][i]
        if code=='16f' and i>=3:part['abbr']=['P. I','P. II'][i-3]
        if code=='17f' and i==4:part['abbr']='Fa.'
        # Distinguish both strands of a double stop, even at the unison.
        part.pop('share_staff',None)
        for e in part['events']:
            e.pop('label',None)
    assert len({p['abbr'] for p in v})==len(v),code
    for entry in s.get('subject_entries',[]):
        entry['label']='HEAD'
    rm.create_lilypond(s,tmp)
    text=tmp.read_text()
    group=text[text.index(r'\score {'):text.index(r'  \layout {')]
    group=re.sub(r'\\tempo .*',lambda _:tempo(s['metadata'],a,code),group)
    group=re.sub(r"(\S+)\^\\markup \{ \\tiny \\italic \"HEAD\" \}",
                 lambda x:r'\tweak color #(rgb-color .6 .2 .1) '+x[1],group)
    assert 'HEAD' not in group
    # One long triplet spans two pulses, with a single printed bracket.
    group=group.replace(r'\tuplet 3/2 4 { fis4 g2 }',r'\tuplet 3/2 2 { fis4 g2 }')
    # Preserve the changes of dance and the breaks in the recitative.
    # A separate timeline keeps the markings off tied notes.
    if code in ('06p','10p','17f','29f'):
        clock=a['clock']
        speeds=[round(30/(b-a)) for a,b in zip(clock,clock[1:])]
        start=0
        changes=[]
        for t in range(1,len(speeds)-4):
            if abs(speeds[t]-speeds[t-1])<=9:continue
            unit,rate=('4.',1.5) if m['meter']==[12,8] else ('4',1)
            word={('06p',24):'Allegro',('06p',72):'Recitativo',('06p',90):'Allegro',
                  ('06p',138):'Recitativo',('06p',156):'Allegro',('06p',162):'Adagio',
                  ('10p',68):'Presto'}.get((code,t/2))
            changes+=[rm.lily_skip(Fraction(t-start,2)),r'\tempo '+(('"'+word+'" ') if word else '')+unit+' = '+str(round(speeds[t]/rate))]
            start=t
        if changes:
            pos=group.index('\n',group.index(r'\new Staff \with'))
            end=group.index('\n    }',pos)
            group=group[:pos]+' << {'+group[pos:end]+' } { '+' '.join(changes)+' } >>'+group[end:]

    if code.startswith('garden'):
        # Five systems, always eight measures apiece. The same choices
        # can then be compared directly, at the same place on the page.
        names=iter([*route(code),'Three memories'])
        rows=group.splitlines()
        n=0
        for i,line in enumerate(rows):
            if line.endswith(' |'):
                n+=1
                rows[i]+=(r' \break \mark \markup \small \italic "'+next(names)+'"' if not n%8 else r' \noBreak')
                if n==32:break
        assert n==32
        group='\n'.join(rows)+'\n'
    group=group.replace('instrumentName = "',r'instrumentName = \markup \small \italic "')
    group=group.replace('shortInstrumentName = "',r'shortInstrumentName = \markup \small \italic "')
    # A full measure of silence is one rest, irrespective of the metre.
    n,d=m['meter']
    rests=rm.duration_parts(Fraction(4*n,d))
    pattern=' '.join('r'+x[1] for x in rests)
    if not poly:
        prefix='      '+pattern+' '
        group=group.replace(prefix+'|','      R1*'+str(n)+'/'+str(d)+' |')
        group=group.replace(prefix+r'\bar','      R1*'+str(n)+'/'+str(d)+r' \bar')
    meter=r'''
    \context { \Score \remove "Timing_translator" }
    \context { \Staff \consists "Timing_translator" }''' if poly else ''
    bar=r'\override BarNumber.color = #(rgb-color .6 .2 .1) \override BarNumber.break-visibility = ##(#f #f #t) \override BarNumber.font-size = #-1 \override BarNumber.padding = #1.1'
    if poly:
        group=group.replace(r'\new StaffGroup <<',r'<<')
        head=r'\new Staff \with {'
        group=group.replace(head,head+r' \consists "Bar_number_engraver" '+bar+' ',1)
        bar=r'\remove "Bar_number_engraver"'
        if code=='19f':
            # Four dances, four different metres. They meet at 12 quarters.
            rows=group.splitlines()
            count=st=0
            for i,line in enumerate(rows):
                if line.startswith(r'    \new Staff '):st+=1
                if line.endswith(' |') and st==1:
                    count+=1
                    if count in [*range(4,53,4),58]:rows[i]+=r' \break'
            group='\n'.join(rows)+'\n'
    head=r'''\version "2.24.3"
\language "nederlands"
#(set-global-staff-size '''+str(size)+r''')
\header { tagline = ##f }
\paper {
  #(set-paper-size "'''+form+r'''")
  top-margin = 7\mm
  bottom-margin = 7\mm
  left-margin = 13\mm
  right-margin = 13\mm
  print-page-number = ##f
  ragged-bottom = ##f
  ragged-last = ##f
  ragged-last-bottom = ##t
  system-system-spacing.basic-distance = #14
  system-system-spacing.padding = #3.4
}
'''
    hide=r'\RemoveEmptyStaves \override VerticalAxisGroup.remove-first = ##t ' if large else ''
    return head+group+r'''  \midi {'''+meter+r'''
  }
  \layout {
    indent = 20\mm
    short-indent = 9\mm
    \context { \Score '''+bar+r'''
        \override MetronomeMark.padding = #1.8
        \override MetronomeMark.font-size = #0
    }
    \context { \StaffGroup
        \override StaffGrouper.staff-staff-spacing.minimum-distance = #9
        \override StaffGrouper.staff-staff-spacing.padding = #1.65
    }
    \context { \Staff '''+hide+r'''
        \override Stem.thickness = #1.15
    }'''+meter+r'''
  }
}
'''

def readback(file,s):
    # LilyPond's own MIDI is an independent reading of every tied note.
    # It assigns a track per staff, even if MIDI channel numbers wrap.
    score=mido.MidiFile(file)
    ppq=score.ticks_per_beat
    lines=score.tracks[1:]
    assert len(lines)==len(s['voices']),(file,len(lines),len(s['voices']))
    count=0
    for i,(track,v) in enumerate(zip(lines,s['voices'])):
        t=0
        actual=Counter()
        held={}
        for msg in track:
            t+=msg.time
            if msg.type=='note_on' and msg.velocity:
                assert msg.note not in held
                held[msg.note]=t
            elif msg.type=='note_off' or msg.type=='note_on' and not msg.velocity:
                start=held.pop(msg.note)
                actual[start,t-start,msg.note]+=1
        assert not held
        expected=Counter((round(e['t']*ppq), round(e['d']*ppq),e['p'])for e in v['events'])
        assert actual==expected,(file,i,list(expected-actual)[:4],list(actual-expected)[:4])
        count+=sum(actual.values())
    return count

def lily():
    binary=shutil.which('lilypond')
    if not binary:
        import lilypond
        binary=lilypond.executable()
    return binary

def compile_one(root,plates,code):
    s=read(root/'scores'/(code+'.json'))
    a=read(root/'performances'/(code+'.json'))
    f=plates/(code+'.ly')
    txt=source(s,a,code,f.with_suffix('.scratch'))
    f.with_suffix('.scratch').unlink()
    if not f.exists() or txt!=f.read_text() or not all(f.with_suffix(x).exists() for x in ('.midi','.pdf','.ok')):
        f.with_suffix('.ok').unlink(missing_ok=True)
        f.write_text(txt)
        p=subprocess.run([lily(),'-dno-point-and-click', f.name],cwd=plates,
                         text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        f.with_suffix('.log').write_text(p.stdout)
        p.check_returncode()
        f.with_suffix('.ok').touch()
    count=readback(f.with_suffix('.midi'),s)
    warnings=[z for z in f.with_suffix('.log').read_text().splitlines()
              if ('warning:' in z or 'error:' in z) and not ('MIDI channel wrapped' in z or 'remapping modulo 16' in z)]
    assert not warnings,(code,warnings[0][:160])
    print(code,count,'attacks checked',flush=True)
    return count

def build(root,plates,codes):
    plates.mkdir(exist_ok=True,parents=True)
    errors=[]
    total=0
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs={k:pool.submit(compile_one,root,plates,k)for k in codes}
        for k,f in jobs.items():
            try:total+=f.result()
            except Exception as e:
                print('ERROR',k,repr(e),flush=True)
                errors.append(k)
    if errors:raise RuntimeError(errors)
    print(total,'written attacks in',len(codes),'movements')


def measures(s):
    m=s['metadata']
    n,d=m['meter']
    length=Fraction(4*n,d)
    end=math.ceil(rm.score_duration(s)/length)*length
    plan=rm.staff_meter_plan(m,s['voices'],0,end)
    return plan[0] if plan else [i*length for i in range(int(end/length))]

def systems(doc,s,code):
    """Obtain each system's real upper and lower boundaries on the plate.

    Page numbers depend on line breaks and on which empty staves go away.
    Use the rubric at each line break to identify the notated downbeat,
    then the unprinted space before that rubric to locate the staff group.
    """
    import numpy as np
    starts=measures(s)
    result=[]
    for index,page in enumerate(doc):
        pic=page.get_pixmap(colorspace=fitz.csGRAY)
        im=np.frombuffer(pic.samples,dtype=np.uint8).reshape(pic.height,pic.width)
        ink=np.flatnonzero(im.min(axis=1)<245)
        assert ink.size and ink[0]>2 and ink[-1]<pic.height-2, (code,index)
        x=np.flatnonzero(im.min(axis=0)<245)
        assert x[0]>6 and x[-1]<pic.width-6,(code,index,x[0],x[-1])
        labels=sorted((round(z['bbox'][1]),int(z['text']))for b in page.get_text('dict')['blocks']
                      for line in b['lines']for z in line['spans']if z['color']==0x99331a
                      and z['text'].isdigit() and z['font'].endswith('Roman'))
        if index==0:labels.insert(0,(int(ink[0]),1))
        assert labels and labels[0][0]<100,(code,index,labels)
        spaces=[(int(lo),int(hi))for lo,hi in zip(ink,ink[1:])if hi-lo>=4]
        # Most bar numbers sit just above the staff. A high note or an
        # octave indication can rise before them by a few points.
        cuts=[(-1,int(ink[0]))]
        for y,bar in labels[1:]:
            options=[gap for gap in spaces if -3<=y-gap[1]<45]
            assert options, (code,index,bar,y,spaces)
            cuts.append(min(options,key=lambda k:abs(y-k[1])-.15*min(k[1]-k[0],32)))
        cuts.append((int(ink[-1]),pic.height))
        for row,(_,bar) in enumerate(labels):
            top,bottom=cuts[row][1]-1,cuts[row+1][0]+2
            assert bottom>top+16,(code,index,bar,cuts)
            rect=fitz.Rect(0,top,page.rect.width,bottom)
            q=float(starts[bar-1])
            assert not result or q>result[-1][2],(code,index,labels)
            result.append((index,rect,q))
    return result

def distribution(rows,width,height):
    # Choose page turns after seeing the actual ink. Limit changes of size
    # and discourage both a last lonely system and an overfull first page.
    from functools import lru_cache
    r=width/W
    @lru_cache(None)
    def best(i):
        if i==len(rows):return 0,[]
        avail=height-r*(152 if i==0 else 117)
        possible=[]
        total=0
        for j in range(i,len(rows)):
            total+=rows[j][1].height
            gap=r*13*(j-i)
            scale=min(1.,(avail-gap)/total)
            if scale<.91:break
            tail=best(j+1)
            if not tail:continue
            blank=max(0,avail-total-gap)
            cost=1.45+3.7*(blank/avail)**2+46*(1-scale)**2
            if i==j and len(rows)>1:cost+=.5
            possible.append((cost+tail[0],[(i,j+1,scale)]+tail[1]))
        return min(possible) if possible else None
    return best(0)[1]


def fonts():
    for key in ('Roman','Italic'):
        f=Font(HERE.parent/'type'/(key+'.woff'))
        f.flavor=None
        stream=io.BytesIO()
        f.save(stream)
        stream.seek(0)
        pdfmetrics.registerFont(TTFont(key,stream))

def clean(s):
    return s.replace('♯',' sharp').replace('♭',' flat').replace('♮',' natural').replace('→',' to ').replace('⅓','1/3')

def write(c,x,y,s,size=12,kind='Roman',ink=INK,spacing=0,anchor=0,limit=None):
    s=clean(s)
    length=pdfmetrics.stringWidth(s,kind,size)+spacing*(len(s)-1)
    if limit and length>limit:
        size*=.99*(limit-spacing*(len(s)-1))/(length-spacing*(len(s)-1))
        length=pdfmetrics.stringWidth(s,kind,size)+spacing*(len(s)-1)
    assert x-length*anchor>3 and x+length*(1-anchor)<W-3,(s,size,x,length)
    t=c.beginText(x-length*anchor,H-y)
    t.setFillColor(HexColor(ink))
    t.setFont(kind,size)
    t.setCharSpace(spacing)
    t.textOut(s)
    c.drawText(t)

def rule(c,x,y,x1,y1,ink=GOLD,width=.45):
    c.setStrokeColor(HexColor(ink))
    c.setLineWidth(width)
    c.line(x,H-y,x1,H-y1)

def wrap(c,x,y,s,w,size=13,lead=15,kind='Roman',ink=INK,lines=3):
    s=clean(s)
    while True:
        out=[]
        row=''
        for word in s.split():
            if row and pdfmetrics.stringWidth(row+' '+word,kind,size)>w:
                out.append(row)
                row=''
            row=(row+' '+word).strip()
        out.append(row)
        if len(out)<=lines:break
        size-=.3
        assert size>=9,(s,w,lines)
    # Balance the two lines of each listening note. A short overhang
    # makes a poor resting point for the eye on a page of short texts.
    if len(out)==2 and lines==2:
        words=s.split()
        options=[]
        for i in range(1,len(words)):
            a,b=' '.join(words[:i]),' '.join(words[i:])
            wa,wb=(pdfmetrics.stringWidth(r,kind,size) for r in (a,b))
            if max(wa,wb)<=w:
                options.append((abs(wa-1.22*wb)-(51 if a.endswith('.') else 0),[a,b]))
        if options:out=min(options)[1]
    for row in out:
        write(c,x,y,row,size,kind,ink,limit=w)
        y+=lead
    return y

def print_landscape(c,volume):
    """Six impressions from the same plate. The sun crosses the leaves."""
    import random
    seed=random.Random(1785)
    c.saveState()
    c.translate(W/2,H-410)
    def line(x,y,X,Y,ink=INK,w=.47):
        c.setLineWidth(w)
        c.setStrokeColor(HexColor(ink))
        c.line(x,y,X,Y)
    def poly(pts,color=INK,fill=1,width=.3):
        c.setLineWidth(width)
        c.setFillColor(HexColor(color))
        c.setStrokeColor(HexColor(color))
        p=c.beginPath()
        for i,xy in enumerate(pts):(p.lineTo if i else p.moveTo)(*xy)
        if fill:p.close()
        c.drawPath(p,fill=fill,stroke=not fill)
    def dot(x,y,r,ink=INK):
        c.setFillColor(HexColor(ink))
        c.circle(x,y,r,fill=1,stroke=0)
    def oval(x,y,r,s,ink,w):
        c.setLineWidth(w)
        c.setStrokeColor(HexColor(ink))
        c.ellipse(x-r,y-s,x+r,y+s)
    for rx,ry,col,w in [(189,116,INK,.74),(186.5,113.5,GOLD,.48),(181,108,INK,.65)]:
        oval(0,0,rx,ry,col,w)
    for i in range(144):
        a=i*pi/72
        long=i%6==0
        line((181 if long else 182)*cos(a),(108 if long else 109)*sin(a),186.5*cos(a),113.5*sin(a),GOLD if not long else RED,.24 if not long else .82)
    p=c.beginPath()
    p.ellipse(-181,-108,362,216)
    c.clipPath(p,stroke=0)
    sx,sy=[(-96,14),(-12,70),(87,42),(72,61),(-56,42),(4,58)][volume]
    if volume in (3,4):
        for i in range(55):
            x,y=seed.uniform(-160,160),seed.uniform(-2,102)
            if math.hypot(x-sx,y-sy)>24:
                dot(x,y,seed.uniform(.3,1.12),GOLD)
                if i%11==0:line(x,y-3,x,y+3,RED,.34)
        dot(sx,sy,17,INK)
        dot(sx+(7 if volume==3 else -7),sy+3,16,IVORY)
    else:
        for i in range(115):
            a=i*2*pi/115
            length=seed.uniform(26,121)
            line(sx+19*cos(a),sy+19*sin(a),sx+length*cos(a),sy+length*sin(a),GOLD,.24)
        dot(sx,sy,15,RED)
        dot(sx,sy,12.8,IVORY)
        dot(sx,sy,11.4,GOLD)
    for layer in range(3):
        def mount(x):return 7-9*layer+7*sin(x/24+layer)+11*cos(x/44-2*layer)+2*sin(x/8+layer)
        pts=[(x,mount(x))for x in range(-185,186)]
        poly(pts+[(185,-36),(-185,-36)],IVORY)
        poly(pts,INK,0,.44)
        for x,y in pts[::2]:
            line(x,y,x+7,y-18-layer*2,INK,.16+layer*.07)
    # A steeple and the quays across the water.
    for x in range(-126,131,5):
        y=-24+3*sin(x/14)+seed.uniform(0,4)
        poly([(x-5,-33),(x-5,y),(x-2,y+4),(x+1,y),(x+1,-33)])
        dot(x-2,y-2,.9,IVORY)
    x=-34
    poly([(x-9,-29),(x-9,2),(x-12,2),(x-7,10),(x,35),(x+6,10),
          (x+10,2),(x+7,2),(x+7,-5),(x+25,-5),(x+34,-15),(x+34,-29)])
    line(x,33,x,43,INK,.95)
    line(x-3,40,x+3,40,INK,.9)
    dot(x-1,-5,3.4,IVORY)
    line(x-1,-5,x-1,-2,RED,.5)
    line(x-1,-5,x+1,-6,RED,.5)
    for j in range(6):
        line(x-10+6*j,-16,x-10+6*j,-23,IVORY,.88)
    poly([(-182,-29),(182,-29),(182,-114),(-182,-114)],IVORY)
    line(-182,-29,182,-29,INK,.74)
    for j in range(58):
        y=-30-j*1.4
        x=-185
        while x<185:
            xx=x+seed.uniform(1,29)
            if abs((x+xx)/2-sx)>seed.uniform(5,26):
                line(x,y,xx,y+seed.random()*.45,INK,seed.uniform(.18,.43))
            else:line(x,y,xx,y,GOLD,.23)
            x=xx+seed.uniform(.4,12)
    for j in range(35):
        y=-31-1.28*j
        x=-34+seed.uniform(-5,5)
        r=(16 if j<10 else 8 if j<20 else 3)*seed.random()
        line(x-r,y,x+r,y,INK,.7)
    for sign in (-1,1):
        for j in range(30):
            x=sign*(93+3*j)
            y=-49-13*sin(j/10)
            r=(j**1.28)*1.38+seed.uniform(0,15)
            line(x,y,x+2,y+r,INK,1)
            for k in range(round(r*.7)):
                z=seed.uniform(.1,1)
                spread=((1-z)*.19+.02)*r
                xx=x+seed.uniform(-spread,spread)
                line(x,y+z*r,xx,y+z*r-seed.uniform(0,6),INK,1.4)
    # Two swallows, the lower bird two strokes behind.
    bx=[56,96,-104,-40,76,98][volume]
    for dx,dy,k in [(0,0,1),(-23,-12,.63)]:
        c.saveState()
        c.translate(bx+dx,37+dy)
        c.rotate(11 if not dx else -15)
        c.scale(k,k)
        poly([(-14,7),(-6,5),(0,1),(6,6),(12,6),(7,4),(1,0),(-3,-4),(-1,-1),(-4,-2),(-7,3)])
        c.restoreState()
    c.restoreState()

def cover(c,k):
    c.setFillColor(HexColor(IVORY))
    c.rect(0,0,W,H,fill=1,stroke=0)
    write(c,W/2,81,CYCLE,16,'Roman',INK,1.7,.5)
    write(c,W/2,162,BOOK,58,'Roman',INK,-.8,.5)
    write(c,W/2,204,'Volume '+NUMBERS[k]+'   ·   '+LABELS[k],22,'Italic',RED,0,.5)
    print_landscape(c,k)
    write(c,W/2,616,'OPEN SCORE',12,'Roman',RED,2.6,.5)
    rule(c,263,640,349,640)
    write(c,W/2,685,'OpenAI Codex for Sam',18,'Italic',INK,0,.5)
    write(c,W/2,713,'After J. S. Bach and the cycle by Sam and Claude',13,'Roman',INK,.42,.5)

def running(c,volume,page,top,category):
    write(c,39,38,top,15.2,'Italic',limit=290)
    write(c,W-39,37,clean(category).upper(),10.3,'Roman',RED,1.08,1,235)
    rule(c,39,49,W-39,49)
    write(c,39,765,BOOK+'    ·    '+NUMBERS[volume],11.8,'Roman',INK,.6)
    write(c,W-39,765,str(page),14,'Roman',RED,0,1)

def contents(c,volume,pieces,refs,next_page):
    running(c,volume,2,CYCLE,'Contents')
    write(c,49,99,LABELS[volume],32)
    write(c,W-50,99,'Volume '+NUMBERS[volume],16,'Italic',RED,0,1)
    step=min(53,460/len(pieces))
    links=[]
    for i,(info,page) in enumerate(zip(pieces,refs)):
        y=142+step*i
        text=info['label']
        write(c,51,y,text,15.5,'Italic',INK,limit=134)
        write(c,197,y,info['title'],16.2,limit=215)
        write(c,425,y,info['key'],13.4,'Roman',RED,limit=101)
        write(c,559,y,str(page),14.4,'Roman',RED,0,1)
        links.append(fitz.Rect(38,y-20,575,y+10))
        if volume<4 and i%2==1 and i<len(pieces)-1:
            rule(c,51,y+13,559,y+13,GOLD,.24)
    rule(c,51,608,559,608)
    titles=['Reading the voices']*3+['Four dances','The large ensembles','Eight ways through']
    comments=[
        'The first prelude gives each of its four strands a staff of its own. The fugue keeps just two. Here and throughout the book, take the opening metronome mark as an invitation to find a pace you can sing.',
        'In Prelude IX the bell holds its pitch as the tuning falls by four syntonic commas. The high E in bar 22 becomes D sharp when the bass moves to B. On a fixed keyboard, play D sharp in place of the tied E in bar 24.',
        'Place Preludes XIII and XIV side by side. In XIII the first leap of the upper voice covers a minor sixth. Lower the first note by a semitone. The leap grows to a major sixth, and the song in a major key has turned to minor.',
        'In Fugue XIX count a dotted quarter for the gigue against a quarter elsewhere. Four bars of the sarabande bring all four bar lines together. The bar numbers follow the sarabande.',
        'The five choirs in Five Windows occupy a larger sheet. Silent players drop out of the system. Each name at the left tells you which choir has come back and which voice carries the line.',
        'Three choices, eight paths. Each turn lasts eight bars. The last eight bars remember all three choices. The red words on the first leaf of each path show the way you came. Choose a different word to hear the change in your head.',
    ]
    desc=comments[volume]
    if volume==3:desc+=' Silent staves drop away in large ensembles.'
    write(c,51,639,titles[volume],18,'Italic',RED)
    wrap(c,51,665,'A red notehead marks a thematic entry. '+desc,504,14.2,17.5,lines=4)
    if volume<5:
        write(c,51,738,'Listening notes    ·    '+str(next_page),14.3,'Italic',RED)
        write(c,561,738,'The running head returns to the contents.',13,'Italic',anchor=1)
        links.append(fitz.Rect(41,715,205,748))
    else:
        write(c,51,738,'On the last leaf, choose a word at the foot of the page to compare endings.',13,'Italic')
    return links

def jump(page,rect,dest,top=0):
    page.insert_link({'kind':fitz.LINK_GOTO,'from':rect,'page':dest-1,'to':fitz.Point(0,top)})


def guide(c,k,page,pieces,result,root,side):
    """Short cues directed to the reader's place in the music."""
    import bisect
    running(c,k,page,LABELS[k],'Listening notes')
    write(c,51,100,'Where to listen',31)
    write(c,560,99,'I' if not side else 'II',18,'Italic',RED,0,1)
    rows=[]
    for i,info in enumerate(pieces):
        code=info['code']
        s=read(root/'scores'/(code+'.json'))
        top_bars=measures(s)
        beat=info['cue']
        bar=bisect.bisect_right(top_bars,beat)
        assert bar>0 and beat<=rm.score_duration(s),(code,beat)
        _,destination,top,_=max(x for x in result[code]['systems'] if x[0]<=beat)
        y=159+i*575/len(pieces)
        write(c,52,y,info['title'],18.3,limit=294)
        write(c,564,y,'Bar '+str(bar)+'    ·    Page '+str(destination),14.5,'Italic',RED,0,1)
        wrap(c,52,y+24,info['text'],490,14.5,17,lines=2)
        rule(c,52,y-25,563,y-25,width=.28)
        rows.append((page,fitz.Rect(39,y-22,573,y+50),destination,top))
    write(c,51,733,'Each note opens the passage it describes. The running head returns to the contents.',13,'Italic',limit=510)
    return rows

def switches(c,page,code,refs,j,info):
    """Switch any one choice and keep the reader on the same leaf."""
    actions=[]
    if j==0:
        rule(c,64,541,548,541,width=.35)
        write(c,306,576,'At the three forks',21,'Italic',INK,anchor=.5)
        for ix in range(3):
            x=138+168*ix
            write(c,x,608,'BAR '+str(9+8*ix),10.6,'Roman',RED,1.6,.5)
            for option,word in enumerate(FORKS[ix]):
                alt=code[:6+ix]+str(option)+code[7+ix:]
                y=636+22*option
                is_current=alt==code
                write(c,x,y,word,16,'Italic' if is_current else 'Roman',RED if is_current else INK,anchor=.5)
                if not is_current and alt in refs:
                    actions.append((page,fitz.Rect(x-66,y-16,x+66,y+4),refs[alt]+j,0.))
        write(c,306,706,info['text'],14,'Italic',INK,anchor=.5,limit=518)
    else:
        write(c,211,765,'Try',13,'Italic',INK,anchor=1)
        for ix in range(3):
            x=256+83*ix
            swap=str(1-int(code[6+ix]))
            alt=code[:6+ix]+swap+code[7+ix:]
            write(c,x,765,FORKS[ix][int(swap)],13.3,'Italic',RED,anchor=.5)
            if alt in refs:
                actions.append((page,fitz.Rect(x-39,747,x+39,775),refs[alt]+j,0.))
            if ix<2:write(c,x+41.5,765,'·',13,'Roman',INK,anchor=.5)
    return actions


def verify_print(check,layout,actions,refs):
    """Compare the printed music to the original plates, system by system."""
    import numpy as np
    actual={}
    for page in check:
        names=page.get_links()
        actual[page.number+1]=Counter(ln['page']+1 for ln in names)
        im=page.get_pixmap(colorspace=fitz.csGRAY)
        pic=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width)
        assert pic.min()<130 and '\ufffd' not in page.get_text(),page.number+1
        assert min(pic[:3].min(),pic[-3:].min(),pic[:,:3].min(),pic[:,-3:].min())>=230,page.number+1
    expected={p+1:Counter(refs if p==1 else [2]) for p in range(len(check))}
    for p,_,dest,_ in actions:expected[p][dest]+=1
    assert actual==expected
    def weight(page,clip,scale):
        im=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY,clip=clip)
        pic=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width)
        fringe=pic.min(axis=1)<245
        assert any(fringe[:6]) and any(fringe[-6:]),(page.number+1,clip)
        extent=np.flatnonzero(pic.min(axis=0)<245)
        assert extent[-1]-extent[0]>.72*im.width,(page.number+1,clip)
        return (255-pic).sum()
    for p,doc,idx,target,origin in layout:
        ratio=weight(check[p-1],target,1.5)/weight(doc[idx],origin,1.5*target.width/origin.width)
        assert .93<=ratio<=1.07,(doc.name,p,origin,target,ratio)


def volume(root,plates,out,k,pieces):
    filename='Hours-'+NUMBERS[k]+'.pdf'
    blocks={}
    refs=[]
    p=3
    for info in pieces:
        code=info['code']
        song=read(root/'scores'/(code+'.json'))
        doc=fitz.open(plates/(code+'.pdf'))
        w,h=doc[0].rect.width,doc[0].rect.height
        rows=systems(doc,song,code)
        if k==5:
            assert [q for _,_,q in rows]==[0,24,48,72,96],code
            pages=[(0,2,1.),(2,5,1.)]
        else:
            pages=distribution(rows,w,h)
        blocks[code]=(doc,rows,pages,w,h)
        refs.append(p)
        p+=len(pages)
    dst=io.BytesIO()
    c=canvas.Canvas(dst,pagesize=(W,H),invariant=True)
    cover(c,k)
    c.showPage()
    links=contents(c,k,pieces,refs,p)
    destinations=refs+([p] if k<5 else [])
    actions=[]
    starts={info['code']:first for info,first in zip(pieces,refs)}
    half=(len(pieces)+1)//2
    c.showPage()
    outline=[[1,BOOK,1],[1,LABELS[k],2]]
    layout=[]
    result={}
    for info,first in zip(pieces,refs):
        code=info['code']
        title=info['title']
        label=info['label']+'   ·   '+info['key']
        doc,rows,pages,w,h=blocks[code]
        result[code]=entry=dict(file='books/'+filename,pages=[],systems=[])
        outline.append([1,info['label']+' · '+title,first])
        for j,(lo,hi,scale) in enumerate(pages):
            page=first+j
            c.setPageSize((w,h))
            c.saveState()
            c.scale(w/W,h/H)
            running(c,k,page,LABELS[k] if not j else title,label)
            if not j:
                write(c,39,86,title,29,limit=526)
            if k==5:
                actions.extend(switches(c,page,code,starts,j,info))
            else:
                write(c,306,765,'Listening notes',12.8,'Italic',RED,anchor=.5)
                actions.append((page,fitz.Rect(w*220/W,h*749/H,w*392/W,h*778/H),p+int(first>=refs[half]) if half<len(refs) else p,0))
            c.restoreState()
            r=w/W
            y=r*(100 if not j else 65)
            total=sum(row[1].height for row in rows[lo:hi])*scale
            room=h-r*52-y-total
            gap=min(55*r,room/max(1,hi-lo-1))
            y+=max(0,min(30*r,(room-gap*(hi-lo-1))*.28))
            if k==5:y=115 if not j else 84
            entry['pages'].append([rows[lo][2],page])
            for i,(source,rect,q) in enumerate(rows[lo:hi]):
                x=w*(1-scale)/2
                target=fitz.Rect(x,y,w-x,y+scale*rect.height)
                assert target.y1<=h-48*r,(code,page,target.y1,h,r)
                layout.append((page,doc,source,target,rect))
                entry['systems'].append([q,page,round(target.y0/h,6),round(target.y1/h,6)])
                y+=scale*rect.height+gap
            c.showPage()
    if k<5:
        c.setPageSize((W,H))
        for side,group in enumerate((pieces[:half],pieces[half:])):
            if not group:continue
            outline.append([1,'Listening notes '+NUMBERS[side],p])
            actions.extend(guide(c,k,p,group,result,root,side))
            c.showPage()
            p+=1
    c.save()
    merged=fitz.open(stream=dst.getvalue(),filetype='pdf')
    for page,doc,idx,target,rect in layout:
        merged[page-1].show_pdf_page(target,doc,idx,clip=rect)
    jump(merged[0],merged[0].rect,2)
    for ln,dest in zip(links,destinations):jump(merged[1],ln,dest)
    for page,box,dest,top in actions:
        jump(merged[page-1],box,dest,max(0,merged[dest-1].rect.height*top-15))
    for i in range(2,len(merged)):
        pg=merged[i]
        jump(pg,fitz.Rect(0,8,pg.rect.width,pg.rect.height*52/H),2)
    merged.set_toc(outline)
    merged.set_metadata(dict(title=BOOK+' · '+NUMBERS[k]+' · '+LABELS[k],
                             author='OpenAI Codex for Sam, after Sam and Claude',
                             subject=CYCLE, creator='LilyPond / ReportLab'))
    merged.save(out/filename,garbage=4,deflate=True)
    merged.close()
    with fitz.open(out/filename) as check:
        assert len(check)==p-1 and len(check[1].get_links())==len(links)
        assert [x['page']+1 for x in check[1].get_links()]==destinations
        verify_print(check,layout,actions,destinations)
    for doc,*_ in blocks.values():doc.close()
    print(filename,p-1,'pages',len(layout),'systems checked',flush=True)
    return result

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('root',type=Path)
    arg.add_argument('--output',type=Path)
    arg.add_argument('--plates',type=Path)
    arg.add_argument('--volumes',type=int,nargs='+',default=range(1,7))
    args=arg.parse_args()
    root=args.root.resolve()
    plates=(args.plates or root/'plates').resolve()
    out=(args.output or root/'books').resolve()
    out.mkdir(parents=True,exist_ok=True)
    info=read(root/'index.json')
    cycle=['eight' if i==8 and p=='f' else f'{i:02}{p}'for i in range(1,25)for p in 'pf']
    groups=[[]for _ in range(6)]
    for row in info:
        code=row['code']
        k=cycle.index(code)//12 if code in cycle else 5 if code.startswith('garden') else 4
        if code.startswith('garden'):
            row=dict(row,label='Path '+NUMBERS[int(code[-3:],2)],title=' · '.join(route(code)))
        if k+1 in args.volumes:groups[k].append(row)
    build(root,plates,[x['code'] for g in groups for x in g])
    fonts()
    manifest={}
    for k,g in enumerate(groups):
        if g:manifest.update(volume(root,plates,out,k,g))
    (out/'pages.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':main()
