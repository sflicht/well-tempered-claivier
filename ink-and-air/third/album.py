"""Assemble the continuous recital and the four sets of individual parts.

Run after recital.py. Derive every offset from FLAC sample counts, retaining
the recorded decays. Only ID3 chapter storage rounds to milliseconds.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from textwrap import fill
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

import numpy as np

from recital import BANK, CODES, OUT, data

RATE = 44100
ALBUM = 'The Last Watch'
ARTIST = 'OpenAI Codex for Sam'
CREDIT = ('Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0 '
          'https://creativecommons.org/licenses/by/3.0/ · '
          'https://archive.org/details/SalamanderGrandPianoV3 · '
          'Retuned, voiced, mixed and reverberated for this recording.')
MP3 = 'The-Last-Watch.mp3'
PARTS = 'The-Last-Watch-Parts.zip'
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']


@dataclass(frozen=True)
class Track:
    number: int
    code: str
    title: str
    note: str
    source: Path
    start: int
    end: int
    md5: str

    @property
    def stem(self):
        return f'{self.number:02} {self.title}'


def programme(codes=CODES):
    start = 0
    tracks = []
    for number, code in enumerate(codes, 1):
        cat = data('catalogue', code)
        source = OUT/'audio'/f'{code}-P.flac'
        assert (OUT/'engraving'/f'W{code}.ok').exists(), code
        with source.open('rb') as f:
            header = f.read(42)
        assert header[:4] == b'fLaC' and header[4] & 127 == 0, code
        info = int.from_bytes(header[18:26], 'big')
        assert info >> 36 == (RATE << 8 | 1 << 5 | 15), code  # 44.1 kHz stereo, s16
        frames = info & ((1 << 36) - 1)
        assert frames == round(cat['seconds'] * RATE), code
        title = f"{cat['label']} in {cat['key']} · {cat['title']}"
        tracks.append(Track(number, code, title, cat['note'], source, start,
                            start + frames, header[26:42].hex()))
        start += frames
    return tracks


def metadata(title, number=None, album=ALBUM, total=len(CODES)):
    fields = dict(title=title, artist=ARTIST, album=album, album_artist=ARTIST,
                  composer=ARTIST, genre='Classical', comment=CREDIT)
    if number is not None:
        fields['track'] = f'{number}/{total}'
    return [a for k, v in fields.items() for a in ('-metadata', f'{k}={v}')]


def inspect(path):
    raw = sp.check_output(['ffprobe', '-v', 'error', '-of', 'json',
                           '-show_chapters', '-show_streams', '-show_format', path])
    return json.loads(raw)


def encode(tracks, folder, name=MP3, album=ALBUM):
    # Concatenate decoded sample streams before encoding so there is only
    # one encoder delay and one end padding allowance in the entire file.
    meta = folder/'chapters.ffmeta'
    with meta.open('w', encoding='utf-8') as f:
        print(';FFMETADATA1', file=f)
        for t in tracks:
            print(f'[CHAPTER]\nTIMEBASE=1/{RATE}\nSTART={t.start}\nEND={t.end}\ntitle={t.title}', file=f)
    inputs = [a for t in tracks for a in ('-i', t.source)]
    count = len(tracks)
    graph = ''.join(f'[{i}:a:0]' for i in range(count)) + f'concat=n={count}:v=0:a=1[recital]'
    path = folder/name
    sp.run([*FF, *inputs, '-f', 'ffmetadata', '-i', meta,
            '-filter_complex', graph, '-map', '[recital]', '-map_metadata', str(count),
            '-map_chapters', str(count), *metadata(album, album=album),
            '-c:a', 'libmp3lame', '-b:a', '256k', path], check=True)
    desc = inspect(path)
    assert desc['streams'][0]['bit_rate'] == '256000'
    assert desc['format']['tags']['comment'] == CREDIT
    for ch, t in zip(desc['chapters'], tracks, strict=True):
        assert ch['tags']['title'] == t.title, ch
        for key, frame in (('start', t.start), ('end', t.end)):
            assert ch[key] == round(frame * 1000 / RATE), (ch, frame)

    # Decode as float so an overshoot above full scale cannot be hidden
    # by 16-bit saturation. Check the gapless duration to a single frame.
    peak = frames = 0
    with sp.Popen([*FF, '-i', path, '-f', 'f32le', '-'], stdout=sp.PIPE) as proc:
        while buf := proc.stdout.read(1024 * 1024):
            y = np.frombuffer(buf, dtype='<f4')
            assert np.isfinite(y).all()
            peak = max(peak, abs(y).max())
            frames += len(y) // 2
        assert proc.wait() == 0
    assert frames == tracks[-1].end, (frames, tracks[-1].end)
    assert 0 < peak < 1, peak
    print(f'{len(tracks)} chapters, {frames:,} frames, {frames/RATE:.3f} s, '
          f'decoded peak {20*np.log10(peak):.2f} dBFS', flush=True)


def readme(tracks, album=ALBUM, subtitle='The Well-Tempered clAIvier · XVII–XXIV'):
    lines = [album.upper(), subtitle, '',
             f'{len(tracks)} original keyboard pieces composed with OpenAI Codex for Sam',
             'in homage to J. S. Bach. Each pair shares a key and a musical idea.',
             'The times below mark the starts in the continuous recording.', '']
    for t in tracks:
        m, s = divmod(round(t.start/RATE), 60)
        lines.extend([f'{m:02}:{s:02}   {t.stem}',
                      fill(t.note, width=76, initial_indent='        ', subsequent_indent='        '), ''])
    lines.append("""PLAYING AND EDITING

