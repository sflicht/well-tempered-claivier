"""Assemble The Third Hearing after engraving. Run python album.py OUTPUT.

Only the recital adds the two silences. Each chapter and its player interval
include the silence following that reading. The clocks and individual FLACs
stay relative to their own first samples, with their original release tails.
"""

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

import numpy as np

HERE = Path(__file__).resolve().parent
STEM = "The-Third-Hearing"
ALBUM = "The Third Hearing"
BY = "OpenAI Codex for Sam"
CREDIT = (
    "Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0 "
    "https://creativecommons.org/licenses/by/3.0/ · "
    "https://archive.org/details/SalamanderGrandPianoV3 · "
    "Retuned, voiced, mixed and reverberated for this recording."
)
RATE = 44100
FF = ["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-y"]


@dataclass(frozen=True)
class Reading:
    key: str
    title: str
    source: Path
    start: int
    stop: int
    gap: int
    digest: str


def programme(root, work):
    tracks, timing, cursor = [], {}, 0
    for key, title, pause in [("p", "Prelude", 2), ("f", "Fugue", 3.5), ("t", ALBUM, 0)]:
        source = root / "audio" / f"01{key}-P.flac"
        with source.open("rb") as f:
            header = f.read(42)
        assert header[:4] == b"fLaC" and header[4] & 127 == 0, source
        info = int.from_bytes(header[18:26], "big")
        assert info >> 36 == (RATE << 8 | 1 << 5 | 15), source  # 44.1 kHz stereo s16
        frames = info & ((1 << 36) - 1)
        data = json.loads((root / f"{key}.json").read_text())
        assert frames == round(data["seconds"] * RATE), source
        clock = data["clock"]
        assert clock[0] == 0 and clock[-1] <= data["seconds"]
        assert all(x < y for x, y in zip(clock, clock[1:]))
        gap = round(pause * RATE)
        span = frames + gap
        timing[key] = dict(clock=clock, seconds=span / RATE, start=cursor / RATE)
        tracks.append(Reading(key, title, source, cursor, cursor + span, gap, header[26:42].hex()))
        cursor += span
    (work / "timing.js").write_text(
        "window.score=" + json.dumps(timing, allow_nan=False, separators=(",", ":")) + ";\n"
    )
    return tracks


def tags(title, number=None):
    fields = dict(
        title=title,
        album=ALBUM,
        artist=BY,
        album_artist=BY,
        composer=BY,
        genre="Classical",
        comment=CREDIT,
    )
    if number:
        fields["track"] = f"{number}/3"
    return [x for k, v in fields.items() for x in ("-metadata", f"{k}={v}")]


def encode(tracks, work):
    meta = work / "chapters.ffmeta"
    with meta.open("w", encoding="utf-8") as f:
        print(";FFMETADATA1", file=f)
        for t in tracks:
            print(
                f"[CHAPTER]\nTIMEBASE=1/{RATE}\nSTART={t.start}\nEND={t.stop}\ntitle={t.title}",
                file=f,
            )
    # Pad in PCM samples and encode once for the entire performance.
    graph = "".join(f"[{i}:a]apad=pad_len={t.gap}[{t.key}];" for i, t in enumerate(tracks) if t.gap)
    graph += "[p][f][2:a]concat=n=3:v=0:a=1[music]"
    inputs = [x for t in tracks for x in ("-i", t.source)]
    mp3 = work / (STEM + ".mp3")
    sp.run(
        [
            *FF,
            *inputs,
            "-f",
            "ffmetadata",
            "-i",
            meta,
            "-filter_complex",
            graph,
            "-map",
            "[music]",
            "-map_metadata",
            "3",
            "-map_chapters",
            "3",
            *tags(ALBUM),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "256k",
            mp3,
        ],
        check=True,
    )
    desc = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_chapters", "-show_format", mp3]
        )
    )
    assert desc["format"]["tags"]["comment"] == CREDIT
    for t, chapter in zip(tracks, desc["chapters"], strict=True):
        assert chapter["tags"]["title"] == t.title
        for key, frame in [("start", t.start), ("end", t.stop)]:
            assert chapter[key] == round(frame * 1000 / RATE), chapter
        print(f"{t.title}   {t.start/RATE:.6f}–{t.stop/RATE:.6f} s")

    # Check the gapless length, decoded peaks and interior of each pause.
    pos = peak = 0
    with sp.Popen([*FF, "-i", mp3, "-f", "f32le", "-"], stdout=sp.PIPE) as proc:
        while buf := proc.stdout.read(1024 * 1024):
            y = np.frombuffer(buf, dtype="<f4").reshape(-1, 2)
            assert np.isfinite(y).all()
            peak = max(peak, np.max(np.abs(y)))
            for t in tracks:
                lo = max(0, t.stop - t.gap + RATE // 10 - pos)
                hi = min(len(y), t.stop - RATE // 10 - pos)
                if lo < hi:
                    assert np.max(np.abs(y[lo:hi])) < 1e-5, t.key
            pos += len(y)
        assert proc.wait() == 0
    assert pos == tracks[-1].stop and 0 < peak < 1, (pos, peak)
    print(f"{pos:,} stereo frames, decoded peak {20*np.log10(peak):.2f} dBFS")
    return mp3


def bundle(tracks, root, work):
    archive = work / (STEM + "-Parts.zip")
    with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=9) as z:
        z.write(root / (STEM + ".pdf"), STEM + ".pdf")
        z.write(work / "timing.js", "timing.js")
        credits = (HERE.parent / "cantabile/code/CREDITS.txt").read_text()
        z.writestr(
            "CREDITS.txt",
            ALBUM + " · The Well-Tempered clAIvier\n" + BY + "\n\n" + CREDIT + "\n\n" + credits,
        )
        if (HERE / "README.md").is_file():
            z.write(HERE / "README.md", "README.md")
        parts = sorted(p for p in (root / "parts").rglob("*") if p.is_file())
        assert parts, "Run engrave.py first"
        for part in parts:
            z.write(part, part.relative_to(root))
        for n, t in enumerate(tracks, 1):
            z.write(root / f"{t.key}.json", f"{t.key}.json")
            # Replace the inherited collection tags without touching the sound.
            tagged = work / f"{n:02}-{t.title.replace(' ', '-')}.flac"
            sp.run(
                [
                    *FF,
                    "-i",
                    t.source,
                    "-map",
                    "0:a:0",
                    "-map_metadata",
                    "-1",
                    "-c:a",
                    "copy",
                    *tags(t.title, n),
                    tagged,
                ],
                check=True,
            )
            check = sp.check_output(
                [*FF, "-i", tagged, "-c:a", "pcm_s16le", "-f", "hash", "-hash", "md5", "-"],
                text=True,
            )
            assert check.strip() == "MD5=" + t.digest, t.source
            z.write(tagged, "FLAC/" + tagged.name, compress_type=ZIP_STORED)
    with ZipFile(archive) as z:
        assert z.testzip() is None
        print(f"Three FLAC checksums and {len(z.namelist())} archive entries verified")
    return archive


def main(out):
    root = Path(out).resolve()
    with TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        tracks = programme(root, work)
        for item in [encode(tracks, work), bundle(tracks, root, work), work / "timing.js"]:
            item.replace(root / item.name)


if __name__ == "__main__":
    main(sys.argv[1])
