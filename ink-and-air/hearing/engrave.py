"""Open score for The Third Hearing.

Build after the performance. The twelve-quarter unit in the individual scores
is kept intact on the five staves. The marginal bar numbers take the reader
from a line in either score to the same line in the other reading.
"""

from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import fitz
import mido
import numpy as np
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "hours"), str(HERE.parent / "cantabile/code")]
import folios
from folios import rm
import notation

CYCLE = "The Well-Tempered clAIvier"
BOOK = "The Third Hearing"
BY = "OpenAI Codex for Sam"
MOVEMENTS = "pft"
NAMES = {"p": "Prelude", "f": "Fugue", "t": "The Third Hearing"}
METERS = {"p": [(3, 2)] * 2, "f": [(4, 4)] * 3, "t": [(3, 2)] + [(4, 4)] * 3 + [(3, 2)]}
PARTS = {
    "p": ["Canto", "Basso"],
    "f": ["Canto", "Alto", "Basso"],
    "t": ["Prelude I", "Fugue I", "Fugue II", "Fugue III", "Prelude II"],
}
CLEFS = {
    "p": ["treble", "bass"],
    "f": ["treble", "treble", "bass"],
    "t": ["treble", "treble", "treble", "bass", "bass"],
}
LINES = {"p": 6, "f": 4, "t": 2}
SIZE = {"p": 17, "f": 16.5, "t": 17}
INK, RUST, FAWN, SECONDARY = "#26211C", "#983A26", "#B99974", "#62574B"
W, H = folios.W, folios.H


def prepare(k, data):
    names = PARTS[k]
    spell = {(int(i), q): name for q, i, name in data.get("spells", [])}
    heads = {(int(i), q) for q, i, label in data["entries"]}
    staves = []
    assert len(names) == len(data["voices"])
    for i, (name, notes) in enumerate(zip(names, data["voices"])):
        events = []
        for q, d, p in notes:
            assert q >= 0 and d > 0 and q + d <= 144 and p == int(p)
            assert 8 * q == int(8 * q) and 8 * d == int(8 * d), (q, d)
            event = dict(t=q, d=d, p=int(p))
            if (i, q) in spell:
                event["spell"] = spell.pop((i, q))
            if (i, q) in heads:
                event["head"] = True
                heads.remove((i, q))
            events.append(event)
        staves.append(dict(name=name, abbr=name, clef=CLEFS[k][i], events=events))
    assert not spell and not heads, (k, spell, heads)
    metadata = dict(
        title=BOOK + " · " + CYCLE,
        subtitle=data["title"],
        composer=BY,
        key="C",
        mode="major",
        pitch_spellings={"10": "bes"},
        meter=METERS[k][0],
        tempo_text="",
        bpm=round(data["bpm"]),
    )
    if k == "t":
        metadata["score_layout"] = dict(
            staff_meters={name: [[0, *meter]] for name, meter in zip(names, METERS[k])}
        )
    score = dict(metadata=metadata, voices=staves)
    assert rm.score_duration(score) == 144
    perf = dict(
        p=k,
        voices=names,
        title=data["title"],
        notes=data["performance"],
        seconds=data["seconds"],
        clock=data["clock"],
        pedal=data.get("pedal", []),
        cues=sorted((q, label) for q, _, label in data["entries"]),
    )
    assert len(perf["clock"]) == 289 and perf["clock"][0] == 0
    assert all(y > x for x, y in zip(perf["clock"], perf["clock"][1:]))
    written = Counter(
        (i, e["t"], e["d"], e["p"]) for i, staff in enumerate(staves) for e in staff["events"]
    )
    assert written == Counter((n[9], n[10], n[12], n[2]) for n in perf["notes"])
    return score, perf


def musicxml(score, perf, xml, meters):
    """The same quarter has the same length in both metres."""
    rm.create_musicxml(score, xml)
    doc = ET.parse(xml)
    notation.mark_score(doc, perf, False)
    doc.find("work/work-title").text = score["metadata"]["title"]
    doc.find("movement-title").text = score["metadata"]["subtitle"]
    for staff, voice, (num, den) in zip(doc.findall("part"), score["voices"], meters, strict=True):
        div = int(staff.findtext(".//divisions"))
        assert (int(staff.findtext(".//beats")), int(staff.findtext(".//beat-type"))) == (num, den)
        pos = 0
        heads = {e["t"] for e in voice["events"] if e.get("head")}
        for bar in staff.findall("measure"):
            start = pos
            if len(set(meters)) > 1:
                assert (bar.get("non-controlling") == "yes") == bool(start % (12 * div))
            else:
                assert bar.get("non-controlling") is None
            for note in bar.findall("note"):
                if pos / div in heads:
                    note.set("color", RUST)
                    heads.remove(pos / div)
                pos += int(note.findtext("duration"))
            assert pos - start == 4 * div * num / den
        assert not heads and pos == 144 * div
    doc.write(xml, encoding="utf-8", xml_declaration=True)
    return notation.verify_xml(xml, perf)


