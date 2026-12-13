"""The three performances. The only source of written notes is the pair of parts."""

from pathlib import Path
import math, sys, json
import numpy as np
from scipy.interpolate import PchipInterpolator
from desk import load
from loom import HERE, look, part
from canon import setup, THEME

sys.path.insert(0, str(HERE.parent / "third"))
import recital as r

# quarter, metronome, weight of the line. Pulse is integrated, not reset at the bars.
ARCS = dict(
    p=[
        (0, 78, 52),
        (5, 84, 60),
        (8, 79, 55),
        (12, 83, 59),
        (16, 88, 63),
        (19, 85, 57),
        (23, 79, 52),
        (26, 83, 56),
        (31, 86, 61),
        (33, 83, 66),
        (35.8, 71, 47),
        (37, 75, 47),
        (40, 81, 50),
        (44, 85, 58),
        (49, 88, 60),
        (52, 82, 53),
        (55, 74, 52),
        (56, 72, 47),
        (61, 82, 56),
        (65, 86, 63),
        (67, 85, 67),
        (71.8, 75, 49),
        (75, 79, 52),
        (79, 84, 58),
        (84, 88, 62),
        (90, 90, 66),
        (94, 84, 57),
        (96, 72, 49),
        (100, 73, 51),
        (102, 71, 55),
        (105, 69, 48),
        (108, 62, 44),
        (109.7, 55, 41),
        (110, 63, 44),
        (114, 77, 49),
        (118, 83, 58),
        (122, 87, 65),
        (126, 89, 65),
        (131, 82, 72),
        (133, 78, 64),
        (135, 81, 58),
        (137, 78, 60),
        (139, 71, 52),
        (140, 62, 51),
        (144, 49, 42),
    ],
    f=[
        (0, 108, 58),
        (5, 113, 61),
        (8, 109, 55),
        (10, 112, 58),
        (14, 117, 60),
        (17, 112, 60),
        (22, 116, 65),
        (24, 112, 55),
        (29, 119, 60),
        (33, 121, 66),
        (36, 107, 49),
        (39, 109, 52),
        (44, 114, 61),
        (49, 116, 63),
        (53, 111, 57),
        (56, 102, 47),
        (61, 111, 54),
        (66, 117, 63),
        (69, 115, 66),
        (72, 106, 53),
        (76, 108, 50),
        (80, 111, 56),
        (85, 116, 62),
        (90, 120, 66),
        (95, 111, 56),
        (96, 106, 52),
        (100, 102, 57),
        (102, 95, 65),
        (105, 101, 57),
        (108, 93, 51),
        (109.8, 84, 47),
        (111.5, 97, 46),
        (115, 106, 53),
        (120, 112, 58),
        (124, 113, 63),
        (127, 117, 67),
        (130, 116, 70),
        (132, 110, 62),
        (136, 113, 64),
        (139, 100, 58),
        (140, 87, 52),
        (143, 78, 45),
        (144, 69, 41),
    ],
    t=[
        (0, 92, 50),
        (6, 96, 56),
        (10, 92, 52),
        (16, 96, 58),
        (21, 101, 62),
        (24, 95, 54),
        (29, 102, 59),
        (33, 105, 65),
        (36, 88, 49),
        (40, 92, 52),
        (45, 97, 59),
        (48, 100, 61),
        (53, 94, 57),
        (56, 84, 46),
        (61, 93, 55),
        (66, 100, 62),
        (68, 98, 64),
        (72, 87, 49),
        (77, 93, 51),
        (82, 99, 57),
        (89, 104, 66),
        (92, 102, 63),
        (95.5, 92, 53),
        (96, 85, 48),
        (100, 84, 55),
        (102, 79, 59),
        (105, 85, 53),
        (108, 77, 46),
        (109.7, 65, 41),
        (110, 72, 44),
        (112, 84, 47),
        (117, 94, 53),
        (121, 98, 58),
        (126, 102, 65),
        (130.8, 98, 70),
        (132, 94, 63),
        (136, 96, 64),
        (138, 91, 60),
        (139.6, 77, 53),
        (140, 74, 50),
        (143, 61, 44),
        (144, 52, 42),
    ],
)
INDEX = dict(p=[0, 4], f=[1, 2, 3], t=list(range(5)))
TITLES = dict(p="Prelude in C major", f="Fugue in C major", t="The Third Hearing")


