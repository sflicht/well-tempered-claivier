#!/usr/bin/env python3
"""Play a score on the recorded grand: Alexander Holm's Salamander Grand Piano V3, a Yamaha C5
(CC BY 3.0; tools/grand/CREDITS.txt), with the performance layer Astra (OpenAI Codex) wrote for
our cycle in Cantabile (branch ink-and-air).

    python3 tools/render_grand.py cycle/08-e-flat-minor/fugue.json \\
        --output cycle/08-e-flat-minor/renders/fugue.mp3 [--temperament bach-lehman]
    python3 tools/render_grand.py --cycle [--only 08 appendix ...] [--jobs 4] [--list]

One command does the whole chain for a piece:
  1. tools/grand/perform.py builds the performance from the score (phrasing, touch, rubato,
     voicing; every written note is one key stroke; tuning exactly as tools/render_music.py);
  2. tools/grand/grand.py plays it on the samples (pedal, sympathetic resonance, key and pedal
     noises, the grand's own room);
  3. one gain per take (RMS of the playing, highpassed at 65 Hz, with a peak ceiling and a soft
     limit, as Cantabile's master.py), a one-second fade, MP3 at 192 kbit/s;
  4. the clock sidecar <output>.clock.json = {"step_quarters": 0.5, "seconds": [...]}: where in
     the MP3 each half quarter of the score falls (tools/grand/studio.py).
--performance-out also writes the performance JSON.  The first run fetches the samples (SHA-256
checked, from raw.githubusercontent.com) into tools/grand/bank and decodes them (~750 MB,
git-ignored); --bank or $GRAND_BANK point elsewhere.

--cycle re-renders every grand MP3 of the edition (PLAN below: each pair's prelude/fugue in
Bach-Lehman and equal temperament, the meantone and tempered comparison takes, the appendix)
and the binaural renders that use the piano (render_spatial.py --grand, BINAURAL below).
Pieces the grand does not play keep their soundfont renders (SKIP).  MIDI, PDF and MusicXML are
still made by tools/render_music.py.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / 'grand'))
sys.path.insert(0, str(ROOT / 'tools'))
import perform  # noqa: E402
import render_music as rm  # noqa: E402
import studio  # noqa: E402

PAIRS = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / 'cycle').glob('[0-2][0-9]-*') if p.is_dir())

# Scores the grand does not play: their audio stays the soundfont renders of render_music.py.
SKIP = {
    'cycle/20-a-minor/fugue.json': 'twenty-one strings (9 violins, 5 violas, 5 cellos, 2 basses), not keyboard music',
    'cycle/21-b-flat-major/fugue.json': 'open score of 22 voices, the partials of B-flat in natural-series tuning',
    'cycle/24-b-minor/fugue.json': 'open score of 25 parts, up to fourteen independent lines at once',
    'extras/mobius-fugue/fugue.json': 'a string quartet (rendered with --instruments)',
}

# Binaural renders played on pianos (no --program, no --instruments): score -> layout.
BINAURAL = {
    'cycle/08-e-flat-minor/fugue.json': 'score',
    'cycle/11-f-major/fugue.json': 'score',
    'cycle/14-f-sharp-minor/fugue.json': 'arc',
    'cycle/17-a-flat-major/fugue.json': 'arc',
    'cycle/19-a-major/fugue.json': 'arc',
}


def plan():
    """[(score, output mp3, temperament)] for every stereo grand render of the edition."""
    jobs = []
    for pair in PAIRS:
        r = f'{pair}/renders'
        for kind in ('prelude', 'fugue'):
            score = f'{pair}/{kind}.json'
            if score in SKIP:
                continue
            if score == 'cycle/09-e-major/prelude.json':
                # Adaptive just intonation: the cents alone (equal), and the same notes in Bach-Lehman.
                jobs += [(score, f'{r}/prelude.mp3', 'equal'),
                         (f'{pair}/prelude-tempered.json', f'{r}/prelude-tempered.mp3', 'bach-lehman')]
                continue
            jobs += [(score, f'{r}/{kind}.mp3', 'bach-lehman'), (score, f'{r}/{kind}-equal.mp3', 'equal')]
    jobs += [('cycle/01-c-major/prelude.json', 'cycle/01-c-major/renders/prelude-meantone.mp3', 'meantone'),
             ('cycle/23-b-major/fugue.json', 'cycle/23-b-major/renders/fugue-meantone.mp3', 'meantone')]
    for score, out in [('cycle/appendix/canones/table-canon.json', 'cycle/appendix/canones/renders/table-canon'),
                       ('cycle/appendix/canones/tempo-canon.json', 'cycle/appendix/canones/renders/tempo-canon'),
                       ('cycle/appendix/contrapunctus-permutationum/score.json',
                        'cycle/appendix/contrapunctus-permutationum/renders/contrapunctus')]:
        jobs += [(score, out + '.mp3', 'bach-lehman'), (score, out + '-equal.mp3', 'equal')]
    return jobs


def binaural_plan():
    """[(score, output mp3, layout)] for the binaural renders played on the grand."""
    return [(score, score.rsplit('/', 1)[0] + '/renders/fugue-spatial.mp3', layout)
            for score, layout in BINAURAL.items()]


def master(y, rate):
    """Cantabile's master.finish(): one gain per take from the RMS of the playing (0.2 s blocks
    above 8 % of the mean power, highpassed at 65 Hz) to -22 dBFS, at most +1.4 dB over full
    scale at the peak; a one-second fade; a soft limit above 0.70."""
    from scipy import signal
    sos = signal.butter(2, 65, btype='highpass', fs=rate, output='sos')
    hp = signal.sosfilt(sos, y, axis=0)
    block = rate // 5
    n = len(hp) // block
    power = (hp[:n * block].reshape(n, -1) ** 2).mean(axis=1)
    rms = float(np.sqrt(np.mean(power[power > np.mean(power) * .08])))
    peak = float(np.max(np.abs(y)))
    gain = min(.078 / rms, 1.17 / peak)
    y = y * gain
    y[-rate:] *= np.linspace(1, 0, rate, dtype=y.dtype)[:, None]
    for k in (-1, 1):
        sel = k * y > .70
        y[sel] = k * (.70 + .225 * np.tanh((k * y[sel] - .70) / .225))
    db = lambda x: round(float(20 * np.log10(x)), 2)  # noqa: E731
    return y, {'gain_db': db(gain), 'active_rms_db': db(gain * rms), 'peak_db': db(np.max(np.abs(y)))}


def render(score, output, temperament='bach-lehman', bank=None, performance_out=None):
    """Score -> performance -> grand -> mastered MP3 + clock sidecar.  Returns a summary."""
    import grand
    t0 = time.time()
    score, output = Path(score), Path(output)
    perf = perform.performance(score, temperament)
    if performance_out:
        Path(performance_out).parent.mkdir(parents=True, exist_ok=True)
        Path(performance_out).write_text(json.dumps(perf, separators=(',', ':'), ensure_ascii=False) + '\n')
    y = grand.Grand(studio.ensure_bank(bank)).render(perf)
    y, levels = master(np.asarray(y, dtype=np.float32), grand.R)
    studio.encode_mp3(y, output, grand.R, title=perf.get('title', ''))
    clock = studio.write_clock(output, perf)
    return {'output': str(output), 'clock': str(clock), 'temperament': temperament, 'code': perf['p'],
            'notes': len(perf['notes']), 'seconds': round(len(y) / grand.R, 2),
            'score_seconds': round(perf['scoreTime'], 2), **levels, 'render_s': round(time.time() - t0, 1)}


def _stereo(job):
    score, out, temperament, bank = job
    return render(ROOT / score, ROOT / out, temperament, bank)


def _binaural(job):
    score, out, layout, bank = job
    import render_spatial
    return render_spatial.render_grand(ROOT / score, ROOT / out, layout=layout, bank=bank)


def run_cycle(only, jobs, bank, listing):
    want = lambda path: not only or any(o in path for o in only)  # noqa: E731
    stereo = [j + (bank,) for j in plan() if want(j[1])]
    spatial = [j + (bank,) for j in binaural_plan() if want(j[1])]
    if listing:
        for s, o, t, _ in stereo:
            print(f'{o:62} {t:12} <- {s}')
        for s, o, lay, _ in spatial:
            print(f'{o:62} {"binaural " + lay:12} <- {s}')
        for s, why in SKIP.items():
            print(f'{"(kept: soundfont)":62} {"":12}    {s}: {why}')
        return
    studio.ensure_bank(bank)
    import grand
    grand.engine()                                   # compile the DSP once, before the workers
    with concurrent.futures.ProcessPoolExecutor(jobs) as pool:
        futures = [pool.submit(_stereo, j) for j in stereo] + [pool.submit(_binaural, j) for j in spatial]
        for f in concurrent.futures.as_completed(futures):
            print(json.dumps(f.result()), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('score', type=Path, nargs='?')
    ap.add_argument('--output', type=Path)
    ap.add_argument('--temperament', default='bach-lehman', choices=sorted(rm.TEMPERAMENTS))
    ap.add_argument('--performance-out', type=Path, help='also write the performance JSON here')
    ap.add_argument('--bank', type=Path, help='decoded sample bank (default tools/grand/bank or $GRAND_BANK)')
    ap.add_argument('--cycle', action='store_true', help='re-render every grand MP3 of the edition')
    ap.add_argument('--only', nargs='*', default=[], help='with --cycle: only outputs whose path contains one of these')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--list', action='store_true', help='with --cycle: print the plan and stop')
    a = ap.parse_args()
    if a.cycle:
        run_cycle(a.only, a.jobs, a.bank, a.list)
        return
    if not (a.score and a.output):
        ap.error('give a score and --output, or --cycle')
    print(json.dumps(render(a.score, a.output, a.temperament, a.bank, a.performance_out)))


if __name__ == '__main__':
    main()