def exchange(k, score, perf, stem):
    signatures = musicxml(score, perf, stem.with_suffix(".musicxml"), METERS[k])
    if k == "t":
        # Some editors synchronise by measure number even when MusicXML
        # marks a bar non-controlling. Supply the same notes tied across
        # common barlines, and check the result against the same performance.
        meta = dict(
            score["metadata"], meter=(4, 4), subtitle=perf["title"] + " · Aligned bars for editing"
        )
        del meta["score_layout"]
        aligned = stem.with_name(stem.name + "-Aligned").with_suffix(".musicxml")
        musicxml(dict(score, metadata=meta), perf, aligned, [(4, 4)] * 5)
    midi = stem.with_suffix(".mid")
    notation.write_midi(midi, perf, signatures)
    parsed = mido.MidiFile(midi, charset="utf8")
    parsed.tracks[0].name = perf["title"] + " · " + (CYCLE if perf["title"] == BOOK else BOOK)
    parsed.save(midi)
    notation.verify_midi(midi, perf)


def values(start, stop, width, rest):
    """Break a syncopation at a pulse when a single value obscures a strong beat."""
    length = stop - start
    if start % width == 0 and length == width:
        yield ("1." if width == 6 else "1"), stop
        return
    for d, symbol in [
        (4, "1"),
        (3, "2."),
        (2, "2"),
        (1.5, "4."),
        (1, "4"),
        (0.75, "8."),
        (0.5, "8"),
        (0.375, "16."),
        (0.25, "16"),
        (0.125, "32"),
    ]:
        if length < d:
            continue
        if d >= 2 and start % 2:
            continue
        if d >= 1 and start % 1 and (d > 1 or start % 0.5 or rest):
            continue
        if width == 4 and d == 1.5 and start % 4 == 1:
            continue
        if d == 3 and (rest or width == 6 and start % 6):
            continue
        if d == 0.75 and start % 1 or d == 0.375 and start % 0.5:
            continue
        if d == 0.5 and start % 0.5 and (rest or start % 0.25 or start % 1 == 0.75):
            continue
        if d == 0.25 and start % 0.25:
            continue
        yield symbol, start + d
        if start + d < stop:
            yield from values(start + d, stop, width, rest)
        return
    raise ValueError((start, stop))


