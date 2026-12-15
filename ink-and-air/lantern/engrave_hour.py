"""Engrave the one-leaf encore after hour.py. Uses engrave.py's dependencies.

Run python engrave_hour.py [edition/hour.json] [The-Thirteenth-Hour.pdf].
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from io import BytesIO
from math import pi, cos, sin
from pathlib import Path

import fitz
from reportlab.pdfgen import canvas
import engrave as press

EDITION = Path(__file__).resolve().parent / 'edition'
PITCHES = 'c cis d dis e f fis g gis a ais b'.split()


def part(song, number):
    # Use score positions and nominal lengths, preserving the two ties in
    # the treble. The release of each bow is a detail of the performance.
    events = []
    for n in song['notes']:
        if n[9] == number:
            t, p = n[10], n[2]
            # Give the shared engraver one ensemble swell, p–mf–p.
            # Individual bow weights belong only to the recording.
            events.append(dict(t=t, p=p, d=n[12], spell=PITCHES[p % 12],
                               v=62 if 30 <= t < 36 else 49))
    events.sort(key=lambda e: e['t'])
    measures = press.bars({'events': events}, 13, 0)
    for i, sign in [(9, r'\<'), (11, r'\>'), (12, r'\fermata')]:
        notes = measures[i].split()
        notes[0] += sign
        measures[i] = ' '.join(notes)
    return measures


def source(song):
    if song['meter'] != 3 or song['end'] != 39:
        raise ValueError('Expected thirteen bars in 3/4')
    lines = [r'''\version "2.24.3"
#(set-global-staff-size 17.5)
\header { tagline = ##f }
\paper {
  #(set-paper-size "letter")
  print-page-number = ##f
  indent = 15\mm
  short-indent = 3\mm
  top-margin = 41\mm
  bottom-margin = 21\mm
  left-margin = 16\mm
  right-margin = 16\mm
  page-count = #1
  ragged-last = ##f
  ragged-last-bottom = ##f
  top-system-spacing = #'((basic-distance . 4) (minimum-distance . 3) (padding . 1))
  system-system-spacing = #'((basic-distance . 13) (minimum-distance . 9) (padding . 2) (stretchability . 18))
  last-bottom-spacing = #'((basic-distance . 5) (minimum-distance . 3) (padding . 1))
}
\score {
  \new StaffGroup <<
''']
    for i, clef in enumerate(('treble', 'alto', 'tenor', 'bass')):
        name = press.quoted(song['voices'][i])
        lines.append(r'\new Staff \with { instrumentName = \markup \small \italic ' + name + ' } {')
        lines.append(r'\clef ' + clef + r' \key d \major \time 3/4')
        if i == 0:
            lines.append(r'\tempo "Adagio" 4 = 54')
        for j, bar in enumerate(part(song, i)):
            if i == 0 and j in (4, 8):
                lines.append(r'\break')
            if i == 0 and j == 11:
                lines.append(r'\tempo \markup \small \italic "poco rit."')
            lines.append('  ' + bar + ' |')
        lines.append(r'\bar "|." }')
    lines.append(r'''  >>
  \layout {
    \context {
      \Score
      \override BarNumber.font-size = #-1
      \override BarNumber.padding = #1.3
      \override MetronomeMark.font-size = #0
      \override DynamicText.font-size = #-1
      \override Hairpin.height = #0.62
    }
  }
}''')
    return '\n'.join(lines)


def title_page(c, title):
    w = press.W
    press.pen(c, press.GOLD, .45)
    c.line(45, 682, w-45, 682)
    c.line(45, 53, w-45, 53)
    press.face(c, w/2, 725, title, 35, 'Roman', press.INK, -.4)
    press.face(c, w/2, 696, 'Chorale for four viols', 18, 'Italic', press.SEA)
    # A thirteenth hour has appeared on the dial.
    for x in (84, w-84):
        c.saveState()
        c.translate(x, 720)
        press.orb(c, 0, 0, 23)
        for j in range(13):
            a = j*2*pi/13
            s, k = sin(a), cos(a)
            c.line(24*s, 24*k, 27*s, 27*k)
            press.orb(c, 20*s, 20*k, .75, press.GOLD)
        press.star(c, 0, 27, 3.5)
        if x < w/2:
            press.face(c, 0, -4, 'XIII', 14, 'Roman', press.SEA, .7)
        else:
            c.rotate(13)
            c.scale(.097, .097)
            press.moth(c)
        c.restoreState()
    press.face(c, 45, 32, press.CYCLE, 12, 'Roman', press.INK, 1, 0)
    press.star(c, w/2, 36, 5)
    press.face(c, w-45, 32, 'OpenAI Codex for Sam', 12, 'Italic', press.INK, .2, 1)


def edition(song, output):
    press.fonts()
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(press.W, press.H), invariant=True)
    title_page(c, song['title'])
    c.save()
    binary = shutil.which('lilypond')
    if not binary:
        import lilypond
        binary = lilypond.executable()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'hour.ly'
        path.write_text(source(song), encoding='utf-8')
        subprocess.run([str(binary), '-dno-point-and-click', path.name], cwd=tmp, check=True)
        with fitz.open(stream=buf.getvalue(), filetype='pdf') as doc, fitz.open(path.with_suffix('.pdf')) as score:
            if len(score) != 1:
                raise ValueError('The chorale must fit on one leaf')
            page = doc[0]
            page.show_pdf_page(page.rect, score, 0)
            doc.set_metadata(dict(title=song['title'], subject='Chorale for four viols',
                                  author='OpenAI Codex for Sam', creator='LilyPond / ReportLab',
                                  creationDate='', modDate=''))
            output.parent.mkdir(exist_ok=True, parents=True)
            doc.save(output, garbage=4, deflate=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('song', nargs='?', type=Path, default=EDITION/'hour.json')
    parser.add_argument('output', nargs='?', type=Path, default=EDITION/'The-Thirteenth-Hour.pdf')
    args = parser.parse_args()
    edition(json.loads(args.song.read_text(encoding='utf-8')), args.output)
