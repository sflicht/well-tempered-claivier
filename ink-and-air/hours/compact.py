"""Make a smaller copy of the Book of Hours engravings for static hosting.

    python3 compact.py /path/to/edition/web /path/to/site/dist

Writes books/Hours-*.pdf and plates/Hours-*.webp. The caller is responsible
for choosing .webp in the hosted player and omitting its redundant plate PNGs.
For a complete hosted conversion call stage(web, dest, cache=None) after
copying a fresh room.js. The printable and offline source files are unchanged.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import base64
import gzip
import hashlib
import json
import shutil
import io
import os

import fitz
from fontTools.cffLib import CFFFontSet
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops


def reduce_fonts(doc):
    # The LilyPond CFF subsets still contain many drawing subroutines
    # unreachable from the glyphs that were actually embedded on the page.
    for xref in range(1, doc.xref_length()):
        if not doc.xref_is_stream(xref):
            continue
        if doc.xref_get_key(xref, 'Subtype')[1] == '/Type1C':
            cff = CFFFontSet()
            cff.decompile(io.BytesIO(doc.xref_stream(xref)), None)
            cff.remove_unused_subroutines()
            target = io.BytesIO()
            cff.compile(target, TTFont(recalcBBoxes=False))
            doc.update_stream(xref, target.getvalue())
        elif '/ASCII85Decode' in doc.xref_get_key(xref, 'Filter')[1]:
            # The presentation graphics can go straight into FlateDecode.
            doc.update_stream(xref, doc.xref_stream(xref))


def links(page):
    return [(x['kind'], tuple(x['from']), x['page'], tuple(x['to']), x.get('zoom'))
            for x in page.get_links()]


def check_book(src, dest):
    with fitz.open(src) as original, fitz.open(dest) as copy:
        assert len(original) == len(copy) and original.get_toc() == copy.get_toc(), src
        for i in range(len(original)):
            a, b = original[i], copy[i]
            assert a.rect == b.rect and links(a) == links(b), (src, i+1, 'links')
            assert a.get_text() == b.get_text(), (src, i+1, 'text')
            # Compare at the corresponding plate resolution, including foldouts.
            scale = (2240 if a.rect.width > 900 else 1600) / a.rect.width
            matrix = fitz.Matrix(scale, scale)
            before = a.get_pixmap(matrix=matrix).digest
            after = b.get_pixmap(matrix=matrix).digest
            assert before == after, (src, i+1, 'rendering')


def compact_book(src, dest):
    with fitz.open(src) as doc:
        reduce_fonts(doc)
        doc.save(dest, garbage=4, deflate=True, deflate_fonts=True, use_objstms=True,
                 compression_effort=100, no_new_id=True)
    check_book(src, dest)
    return src.stat().st_size - dest.stat().st_size


def compact_plate(src, dest):
    with Image.open(src) as plate:
        rgb = plate.convert('RGB')
        rgb.save(dest, format='WEBP', lossless=True, method=4)
        with Image.open(dest) as check:
            assert check.size == rgb.size, src
            assert ImageChops.difference(rgb, check.convert('RGB')).getbbox() is None, src
    return src.stat().st_size - dest.stat().st_size


def compact(source_web, target_web):
    src, dest = Path(source_web), Path(target_web)
    if src.resolve() == dest.resolve():
        raise ValueError('The hosted copy must be separate from the full edition.')
    books = sorted((src / 'books').glob('Hours-*.pdf'))
    plates = sorted((src / 'plates').glob('Hours-*.png'))
    assert len(books) == 6 and len(plates) == 181
    for folder in ('books', 'plates'):
        (dest / folder).mkdir(parents=True, exist_ok=True)
    pdf = sum(compact_book(p, dest / 'books' / p.name) for p in books)
    print('Six verified volumes saved', pdf, 'bytes.', flush=True)
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as pool:
        webp = sum(pool.map(compact_plate, plates,
                            [dest / 'plates' / p.with_suffix('.webp').name for p in plates]))
    print('181 verified plates saved', webp, 'bytes.', flush=True)
    return pdf + webp


def _music(script):
    # Keep this a classic script. Decompression uses stream APIs available on
    # modern iOS, Firefox and Chromium. The payload is data, never code.
    before, sep, after = script.strip().partition(';window.Echoes=')
    if not sep or not before.startswith('window.Hours=') or not after.endswith(';'):
        raise ValueError('Expected the two assignments written by bind.py')
    payload = ('[' + before[len('window.Hours='):] + ',' + after[:-1] + ']').encode()
    hours, echoes = json.loads(payload)
    assert hours['works'] and echoes['times']
    packed = base64.b64encode(gzip.compress(payload, compresslevel=9, mtime=0)).decode()
    return """window.loadedHours=(async function(){
    const binary=atob('%s'), bytes=new Uint8Array(binary.length);
    for(let i=0;i<binary.length;i++) bytes[i]=binary.charCodeAt(i);
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    [window.Hours,window.Echoes]=await new Response(stream).json();
})();
// Allow room.js to attach its handler after the illustration scripts load.
window.loadedHours.catch(()=>{});
""" % packed


def _room(script):
    # Only replace score page references, including next-page preloading.
    # The Proofreader facsimile elsewhere in the edition is still a PNG.
    if 'window.loadedHours.then(' in script:
        raise ValueError('Copy a fresh room.js before staging')
    start = script.index('function scorePage(')
    stop = script.index("$('page').onload", start)
    pages = script[start:stop]
    assert pages.count('.png') == 3
    script = script[:start] + pages.replace('.png', '.webp') + script[stop:]
    return """window.loadedHours.then(function(){
%s
},function(error){
    const notice=document.getElementById('status');
    if(notice) notice.textContent='This browser could not open the music. Try a recent browser or the offline edition.';
    console.error(error);
});
""" % script


def _cache_key(src, built):
    # A changed book, plate, or cached output invalidates the cache. Never
    # include this hash file in the hosted site.
    digest = hashlib.sha256()
    count = 0
    for pattern in ('books/Hours-*.pdf', 'plates/Hours-*.png'):
        for item in sorted(src.glob(pattern)):
            rel = item.relative_to(src)
            output = built / (rel.with_suffix('.webp') if item.suffix == '.png' else rel)
            if not output.is_file():
                return None
            digest.update(rel.as_posix().encode())
            for p in (item, output):
                digest.update(hashlib.sha256(p.read_bytes()).digest())
            count += 1
    assert count == 187
    return digest.hexdigest()


def stage(web, dest, cache=None):
    """Compact a separate hosted copy with a fresh room.js already in place.

    The original portable score data and player are untouched. Optional
    cache is a scratch directory, outside both source and destination.
    """
    src, dest = Path(web).resolve(), Path(dest).resolve()
    if src == dest:
        raise ValueError('Stage in a separate hosting directory.')
    original = (src / 'music.js').read_text(encoding='utf-8')
    reader = (dest / 'room.js').read_text(encoding='utf-8')
    music, room = _music(original), _room(reader)
    if cache is None:
        saved = compact(src, dest)
    else:
        cache = Path(cache).resolve()
        if cache == src or cache == dest or dest in cache.parents or src in cache.parents:
            raise ValueError('Keep the cache outside both editions.')
        marker = cache / 'checked.sha256'
        if not marker.exists() or marker.read_text().strip() != _cache_key(src, cache):
            compact(src, cache)
            marker.write_text(_cache_key(src, cache))
        saved = 0
        for pattern in ('books/Hours-*.pdf', 'plates/Hours-*.png'):
            for p in src.glob(pattern):
                rel = p.relative_to(src)
                if rel.suffix == '.png':
                    rel = rel.with_suffix('.webp')
                (dest / rel.parent).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(cache / rel, dest / rel)
                saved += p.stat().st_size - (dest / rel).stat().st_size
    (dest / 'music.js').write_text(music, encoding='utf-8')
    (dest / 'room.js').write_text(room, encoding='utf-8')
    for p in (src / 'plates').glob('Hours-*.png'):
        (dest / 'plates' / p.name).unlink(missing_ok=True)
    saved += len(original.encode()) + len(reader.encode()) - len(music.encode()) - len(room.encode())
    print('Hosted engravings and catalogue saved', saved, 'bytes.', flush=True)
    return saved


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_web', type=Path)
    parser.add_argument('target_web', type=Path)
    args = parser.parse_args()
    print('Total saved', compact(args.source_web, args.target_web), 'bytes.')