def bars(voice, meta, meter):
    num, den = meter
    width = 4 * num // den
    by_bar = [[] for _ in range(144 // width)]
    cursor = 0
    for e in voice["events"] + [dict(t=144, d=0)]:
        start = e["t"]
        assert cursor <= start
        while cursor < start:
            b = int(cursor // width)
            bound = min((b + 1) * width, start)
            if cursor == b * width and bound == (b + 1) * width:
                by_bar[b].append(f"R1*{num}/{den}")
                cursor = bound
            else:
                for value, cursor in values(cursor, bound, width, True):
                    by_bar[b].append("r" + value)
        stop = start + e["d"]
        while cursor < stop:
            b = int(cursor // width)
            pitch = rm.lily_pitch(e["p"], meta, e.get("spell"))
            first = cursor == start
            for value, cursor in values(cursor, min((b + 1) * width, stop), width, False):
                prefix = (
                    r"\tweak color #(rgb-color .596 .227 .149) " if first and e.get("head") else ""
                )
                by_bar[b].append(prefix + pitch + value + ("~" if cursor < stop else ""))
                first = False
    assert cursor == 144
    return [" ".join(row) for row in by_bar]


def lily(k, score, size):
    meta = score["metadata"]
    group = []
    for i, (voice, meter) in enumerate(zip(score["voices"], METERS[k])):
        num, den = meter
        if k == "t" and i == 1:
            group.append(r"    \new StaffGroup <<")
        group.append(r"    \new Staff {")
        group.append(
            r'      \clef "' + voice["clef"] + r'" \numericTimeSignature \time ' + f"{num}/{den}"
        )
        if i == 0:
            group.append(r"      \tempo 4 = " + str(meta["bpm"]))
        for j, music in enumerate(bars(voice, meta, meter), 1):
            line = "      " + music
            if j * 4 * num // den == 144:
                line += r' \bar "|."'
            else:
                line += " |"
                if not i:
                    line += r" \break" if j * 4 * num // den % 12 == 0 else r" \noBreak"
            group.append(line)
        group.append("    }")
        if k == "t" and i == 3:
            group.append("    >>")
    poly = (
        r"""
    \context { \Score \remove "Timing_translator" }
    \context { \Staff \consists "Timing_translator" }"""
        if k == "t"
        else ""
    )
    group_name = r"\new StaffGroup " if k != "t" else ""
    return (
        r"""\version "2.24.3"
\language "nederlands"
% The Third Hearing · The Well-Tempered clAIvier · OpenAI Codex for Sam
#(set-global-staff-size """
        + str(size)
        + r''')
\header {
  title = "'''
        + rm.escape_lily(meta["subtitle"])
        + r""""
  composer = "OpenAI Codex for Sam"
  tagline = ##f
}
% The bound edition supplies its own title and dual marginal bar references.
\paper {
  #(set-paper-size "letter")
  left-margin = 17\mm
  right-margin = 12\mm
  print-page-number = ##f
  top-margin = 10\mm
  bottom-margin = 10\mm
  ragged-last = ##f
  ragged-bottom = ##f
  ragged-last-bottom = ##t
  system-system-spacing.padding = #4
}
\score {
  """
        + group_name
        + "<<\n"
        + "\n".join(group)
        + r"""
  >>
  \midi {"""
        + poly
        + r"""
  }
  \layout {
    indent = 0
    short-indent = 0
    \context { \Score
      \override BarNumber.break-visibility = ##(#f #f #t)
      \override BarNumber.font-size = #-1
      \override MetronomeMark.font-size = #0
      \override MetronomeMark.padding = #1.25
    }
    \context { \Staff
      \override Stem.thickness = #1.10
      \override VerticalAxisGroup.default-staff-staff-spacing.basic-distance = #11.5
    }
    \context { \StaffGroup
      \override StaffGrouper.staff-staff-spacing.minimum-distance = #9
      \override StaffGrouper.staff-staff-spacing.padding = #1.75
      \override StaffGrouper.staff-staff-spacing.basic-distance = #11.5
    }"""
        + poly
        + r"""
  }
}
"""
    )


def plates(k, s, stem, work):
    src = stem.with_suffix(".ly")
    src.write_text(lily(k, s, SIZE[k]))
    target = work / src.name
    # One common period to a plate. Source in the parts folder may also
    # be printed on its own, without the bound edition's page furniture.
    code = src.read_text()
    code = code.replace(r"  title = ", r"  % title = ").replace(
        r"  composer = ", r"  % composer = "
    )
    code = code.replace(r"\break", r"\pageBreak")
    code = code.replace(
        r"\override BarNumber.break-visibility = ##(#f #f #t)", r'\remove "Bar_number_engraver"'
    )
    code = code.replace("ragged-bottom = ##f", "ragged-bottom = ##t")
    target.write_text(code)
    run = subprocess.run(
        [folios.lily(), "-dno-point-and-click", target.name],
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if run.returncode or "warning:" in run.stdout or "error:" in run.stdout:
        print(run.stdout)
        raise ValueError(src)
    print(k, folios.readback(target.with_suffix(".midi"), s), "attacks checked", flush=True)
    doc = fitz.open(target.with_suffix(".pdf"))
    assert len(doc) == 12, (len(doc), k)
    regions = []
    for page in doc:
        px = page.get_pixmap(colorspace=fitz.csGRAY)
        img = np.frombuffer(px.samples, dtype="u1").reshape(px.height, px.width)
        ys = np.where(img.min(axis=1) < 240)[0]
        xs = np.where(img.min(axis=0) < 240)[0]
        assert ys[0] > 2 and ys[-1] < px.height - 2 and xs[0] > 2 and xs[-1] < px.width - 2
        y0 = int(ys[0]) - 2
        box = fitz.Rect(0, y0, page.rect.width, int(ys[-1]) + 3)
        # Locate each staff directly, so support for high/low ledger lines
        # never shifts a linked bar number out of alignment.
        lines = np.where((img < 235).sum(axis=1) > 400)[0]
        strokes = [row.mean() for row in np.split(lines, np.where(np.diff(lines) > 1)[0] + 1)]
        assert len(strokes) == 5 * len(s["voices"]), (k, page.number, strokes)
        centres = [c - y0 for c in strokes[2::5]]
        regions.append((box, centres))
    return doc, regions


def label(c, x, y, text, size=13, italic=False, color=INK, align=0, width=None, tracking=0):
    folios.write(
        c, x, y, text, size, "Italic" if italic else "Roman", color, tracking, align, width
    )


def rule(c, x, y, right):
    folios.rule(c, x, y, right, y, FAWN, 0.45)


def title_leaf(c, starts, links):
    def centre(y, text, size=14, italic=False, color=INK, tracking=0):
        label(c, W / 2, y, text, size, italic, color, 0.5, W - 80, tracking)

    c.setFillColor(HexColor("#FCF9F1"))
    c.rect(0, 0, W, H, stroke=False, fill=True)
    centre(68, "THE WELL-TEMPERED clAIvier", 13, tracking=2.1)
    rule(c, 265, 90, W - 265)
    centre(169, BOOK, 55, True)
    centre(206, "A prelude and fugue in C major", 19)
    centre(378, "OpenAI Codex   ·   for Sam", 14, False, SECONDARY)
    # Two bars above the common span, three below.
    for n, sign, color in [(2, 1, RUST), (3, -1, INK)]:
        c.setStrokeColor(HexColor(color))
        c.setFillColor(HexColor(color))
        c.setLineWidth(0.78)
        for j in range(n):
            a, b = 198 + 216 * j / n, 198 + 216 * (j + 1) / n
            base = H - 445 + 1.8 * sign
            ext = base + sign * (b - a) * 0.2
            c.bezier(a, base, 0.8 * a + 0.2 * b, ext, 0.2 * a + 0.8 * b, ext, b, base)
            c.circle(a, base, 0.95, stroke=False, fill=True)
        c.circle(b, base, 0.95, stroke=False, fill=True)
    centre(500, "Two bars of the prelude take the time of three bars of the fugue.", 15.5, True)
    centre(521, "In the third hearing the two works sound together.", 15.5, True)
    rule(c, 117, 553, W - 117)
    for j, (k, name) in enumerate(NAMES.items()):
        y = 583 + 42 * j
        label(c, 118, y, "I II III".split()[j], 13, False, RUST)
        label(c, 160, y, name, 19, True)
        label(c, 438, y, ["two voices", "three voices", "five voices"][j], 14, False, SECONDARY, 1)
        label(c, 494, y, str(starts[k]), 15, False, RUST, 1)
        links.append((1, fitz.Rect(113, y - 26, 498, y + 11), starts[k], 0))
        rule(c, 117, y + 12, W - 117)
    centre(
        719, "Red notes mark entries. Select a bar number to change readings.", 13, color=SECONDARY
    )
    c.showPage()


def bind(root, work, sheets):
    folios.fonts()
    buffer = BytesIO()
    c = Canvas(buffer, pagesize=(W, H), invariant=True)
    c.setTitle(BOOK)
    c.setAuthor(BY)
    pages = {}
    starts = {}
    links = []
    inserts = []
    lookup = {}
    numbers = {"p": "I", "f": "II", "t": "III"}
    titles = {"p": "3/2", "f": "4/4", "t": "3/2   ·   4/4"}
    for k in MOVEMENTS:
        starts[k] = len(pages) + 2
        for begin in range(0, 12, LINES[k]):
            pages[len(pages) + 2] = k, begin
    title_leaf(c, starts, links)
    for page, (k, begin) in pages.items():
        label(c, 48, 48, numbers[k], 14, color=RUST)
        label(c, 78, 48, NAMES[k], 24, True)
        label(c, W - 35, 46, "C major     ·     " + titles[k], 13.5, False, SECONDARY, 1)
        rule(c, 48, 60, W - 35)
        label(c, 48, 763, CYCLE, 12, color=SECONDARY)
        label(c, W / 2, 763, "Contents", 13, True, RUST, 0.5)
        label(c, W - 35, 763, str(page), 13, align=1)
        links.append((page, fitz.Rect(W / 2 - 48, 743, W / 2 + 48, 781), 1, 0))
        # Keep the systems within a movement on a single scale regardless
        # of note density, sharply stepped high ledger lines or tempo type.
        doc, systems = sheets[k]
        per = LINES[k]
        top, bottom = 77, 736
        available = bottom - top
        tallest = max(
            sum(rect.height for rect, _ in systems[a : a + per]) for a in range(0, 12, per)
        )
        scale = min(1.0, (available - 16 * (per - 1)) / tallest)
        assert scale > 0.88, (k, tallest, scale)
        heights = [rect.height * scale for rect, _ in systems[begin : begin + per]]
        gap = (available - sum(heights)) / (per - 0.4)
        y = top + 0.3 * gap
        x = W * (1 - scale) / 2
        for j in range(begin, begin + per):
            box, centres = systems[j]
            target = fitz.Rect(x, y, W - x, y + box.height * scale)
            assert target.y1 < bottom
            inserts.append((page, doc, j, target, box))
            lookup[k, j] = (page, 0 if j == begin else y - 10)
            for staff, meter in enumerate((k,) if k != "t" else "pf"):
                mid = y + centres[staff] * scale
                index = 1 + j * (2 if meter == "p" else 3)
                label(c, 23 + x, mid + 4, str(index), 13.5, False, RUST, 0.5)
                links.append(
                    (
                        page,
                        fitz.Rect(5 + x, mid - 16, 41 + x, mid + 16),
                        "t" if k != "t" else meter,
                        j,
                    )
                )
            y = target.y1 + gap
        c.showPage()
    c.save()
    dst = fitz.open(stream=buffer.getvalue(), filetype="pdf")
    art = (HERE / "web/instrument.svg").read_text()
    if "xmlns:xlink=" not in art:
        art = art.replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ', 1)
    source = work / "front.svg"
    source.write_text(art.replace(" href=", " xlink:href="))
    subprocess.run(
        ["inkscape", source, "--export-filename=" + str(work / "front.pdf")],
        check=True,
        capture_output=True,
    )
    mark = fitz.open(work / "front.pdf")
    dst[0].show_pdf_page(fitz.Rect(186, 234, 426, 354), mark, 0)
    for page, doc, j, target, box in inserts:
        dst[page - 1].show_pdf_page(target, doc, j, clip=box)
    for page, rect, dest, y in links:
        if isinstance(dest, str):
            dest, y = lookup[dest, y]
        dst[page - 1].insert_link(
            {
                "kind": fitz.LINK_GOTO,
                "from": rect,
                "page": dest - 1,
                "to": fitz.Point(0, y),
                "zoom": 0,
            }
        )
    dst.set_toc([[1, BOOK, 1]] + [[2, numbers[k] + " · " + NAMES[k], starts[k]] for k in MOVEMENTS])
    dst.set_metadata(dict(title=BOOK + " · " + CYCLE, author=BY))
    path = root / "The-Third-Hearing.pdf"
    dst.save(path, garbage=4, deflate=True)
    book = fitz.open(path)
    assert len(book) == len(pages) + 1
    assert sum(len(page.get_links()) for page in book) == len(links)
    assert all(0 <= link["page"] < len(book) for page in book for link in page.get_links())
    for page in book:
        pix = page.get_pixmap(colorspace=fitz.csGRAY)
        img = np.frombuffer(pix.samples, dtype="u1").reshape(pix.height, pix.width)
        assert img[:8].min() > 240 and img[-8:].min() > 240
        assert img[:, :8].min() > 240 and img[:, -8:].min() > 240
        if page.number == 0:
            assert (img[235:350, 187:425] < 90).sum() > 700
    print(f"{len(book)} pages, {len(inserts)} systems, {len(links)} internal links", flush=True)


def main(root):
    root = Path(root).resolve()
    parts = root / "parts"
    parts.mkdir(exist_ok=True)
    inputs = {k: json.loads((root / (k + ".json")).read_text()) for k in MOVEMENTS}
    p, f, t = [inputs[k]["voices"] for k in MOVEMENTS]
    assert t == p[:1] + f + p[1:], "The five score lines must match the two original scores exactly"
    sheets = {}
    with TemporaryDirectory() as directory:
        work = Path(directory)
        for k in MOVEMENTS:
            score, perf = prepare(k, inputs[k])
            stem = parts / ("0" + str(MOVEMENTS.index(k) + 1) + "-" + NAMES[k].replace(" ", "-"))
            exchange(k, score, perf, stem)
            sheets[k] = plates(k, score, stem, work)
        bind(root, work, sheets)


if __name__ == "__main__":
    main(sys.argv[1])
