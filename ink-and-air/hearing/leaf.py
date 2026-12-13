"""Score examples and the two synchronized stems for the closing pages."""

from pathlib import Path
import sys, json, shutil, subprocess
import numpy as np
import fitz
from play import r, HERE
from album import CREDIT, FF


def build(root):
    site = root / "hearing"
    shutil.copytree(HERE / "web", site, dirs_exist_ok=True)
    for name in ["timing.js", "The-Third-Hearing.pdf"]:
        shutil.copy2(root / name, site / name)
    shutil.copy2(root / "The-Third-Hearing.mp3", site / "album.mp3")
    shelf = HERE.parents[1] / "cycle/01-c-major/renders"
    for score, n, rect, name in [
        (shelf / "prelude-score.pdf", -1, (28, 185, 570, 384), "home"),
        (shelf / "fugue.pdf", 1, (35, 602, 570, 696), "ladder"),
        (root / "The-Third-Hearing.pdf", 3, (12, 76, 598, 237), "sixths"),
        (root / "The-Third-Hearing.pdf", 10, (12, 429, 598, 732), "knot"),
    ]:
        with fitz.open(score) as d:
            d[n].get_pixmap(matrix=fitz.Matrix(3, 3), clip=fitz.Rect(rect)).save(
                site / (name + ".png")
            )
    w = json.loads((root / "t.json").read_text())
    # Both stereo stems have the articulation, voicing, pulse and temperament
    # of III. Only the fader moves. No time-stretching of the solo recordings.
    stems = []
    rate = r.sound.R
    for parts in [[0, 4], [1, 2, 3]]:
        a = dict(
            p="01t",
            voices=list("ABCDE"),
            scoreTime=w["clock"][-1],
            seconds=w["seconds"],
            clock=w["clock"],
            room=[0.18, 1.52],
            end=144,
            meter=4,
            pedal=w["pedal"],
            ring=[],
            title=w["title"],
            cues=[],
            notes=[n for n in w["performance"] if n[9] in parts],
        )
        y = r.sound.sound("01t", a, "P")
        stems.append(y[round(w["clock"][192] * rate) :].copy())
    gain = min(
        0.8 / max(float(np.max(abs(y))) for y in [*stems, sum(stems)]),
        0.076 / r.sound.level(sum(stems)),
    )
    for audio, name in zip(stems, ["outer", "inner"]):
        audio[:640] *= np.linspace(0, 1, 640)[:, None]
        audio[-rate:] *= np.linspace(1, 0, rate)[:, None]
        subprocess.run(
            [
                *FF,
                "-f",
                "f32le",
                "-ar",
                str(rate),
                "-ac",
                "2",
                "-i",
                "pipe:0",
                "-b:a",
                "224k",
                "-metadata",
                "comment=" + CREDIT,
                site / (name + ".mp3"),
            ],
            input=np.asarray(audio * gain, dtype="<f4").tobytes(),
            check=True,
        )
    print("Web edition at", site)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