def mark(V):
    # Absolute quarter, global staff, caption, length in quarters
    m = [(0, 0, "Canto", 4), (110, 0, "Canto", 4)]
    for q, i, x in [
        (0.5, 2, "Subject"),
        (8.5, 1, "Answer"),
        (16.5, 3, "Bass"),
        (124.5, 1, "Return"),
        (132.5, 2, "Alto"),
    ]:
        m.append((q, i, x, 7.0))
        add = {0.5: 0, 8.5: 7, 16.5: -12, 124.5: 12, 132.5: 0}[q]
        for t, d, p in part(THEME):
            assert (int(4 * q - 2 + t), d, p + add) in V[i], (q, i, t, d, p)
    for j, key in enumerate([-5, 5, 0]):
        at = 144 * (1 + j)
        times = []
        for i, voice in enumerate(setup(j, key), 1):
            for t, d, p in voice:
                assert (at + t, d, p) in V[i], (j, i, t, d, p)
            slow = voice[0][1] == 4
            if not slow:
                times.append(voice[0][0])
            inv = voice[1][2] < voice[0][2]
            q = (at + voice[0][0]) / 4
            m.append(
                (
                    q,
                    i,
                    ("Augmentation" if slow else "Subject") + (" inverted" if inv else ""),
                    14 if slow else 7,
                )
            )
        assert abs(times[1] - times[0]) == [12, 10, 2][j]
    assert [p for t, d, p in V[0] if t < 16] == [p for t, d, p in V[0] if 440 <= t < 456]
    return m


