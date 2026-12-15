#!/usr/bin/env python3
"""Checks of the recorded-grand path (tools/grand/, tools/render_grand.py), plain python, no pytest:

    python3 tools/test_grand.py

- Notes: for every score with a performance (perform.CODES) and every temperament the edition
  renders, each written note is exactly one key stroke with its voice, key, written onset and
  written length, and nothing else is played.
- Tuning: every stroke's cents equal what tools/render_music.py sounds for that note (the
  keyboard tuning plus the pitch bend of performance_events), for Prelude IX (adaptive just
  intonation, rendered in equal), Fugue XXI (natural series, cents_reference "equal") and
  Fugue VIII, in Bach-Lehman, equal and meantone.
- Clocks: start at 0, rise strictly, one value per half quarter up to the end of the score.
- Renders: every MP3 in render_grand.py's plan (stereo and binaural) has its sidecar
  <name>.clock.json in exactly the format {"step_quarters": 0.5, "seconds": [...]}, equal to
  the clock of the performance rebuilt from the current score; the MP3 lasts as long as its
  performance (stereo) or the performance plus the room's 1.6 s (binaural), within 0.1 s; and
  every clock sidecar in the repository belongs to such a render.
- Instrument (only when the sample bank is installed): grand.ZONE_CENTS still matches
  tools/grand/tuning.py's measurement, and C2..C7 sound at temperament + the piano's smooth
  stretch within 2 c.
Nothing in the repository is written.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / 'grand'))
sys.path.insert(0, str(HERE))
import perform  # noqa: E402
import render_grand  # noqa: E402
import render_music as rm  # noqa: E402
import studio  # noqa: E402

BINAURAL_RT60 = 1.6
_perf_cache = {}


def perf_of(score, temperament):
    key = (str(score), temperament)
    if key not in _perf_cache:
        _perf_cache[key] = perform.performance(ROOT / score, temperament)
    return _perf_cache[key]


def duration(mp3):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(mp3)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def test_every_written_note_is_one_stroke():
    for score in perform.CODES:
        data = json.loads((ROOT / score).read_text())
        want = sorted((i, int(e['p']), round(float(e['t']), 4))
                      for i, v in enumerate(data['voices']) for e in v['events'] if e.get('p') is not None)
        for temperament in ('bach-lehman', 'equal', 'meantone'):
            p = perf_of(score, temperament)
            got = sorted((int(n[9]), int(n[2]), round(n[10], 4)) for n in p['notes'])
            assert got == want, (score, temperament, len(got), len(want))
            perform.check_performance(data, p, temperament)    # also lengths, tuning, clock, bounds


def render_music_cents(data, temperament):
    """{(voice, onset, key): cents from ET} as render_music.py's audio sounds each note: the synth's
    keyboard tuning (apply_temperament) plus the channel's pitch bend at the note-on."""
    dev = rm.temperament_offsets(temperament)
    voice_of = {ch: i for i, chs in enumerate(rm.voice_channels(data)) for ch in chs}
    bend, out = {}, {}
    for t, _, ch, kind, p, v in rm.performance_events(data, temperament=temperament):
        if kind == 'bend':
            bend[ch] = p * 100 / 4096
        elif kind == 'on':
            out[(voice_of[ch], round(float(t), 4), p)] = dev[p % 12] + bend.get(ch, 0.0)
    return out


def test_tuning_matches_render_music():
    cases = [('cycle/09-e-major/prelude.json', 'equal'), ('cycle/09-e-major/prelude-tempered.json', 'bach-lehman'),
             ('cycle/21-b-flat-major/fugue.json', 'bach-lehman'), ('cycle/21-b-flat-major/fugue.json', 'equal'),
             ('cycle/08-e-flat-minor/fugue.json', 'bach-lehman'), ('cycle/08-e-flat-minor/fugue.json', 'meantone')]
    for score, temperament in cases:
        data = json.loads((ROOT / score).read_text())
        want = render_music_cents(data, temperament)
        p = perf_of(score, temperament)
        assert len(want) == len(p['notes']), (score, len(want), len(p['notes']))
        worst = 0.0
        for n in p['notes']:
            c = want[(int(n[9]), round(n[10], 4), int(n[2]))]
            worst = max(worst, abs(c - n[4]))
        # pitch bend steps are 100/4096 c, so render_music is exact to within half a step
        assert worst <= 100 / 4096 / 2 + 1e-4, (score, temperament, worst)


