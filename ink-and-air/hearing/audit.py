"""Check the claims in One eighth apart directly against the two editions."""

import json
from pathlib import Path
from collections import Counter
import subprocess
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "cycle/01-c-major"


def events(line, a, b):
    return [(n["t"] - a, n["d"], n["p"]) for n in line["events"] if a <= n["t"] < b]


def published():
    p = json.loads((OLD / "prelude-notation.json").read_text())["voices"]
    f = json.loads((OLD / "fugue.json").read_text())
    first = events(f["voices"][0], 3.5, 11.5)
    assert len(first) == 19
    assert [(2 * t, 2 * d, y + 12) for t, d, y in first] == events(p[0], 195, 211)
    actual = json.loads((OLD / "prelude.json").read_text())["voices"]

    def passage(a, b):
        return Counter(
            (n["t"] - a, n["d"], n["p"], n.get("v"), n.get("gate"))
            for v in actual
            if "cantus" not in v["name"].lower()
            for n in v["events"]
            if a <= n["t"] < b
        )

    a, b = passage(0, 16), passage(196, 212)
    assert a == b and sum(a.values()) == 64
    ladder = [x for x in f["subject_entries"] if x["label"][0] == "R" and x["label"][1].isdigit()]
    assert len(ladder) == 16
    gaps = [(y["t"] - x["t"]) * 2 for x, y in zip(ladder[::2], ladder[1::2])]
    assert gaps == [8, 7, 7, 5, 4, 3, 2, 1]  # six is measured head to head. Its pickup is omitted.
    assert all((0, d, g) in events(v, 146, 147) for v, d, g in zip(f["voices"], [1, 0.5], [91, 55]))
    print("Published • 64 returning notes, complete 19-note augmentation and eight rungs")


def current(root):
    p, f, t = [json.loads((root / (k + ".json")).read_text()) for k in "pft"]
    assert t["voices"] == p["voices"][:1] + f["voices"] + p["voices"][1:]
    for w in [p, f, t]:
        expected = Counter((i, q, d, y) for i, v in enumerate(w["voices"]) for q, d, y in v)
        assert expected == Counter((r[9], r[10], r[12], r[2]) for r in w["performance"])
        assert all(
            sum(1 for i in w["voices"] for a, b, r in i if a <= q < a + b and r == y) == 1
            for _, q, d, y in expected
        )

    def sonority(w, q):
        return [next((y for a, d, y in line if a <= q < a + d), None) for line in w["voices"]]

    assert sonority(p, 110) == [76, None]
    assert sonority(t, 110) == [76, 67, 60, 52, None]
    assert sonority(t, 110.5) == [76, 67, 60, 52, 36]
    assert [row[:3] for row in p["voices"][0][:4]] == [
        [q - 110, d, y] for q, d, y in p["voices"][0] if 110 <= q < 114
    ]
    onsets = Counter(q for line in f["voices"] for q, d, y in line)
    abc = Counter(v for q, v in onsets.items() if all(sonority(f, q)))
    print("Three parts striking together", abc[3], "of", sum(abc.values()))
    print("New •", *(len(x["performance"]) for x in [p, f, t]), "attacks")
    for src, c, spans in [
        (OLD / "renders/prelude.mp3", lambda q: q * 60 / 70, [(76, 80), (144, 148), (192, 196)]),
        (OLD / "renders/fugue.mp3", lambda q: q * 60 / 104, [(72, 84), (144, 152), (152, 164)]),
        (
            root / "audio/01t-P.flac",
            lambda q: t["clock"][2 * q],
            [(108, 112), (128, 132), (140, 144)],
        ),
    ]:
        pcm = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(src),
                "-ac",
                "2",
                "-ar",
                "44100",
                "-f",
                "f32le",
                "-",
            ]
        )
        samples = np.frombuffer(pcm, "<f4").reshape(-1, 2)
        print(
            src.name,
            "stereo RMS dBFS",
            *[
                round(
                    float(
                        10
                        * np.log10(np.mean(samples[round(c(a) * 44100) : round(c(b) * 44100)] ** 2))
                    ),
                    2,
                )
                for a, b in spans
            ]
        )


if __name__ == "__main__":
    published()
    current(Path(sys.argv[1]))