FLAC holds the complete piano performances at 44.1 kHz, 16-bit stereo.
Play the tracks in number order with gapless playback and crossfade off.

MIDI gives each voice its own track. Keep all channels separate, including
the channels within a track. Set pitch bend to ±2 semitones if your player
ignores the range messages. The bends carry the Bach–Lehman temperament.
A player that merges channels can bend held notes out of tune. The piano
samples, room sound and release tails belong to the audio files.

MusicXML is for importing the written parts into a notation editor. The
LilyPond files engrave one staff per voice. Use the separate MIDI files
for the performed timing, articulation and tuning.

PIANO AND RIGHTS

Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0.
https://creativecommons.org/licenses/by/3.0/
The samples were retuned, voiced, mixed and reverberated for these pieces.
See bank/CREDITS.txt for the original sources and recording details.
The sample licence applies to the piano samples. No separate redistribution
licence has been specified here for the original works or performances.
""")
    return '\n'.join(lines)


def bundle(tracks, folder, name=PARTS, album=ALBUM, subtitle='The Well-Tempered clAIvier · XVII–XXIV'):
    path = folder/name
    with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('README.txt', readme(tracks, album, subtitle))
        z.write(BANK/'CREDITS.txt', 'bank/CREDITS.txt')
        for t in tracks:
            tagged = folder/f'{t.code}.flac'
            sp.run([*FF, '-i', t.source, '-map', '0:a:0', '-map_metadata', '-1',
                    '-c:a', 'copy', *metadata(t.title, t.number, album, len(tracks)), tagged], check=True)
            tags = inspect(tagged)['format']['tags']
            assert (tags['title'], tags['album'], tags['comment']) == (t.title, album, CREDIT)
            # Verify all decoded samples against the source STREAMINFO digest.
            digest = sp.check_output([*FF, '-i', tagged, '-c:a', 'pcm_s16le',
                                      '-f', 'hash', '-hash', 'md5', '-'], text=True)
            assert digest.strip() == 'MD5=' + t.md5, t.code
            z.write(tagged, f'FLAC/{t.stem}.flac', compress_type=ZIP_STORED)
            tagged.unlink()
            z.write(OUT/'parts'/f'{t.code}.mid', f'MIDI/{t.stem}.mid')
            z.write(OUT/'parts'/f'{t.code}.musicxml', f'MusicXML/{t.stem}.musicxml')
            z.write(OUT/'engraving'/f'W{t.code}.ly', f'LilyPond/{t.stem}.ly')
    with ZipFile(path) as z:
        assert len(z.namelist()) == len(tracks)*4 + 2 and z.testzip() is None
    print(f'{len(tracks)} FLAC checksums and archive CRCs verified', flush=True)


def main():
    tracks = programme()
    with TemporaryDirectory(dir=OUT) as work:
        folder = Path(work)
        bundle(tracks, folder)
        encode(tracks, folder)
        for name in (MP3, PARTS):
            out = (folder/name).replace(OUT/name)
            print(f'{out}  {out.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