def test_known_cents():
    """A few notes by hand: Bach-Lehman D#/Eb is +3.91 c, Prelude IX's C#5 in bar 1 is -17.596 c (JI,
    no temperament), Fugue XXI's notes with cents keep them in any temperament."""
    viii = perf_of('cycle/08-e-flat-minor/fugue.json', 'bach-lehman')
    eb = [n for n in viii['notes'] if n[2] % 12 == 3]
    assert eb and all(abs(n[4] - 3.91) < .01 for n in eb), eb[:2]
    ix = perf_of('cycle/09-e-major/prelude.json', 'equal')
    cs = [n for n in ix['notes'] if n[9] == 0 and n[10] == 1.0]
    assert len(cs) == 1 and cs[0][2] == 73 and abs(cs[0][4] + 17.596) < 1e-3, cs
    data = json.loads((ROOT / 'cycle/21-b-flat-major/fugue.json').read_text())
    with_cents = {(i, round(float(e['t']), 4), int(e['p'])): float(e['cents'])
                  for i, v in enumerate(data['voices']) for e in v['events'] if 'cents' in e}
    assert with_cents
    for temperament in ('bach-lehman', 'equal', 'meantone'):
        p = perf_of('cycle/21-b-flat-major/fugue.json', temperament)
        for n in p['notes']:
            c = with_cents.get((int(n[9]), round(n[10], 4), int(n[2])))
            if c is not None:
                assert abs(n[4] - c) < 1e-3, (temperament, n, c)


def test_clocks_rise_and_cover_the_score():
    for score in perform.CODES:
        p = perf_of(score, 'bach-lehman')
        c = p['clock']
        assert c[0] == 0 and all(a < b for a, b in zip(c, c[1:])), score
        assert len(c) == math.ceil(2 * p['end']) + 1, score
        assert all(0 <= n[0] < n[1] <= p['seconds'] for n in p['notes']), score
        assert c[-1] < p['seconds'], score


def planned_renders():
    """[(mp3, score, temperament, extra seconds)] for every grand render of the edition."""
    out = [(ROOT / mp3, score, temperament, 0.0) for score, mp3, temperament in render_grand.plan()]
    out += [(ROOT / mp3, score, 'bach-lehman', BINAURAL_RT60) for score, mp3, _ in render_grand.binaural_plan()]
    return out


def test_sidecars_match_the_performances_and_the_audio():
    for mp3, score, temperament, extra in planned_renders():
        side = studio.clock_path(mp3)
        assert mp3.exists() and side.exists(), (mp3, side)
        clock = json.loads(side.read_text())
        assert list(clock) == ['step_quarters', 'seconds'] and clock['step_quarters'] == 0.5, side
        p = perf_of(score, temperament)
        assert len(clock['seconds']) == len(p['clock']), side
        assert max(abs(a - b) for a, b in zip(clock['seconds'], p['clock'])) < 1e-3, f'{side}: stale, re-render'
        d = duration(mp3)
        assert abs(d - (p['seconds'] + extra)) < .1, (mp3, d, p['seconds'] + extra)
        assert d > clock['seconds'][-1] + 1, (mp3, d)


def test_no_stray_sidecars():
    planned = {studio.clock_path(m) for m, *_ in planned_renders()}
    found = set(ROOT.glob('cycle/**/*.clock.json')) | set(ROOT.glob('extras/**/*.clock.json'))
    assert found <= planned, sorted(str(p.relative_to(ROOT)) for p in found - planned)


def test_skipped_scores_keep_their_audio():
    for score in render_grand.SKIP:
        renders = (ROOT / score).parent / 'renders'
        assert not any(p.name.startswith(Path(score).stem) for p in renders.glob('*.clock.json')), score


def bank_installed():
    import grand
    b = Path(grand.BANK)
    return (b / 'measurements.json').exists() and len(list((b / 'cache').glob('*.f32'))) >= 207


def test_zone_tuning_is_current():
    if not bank_installed():
        print('      (skipped: no sample bank; python3 tools/grand/fetch_grand.py tools/grand/bank)')
        return
    import grand
    import tuning
    z = tuning.zone_cents(tuning.measure())
    assert all(abs(z[k] - grand.ZONE_CENTS.get(k, 0)) <= .15 for k in z), (z, grand.ZONE_CENTS)


def test_grand_sounds_temperament_plus_smooth_stretch():
    if not bank_installed():
        print('      (skipped: no sample bank)')
        return
    import tuning
    dev = rm.temperament_offsets('bach-lehman')
    keys = list(range(36, 97))
    measured = tuning.measure()
    zones = tuning.zone_cents(measured)
    got = tuning.sounding_cents(keys, {k: dev[k % 12] for k in keys})
    for k in keys:
        root = 3 * round(k / 3)
        stretch = measured[root][0] + zones.get(root, 0)
        assert abs(got[k] - dev[k % 12] - stretch) < 2, (k, got[k], dev[k % 12], stretch)


def main():
    tests = [(n, f) for n, f in globals().items() if n.startswith('test_') and callable(f)]
    failed = 0
    for name, f in tests:
        try:
            f()
            print(f'ok    {name}')
        except AssertionError as e:
            failed += 1
            print(f'FAIL  {name}: {str(e)[:600]}')
    print(f'{len(tests) - failed}/{len(tests)} passed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
