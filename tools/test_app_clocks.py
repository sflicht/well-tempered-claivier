#!/usr/bin/env python3
"""Checks of the listening app's rubato clocks in tools/build_app.py. Run: python3 tools/test_app_clocks.py

A render re-recorded with rubato has renders/<name>.clock.json beside renders/<name>.mp3:
{"step_quarters": 0.5, "seconds": [...]}, the audio second at every half quarter of score time.
- a valid clock is named in the MP3's catalogue entry ("clock") and copied (or linked) into the site;
- a missing clock leaves the entry as it was (the app keeps the tempo map);
- an invalid clock (falling seconds, no steps, not JSON) is ignored with a warning;
- an excerpt (start_q) never takes a clock.
Everything is written to a temporary directory standing in for the repository.
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
from contextlib import redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_app as ba  # noqa: E402

failures = []


def check(name, cond, detail=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (f'  {detail}' if detail and not cond else ''))
    if not cond:
        failures.append(name)


def main():
    real_root = ba.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        ba.ROOT = root
        try:
            rd = root / 'cycle' / '15-g-major' / 'renders'
            rd.mkdir(parents=True)
            for name in ('fugue.mp3', 'fugue-equal.mp3', 'fugue-spatial.mp3', 'prelude.mp3'):
                (rd / name).write_bytes(b'ID3 not really an mp3')
            secs = [2.0 + 0.3 * k + 0.05 * (k % 3) for k in range(417)]          # rising, uneven
            (rd / 'fugue.clock.json').write_text(json.dumps({'step_quarters': 0.5, 'seconds': secs}))
            (rd / 'fugue-equal.clock.json').write_text(json.dumps({'step_quarters': 0.5, 'seconds': [3, 2, 1]}))
            (rd / 'prelude.clock.json').write_text('{not json')
            names = {f.name for f in rd.iterdir()}

            def entry(name, slug='fugue'):
                return ba.classify(rd / name, slug, names)

            e = entry('fugue.mp3')
            check('a valid clock is named in the MP3 entry',
                  e.get('clock') == 'media/cycle/15-g-major/renders/fugue.clock.json', e)
            check('no clock file: no clock in the entry', 'clock' not in entry('fugue-spatial.mp3'))
            err = io.StringIO()
            with redirect_stderr(err):
                bad1 = entry('fugue-equal.mp3')
                bad2 = entry('prelude.mp3', 'prelude')
            check('falling seconds: ignored', 'clock' not in bad1, bad1)
            check('not JSON: ignored', 'clock' not in bad2, bad2)
            check('invalid clocks are reported', err.getvalue().count('not a valid clock') == 2, err.getvalue())
            check('clock files are not taken for media themselves',
                  all(ba.media_stem(n)[0] is None for n in names if n.endswith('.clock.json')))

            # Excerpts keep their own mapping (start_q), never a clock.
            ex = 'cycle/15-g-major/renders/fugue-excerpt.mp3'
            (root / ex).write_bytes(b'x')
            (root / ex.replace('.mp3', '.clock.json')).write_text(json.dumps({'step_quarters': 0.5, 'seconds': [0, 1, 2]}))
            ba.EXCERPTS[ex] = {'piece': 'fugue-15', 'label': 'Excerpt', 'kind': 'excerpt-x', 'start_q': 8, 'end_q': 16}
            try:
                check('an excerpt takes no clock', 'clock' not in ba.classify(root / ex, '', names | {'fugue-excerpt.mp3'}))
            finally:
                del ba.EXCERPTS[ex]

            # The site gets the clock beside the MP3, by copy or by link.
            for link in (False, True):
                out = root / ('_site_link' if link else '_site')
                media = ba.Media(out, link)
                media.add(root / e['src'][len('media/'):])
                media.add(root / e['clock'][len('media/'):])
                placed = out / e['clock']
                ok = placed.exists() and json.loads(placed.read_text())['seconds'] == secs
                check(f'the clock is {"linked" if link else "copied"} into the site at the path the entry names', ok)
        finally:
            ba.ROOT = real_root
    print(f'\n{"all checks passed" if not failures else f"{len(failures)} check(s) failed"}')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