def perform(k, V, marks):
    staves = INDEX[k]
    voices = [[(t / 4, d / 4, p) for t, d, p in V[i]] for i in staves]
    shape = np.array(ARCS[k])
    speed, volume = (PchipInterpolator(shape[:, 0], f) for f in shape.T[1:])
    clock = [0.0]
    for j in range(288):
        u = j * 0.5 + 0.25
        lift = math.cos((u + 0.18) * math.tau / (6 if k == "p" else 4))
        clock.append(clock[-1] + 30 / (float(speed(u)) * (1 - 0.015 * lift)))

    def seconds(x):
        return float(np.interp(x * 2, np.arange(289), clock))

    tune = r.temperament_offsets("bach-lehman")
    perf = []
    spells = []
    for idx, i in enumerate(staves):
        outside = i in (0, 4)
        voice = voices[idx]
        for n, (q, d, p) in enumerate(voice):
            if q >= 90 and p % 12 in (1, 3, 8):
                spells.append([q, idx, {1: "des", 3: "ees", 8: "aes"}[p % 12]])
            prev = voice[n - 1] if n else (-8, 0, p)
            nxt = voice[n + 1] if n + 1 < len(voice) else (150, 0, p)
            beat = q % (6 if outside else 4)
            off = q % 1
            # The second half in the sarabande carries weight. The small
            # upbeats of the fugue tug the other way.
            accent = (
                [2.2, 0, 3.1, -1, 0.7, -1][int(beat)]
                if outside
                else [2.4, -0.5, 1, -1.3][int(beat)]
            )
            if off:
                accent = -1.8 if off == 0.5 else -2.6
            start = [(q - a, x, l) for a, f, x, l in marks if f == i and a <= q < a + l]
            lead = 0.0
            if start:
                age, label, length = start[-1]
                slow = length > 9
                lead = (5.4 if slow else 3.9) + (0.7 if k == "t" else 0)
                if age == 0:
                    lead += 1.6
                if age in ([1, 9] if slow else [0.5, 4.5]):
                    lead += 2.1
                if age / length > 0.73:
                    lead *= 0.67
                if label == "Canto":
                    lead = 4.6 if age == 0 else 1
            # Balance from the counterpoint. On the second page the quick
            # voices withdraw for the long notes, then come back out in turn.
            color = [3, 1.5, 0, 0.5, -3.3][i]
            if k == "t":
                color += [-3, -1.3, -0.8, -0.65, -2][i]
                if 35.5 <= q < 52 or 72 <= q < 88 or 109 <= q < 124:
                    if outside:
                        color -= 3.8
                    if i == 3 and q >= 109:
                        color += 2
                if 95.5 <= q < 109 and i in (0, 4):
                    color += 2.3
                if 110 <= q < 112 and i == 0:
                    color += 6
                if 124 <= q < 132:
                    color += [0.8, 1, -1, -1, -0.6][i]
                if 132 <= q < 140 and i == 2:
                    color += 3
            if (
                k == "p"
                and (10 <= q < 17 or 38 <= q < 50 or 68 <= q < 78 or 97 <= q < 109)
                and i == 4
            ):
                color += 3.8
            if 140 <= q:
                color -= 1 if i in (1, 3) else 0
            if p < 40:
                color -= 2
            if p >= 80:
                color -= 1.7
            arch = min(1.8, max(-1.8, (2 * p - prev[2] - nxt[2]) * 0.22))
            gap = nxt[0] - q - d
            step = abs(nxt[2] - p)
            vel = float(volume(q)) + accent + lead + color + arch + min(2.4, (d - 0.5) * 2.1)
            if gap > 0 and q + d < 144:
                vel -= 1.5
            velocity = int(max(34, min(82, round(vel))))
            legato = gap == 0 and step <= 2
            gate = 0.99 if legato else (0.888 if outside else 0.852)
            if d <= 0.5 and step > 4 and not gap:
                gate -= 0.087
            if d >= 1:
                gate = max(0.965, gate)
            if i == 4 and d < 1:
                gate -= 0.11
            if i == 4 and p < 40:
                gate -= 0.075
            if d == 0.25:
                gate = max(0.913, gate)
            if gap > 0:
                gate = min(0.935, gate)
            if q + d == 144:
                gate = 1.0
            onset = seconds(q) + max(0, 0.0034 * (4 - i) + 0.002 * arch - 0.00095 * lead)
            release = onset + gate * (seconds(q + d) - seconds(q))
            perf.append(
                [
                    onset,
                    release,
                    p,
                    velocity,
                    tune[p % 12],
                    0,
                    1,
                    0,
                    0.04 * lead,
                    idx,
                    q,
                    int(bool(start)),
                    d,
                ]
            )
    perf.sort()
    last = {}
    for row in perf:
        t, z, p = row[:3]
        if p in last:
            before = last[p]
            before[1] = min(before[1], t - 0.02)
            assert before[1] - before[0] > 0.06
        last[p] = row
    entries = sorted((q, staves.index(i), label) for q, i, label, length in marks if i in staves)
    return dict(
        voices=voices,
        clock=clock,
        performance=perf,
        title=TITLES[k],
        meter=[3, 2] if k == "p" else [4, 4],
        bpm=ARCS[k][0][1],
        entries=entries,
        seconds=clock[-1] + 3.3,
        spells=spells,
        pedal=[[143.04, 144, 0.67]],
    )


def main(out, keys):
    V = load()
    assert len(part(THEME)) == 18
    marks = mark(V)
    for ii in INDEX.values():
        assert all(max(t + d for t, d, p in V[i]) <= 576 for i in ii)
        assert not look([v if i in ii else [] for i, v in enumerate(V)])
    out.mkdir(parents=True, exist_ok=True)
    for k in "pft":
        w = perform(k, V, marks)
        (out / (k + ".json")).write_text(json.dumps(w, ensure_ascii=False, indent=1))
        print(k, len(w["performance"]), round(w["seconds"], 2), flush=True)
        if k not in keys:
            continue
        a = dict(
            p="01" + k,
            voices=list(map(str, INDEX[k])),
            scoreTime=w["clock"][-1],
            seconds=w["seconds"],
            clock=w["clock"],
            room=[0.18, 1.52],
            end=144,
            meter=6 if k == "p" else 4,
            pedal=w["pedal"],
            ring=[],
            notes=w["performance"],
            title=w["title"],
            cues=[],
        )
        r.sound.make("01" + k, "P", performance=a, folder=out / "audio")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2] if len(sys.argv) > 2 else "pft")
