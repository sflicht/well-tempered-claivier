"""What tools/render_grand.py and tools/render_spatial.py --grand share: the sample bank, the
clock sidecar written next to every grand render, and MP3 encoding.

Clock sidecar.  A grand performance has rubato, so its audio time is not the score's tempo-map
time.  Next to every MP3 made from a performance, <name>.clock.json holds

    {"step_quarters": 0.5, "seconds": [s_0, s_1, ...]}

where s_k is the time in the MP3 (seconds from its first sample, lead-in included) at which
score position k * 0.5 quarters falls, from 0 to the end of the score.  The listening app reads
exactly this format; keep it.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STEP_QUARTERS = 0.5
CREDIT = 'Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0); performance after Astra\'s Cantabile'


def ensure_bank(bank=None) -> Path:
    """The decoded sample bank; fetch (SHA-256 checked) and decode it on first use."""
    import grand
    bank = Path(bank or grand.BANK)
    cache = bank / 'cache'
    if not ((bank / 'measurements.json').exists() and cache.is_dir() and len(list(cache.glob('*.f32'))) >= 207):
        print(f'Installing the Salamander grand samples in {bank} (about 30 MB to fetch, 750 MB decoded) ...',
              file=sys.stderr, flush=True)
        subprocess.run([sys.executable, str(HERE / 'fetch_grand.py'), str(bank)], check=True)
        subprocess.run([sys.executable, str(HERE / 'fetch_grand.py'), str(bank), '--check'], check=True)
        import cache as decoder
        decoder.decode(bank)
    return bank


def clock_path(mp3) -> Path:
    """renders/fugue.mp3 -> renders/fugue.clock.json"""
    mp3 = Path(mp3)
    return mp3.with_name(mp3.name[:-len(mp3.suffix)] + '.clock.json')


def clock_seconds(perf, lead_in=0.0):
    return [round(lead_in + float(s), 4) for s in perf['clock']]


def write_clock(mp3, perf, lead_in=0.0) -> Path:
    path = clock_path(mp3)
    path.write_text(json.dumps({'step_quarters': STEP_QUARTERS, 'seconds': clock_seconds(perf, lead_in)},
                               separators=(',', ':')) + '\n')
    return path


def encode_mp3(y, path, rate, title='', comment=CREDIT, bitrate='192k'):
    """y: float array (frames, 2) in [-1, 1] -> MP3 (libmp3lame), with title and credit tags."""
    import numpy as np
    assert y.ndim == 2 and y.shape[1] == 2 and np.isfinite(y).all()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tags = ['-metadata', 'artist=The Well-Tempered clAIvier', '-metadata', 'album=The Well-Tempered clAIvier',
            '-metadata', 'title=' + title, '-metadata', 'comment=' + comment]
    subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'f32le', '-ac', '2',
                    '-ar', str(rate), '-i', '-', *tags, '-codec:a', 'libmp3lame', '-b:a', bitrate, str(path)],
                   input=np.ascontiguousarray(y, dtype='<f4').tobytes(), check=True)
    return path
