"""The small positive for Vespers. Render stereo voice stems at 44.1 kHz.

A row is (voice, on, off, MIDI pitch, cents, velocity, fractional bar).
Times in seconds. Voice numbers start at zero. The fifth line is a bell.
"""
import ctypes as C
import functools
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import fft, signal

SR = 44100
_FP = C.POINTER(C.c_float)


@functools.lru_cache(maxsize=1)
def _pipes():
    source = Path(__file__).with_suffix(".cpp").resolve()
    with tempfile.TemporaryDirectory(prefix="vespers-") as directory:
        so = str(Path(directory) / "pipes.so")
        subprocess.run(["g++", "-O3", "-std=c++17", "-shared", "-fPIC",
                        str(source), "-o", so], check=True)
        play = C.CDLL(so).sound
    play.argtypes = [C.POINTER(C.c_double), C.c_int, C.c_int, C.c_int,
                     C.POINTER(_FP)]
    play.restype = None
    return play


def _reflections(side, voice):
    """Image sources in the first 80 ms. Keep the wood close to the listener."""
    rng = np.random.default_rng(982 + voice)
    dims = np.array([11.2, 17.7, 8.3])
    source = np.array([5.57 + side * 1.4, 1.7 + .073 * voice, 2.11])
    listen = np.array([5.22, 6.63, 1.46])
    direct = np.linalg.norm(source - listen)
    early = np.zeros((round(.08 * SR), 2))
    for i, j, k in np.ndindex(7, 7, 7):
        index = np.array([i-3, j-3, k-3])
        order = int(abs(index).sum())
        if order == 0 or order > 4:
            continue
        odd = index % 2
        image = dims * (index + odd) + source * (1 - 2 * odd)
        ray = image - listen
        length = np.linalg.norm(ray)
        # Scatter from galleries and pews. The two ears share the same
        # reflected paths, at slightly different arrival times and levels.
        angle = ray[0] / length
        gain = .19 * (.83 ** order) * (direct / length)
        start = (length - direct) / 343 + rng.uniform(-.00028, .00028)
        for ch, ear in enumerate((-1, 1)):
            impulse = round(SR * (start - ear * .091 * angle / 343))
            if 0 <= impulse < len(early):
                early[impulse, ch] += gain * (1 + .35 * angle * ear)
    return signal.sosfilt(signal.butter(2, 7150, fs=SR, output="sos"), early, axis=0)


@functools.lru_cache(maxsize=1)
def _field():
    """A common diffuse field. High frequencies die earlier than low ones."""
    rng = np.random.default_rng(532_910)
    t = np.arange(round(2.30 * SR)) / SR
    common = rng.normal(size=(len(t), 1))
    cross = rng.normal(size=(len(t), 2))
    bloom = np.clip((t-.023)/.048, 0, 1)
    bloom = bloom**2 * (3-2*bloom)
    late = np.zeros((len(t), 2))
    for cut, mode, rt60, shared, gain in (
            (330, "lowpass", 2.19, .80, .87),
            ((330, 3160), "bandpass", 1.81, .37, 1.00),
            ((3160, 11600), "bandpass", 1.22, .13, .66)):
        raw = shared*common + math.sqrt(1-shared**2)*cross
        filt = signal.butter(2, cut, btype=mode, fs=SR, output="sos")
        # Compensate the loss of the first few milliseconds of the field.
        env = bloom * np.exp(-math.log(1000) * t / rt60)
        env *= gain / np.linalg.norm(env)
        late += signal.sosfilt(filt, raw, axis=0) * env[:, None]
    return late


def _impulse(side, voice):
    bell = voice == 4
    ir = (.55 if bell else .315) * _field()
    early = _reflections(side, voice)
    ir[:len(early)] += early * (1.35 if bell else .95)
    for ch, ear in enumerate((-1, 1)):
        lag = round(max(0, -ear*side)*SR*.00038)
        ir[lag, ch] += math.sqrt(1 + .36*ear*side)
    return ir.astype(np.float32)


def _room(dry, side, voice):
    # Overlap-add convolution bounds temporary memory independently of length.
    impulse = _impulse(side, voice)
    hop = 131072
    size = fft.next_fast_len(len(impulse) + hop - 1, real=True)
    kernels = fft.rfft(impulse.T, size)
    out = np.zeros((len(dry), 2), dtype=np.float32)
    for i in range(0, len(dry), hop):
        window = dry[i:i+hop]
        if not np.any(window):
            continue
        block = fft.irfft(kernels * fft.rfft(window, size), size)
        n = min(len(dry)-i, size)
        out[i:i+n] += block[:, :n].T
    tail = min(len(out), round(SR*.18))
    out[-tail:] *= np.linspace(1., 0., tail, dtype=np.float32)[:, None]
    return out


def render(notes, duration, piece):
    """Return a list of synchronous stereo float32 stems, summed peak 0.80.

    Leave about 2.5 seconds after the last release to hear the chapel decay.
    """
    layout = {"prelude": (.53, -.59, .24, -.22, -.79),
              "fugue": (-.40, -.77, .71, .29, -.79),
              "after": (.56, -.61, -.11, .23, -.79)}
    if piece not in layout:
        raise ValueError(f"Unknown registration {piece!r}")
    frames = round(float(duration)*SR)
    data = np.asarray(list(notes), dtype=np.float64)
    if frames <= 0 or frames >= 2**31 - SR*10 or data.ndim != 2 or data.shape[1] != 7:
        raise ValueError("Expected a positive duration and seven fields per note")
    part, on, off, midi, cents, vel, bar = data.T
    if (not np.all(np.isfinite(data)) or
            np.any((part < 0) | (part > 4) | (part != np.floor(part))) or
            np.any((midi < 0) | (midi > 127) | (abs(cents) > 1200)) or
            np.any((on < 0) | (off <= on) | (off > (frames+.51)/SR))):
        raise ValueError("Invalid pitch, timing or voice for the positive")
    data = np.ascontiguousarray(data[np.lexsort((off, midi, part, on))])
    n = int(part.max()) + 1
    direct = [np.zeros(frames, np.float32) for _ in range(n)]
    pointers = (_FP*n)(*(line.ctypes.data_as(_FP) for line in direct))
    _pipes()(data.ctypes.data_as(C.POINTER(C.c_double)), len(data),
             frames, list(layout).index(piece), pointers)
    stems = []
    for i in range(n):
        stems.append(_room(direct[i], layout[piece][i], i))
        direct[i] = None
    full = sum(stems)
    peak = max(float(full.max()), -float(full.min()))
    if not math.isfinite(peak) or peak == 0:
        raise ArithmeticError("No finite signal from the positive")
    for stem in stems:
        stem *= .8/peak
    return stems
