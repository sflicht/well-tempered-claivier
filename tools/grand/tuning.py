#!/usr/bin/env python3
"""Measure the recorded grand's own tuning and derive grand.ZONE_CENTS.

    python3 tools/grand/tuning.py [bank]          # prints the measurement and the table

Each of the 30 sampled keys (every minor third, A0..C8) plays the three keys around it, so the
piano's own tuning of that key is heard on all three.  The Yamaha C5 was tuned with an ordinary
stretch (A0 about -28 c, C2 -11, A4 0, C6 +8, C7 +24), but the keys sit up to 4 c either side of
that curve, and C3 10 c below it.  Those zone-wise errors are as large as the differences
between the temperaments this cycle compares, so grand.py retunes each zone onto the smooth
stretch: ZONE_CENTS[root] = smooth curve - measured, for the roots C1..F#7 where the velocity
layers agree; the stretch itself is kept, so octaves stay as the tuner set them.

Measurement: each sampled key is played alone through grand.py itself (no zone correction, no
room, at velocities 45, 60 and 75, i.e. through different velocity layers) and the first partial
of the mono mix is found 0.15-1.4 s after the onset (Hann window, 2^20-point FFT, parabolic
peak), in cents from equal temperament at A4 = 440 Hz.  Measuring the rendered mix, not a raw
sample, matters: the three strings of a unison are slightly apart, and the mix of the two
microphones as grand.py makes it decides which of them the ear (and the FFT) follows, by up to
3 c.  The smooth curve is a cubic in octaves from A4, fitted with one robust reweighting pass.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R = 44100
ROOTS = range(21, 109, 3)
FIT_ROOTS = range(30, 103, 3)          # C1..F#7: the layers agree within a cent here


VELOCITIES = (45, 60, 75)


def first_partial_cents(y, start, hz_expected):
    seg = y[int((start + .15) * R):int((start + 1.4) * R)]
    size = 1 << 20
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), size))
    lo, hi = int(hz_expected * size * .975 / R), int(hz_expected * size * 1.04 / R)
    b = lo + int(spec[lo:hi].argmax())
    x, z, w = np.log(spec[b - 1:b + 2] + 1e-12)
    return (b + .5 * (x - w) / (x - 2 * z + w)) * R / size


def play_alone(keys, cents=None, velocity=60, bank=None, zone=True):
    """Render each key alone (2 s apart, held 1.6 s) through grand.py; mono mix, and the onsets."""
    sys.path.insert(0, str(HERE))
    import grand
    saved = dict(grand.ZONE_CENTS)
    if not zone:
        grand.ZONE_CENTS.clear()
    try:
        onsets = [1 + 2.0 * j for j in range(len(keys))]
        notes = [[t, t + 1.6, k, velocity, (cents or {}).get(k, 0.0), 0, 1, 0, 0, 0, 4.0 * j, 0, 1.0]
                 for j, (t, k) in enumerate(zip(onsets, keys))]
        perf = dict(p='--', seconds=onsets[-1] + 3, notes=notes, room=[.2, 2, 0], meter=4, end=4.0 * len(keys),
                    scoreTime=onsets[-1] + 1, clock=[0, 1])
        y = grand.Grand(bank).render(perf, plain=True, room=False, pedal=[], mechanics=False)
    finally:
        grand.ZONE_CENTS.clear()
        grand.ZONE_CENTS.update(saved)
    return np.asarray(y, dtype='d').mean(axis=1), onsets


def sounding_cents(keys, cents=None, velocity=60, bank=None, zone=True):
    """{key: cents from equal temperament of its first partial, as grand.py plays it}"""
    y, onsets = play_alone(keys, cents, velocity, bank, zone)
    out = {}
    for k, t in zip(keys, onsets):
        f = 440 * 2 ** ((k - 69) / 12)
        out[k] = float(1200 * np.log2(first_partial_cents(y, t, f * 2 ** ((cents or {}).get(k, 0) / 1200)) / f))
    return out


def measure(bank=None):
    """{root: (mean cents over the velocity layers, spread)} with no zone correction."""
    per = [sounding_cents(list(ROOTS), velocity=v, bank=bank, zone=False) for v in VELOCITIES]
    return {r: (float(np.mean([p[r] for p in per])), float(np.ptp([p[r] for p in per]))) for r in ROOTS}


def zone_cents(measured):
    r = np.array(list(FIT_ROOTS))
    y = np.array([measured[k][0] for k in r])
    x = (r - 69) / 12
    c = np.polyfit(x, y, 3)
    w = 1 / np.maximum(1, np.abs(y - np.polyval(c, x)) / 3)
    c = np.polyfit(x, y, 3, w=w)
    return {int(k): round(float(np.polyval(c, (k - 69) / 12) - measured[k][0]), 1) for k in r}


def main():
    bank = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    m = measure(bank)
    z = zone_cents(m)
    for r in ROOTS:
        print(f'{r:4} measured {m[r][0]:+7.1f} c (layers within {m[r][1]:.1f})   correction {z.get(r, 0):+5.1f}')
    print('ZONE_CENTS = ' + json.dumps({str(k): v for k, v in z.items()}).replace('"', ''))


if __name__ == '__main__':
    main()
