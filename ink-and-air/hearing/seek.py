import find, stretto
from loom import *


def variant(text):
    def form(x=0, direction=1, mult=1, at=0):
        return [
            (at + t * mult, d * mult, stretto.pitch(x + direction * stretto.deg(p)))
            for t, d, p in part(text)
        ]

    best = find.search(form)
    results = []
    for cost, pattern in best[:15]:
        voices = [form(*p) for p in pattern]
        when = max(min(q for q, d, p in v) for v in voices)
        until = min(max(t + d for t, d, p in v) for v in voices)
        triads = 0
        z = grid(voices)
        for t in range(when, until):
            val = [v for v in sl(z, t) if v]
            if len(val) != 3:
                continue
            intervals = set((p - val[-1]) % 12 for p in val[:-1])
            if intervals in [{4, 7}, {3, 7}, {3, 8}, {4, 9}, {3, 9}]:
                triads += 1 + (t % 4 == 0) * 2
            elif t % 4 == 0 and not intervals <= {0, 3, 4, 7, 8, 9}:
                cost += 5
            elif len(intervals) == 1:
                cost += 0.6
        results.append((round(cost - triads * 0.45, 2), pattern, text, triads))
    return results


if __name__ == "__main__":
    import multiprocessing as mp

    heads = [
        "r2g,2e3d cb,cd e2g,2",
        "r2g,2e3d cb,cd e2c2",
        "r2g,2e3d cb,cd e2e,2",
        "r2g,2e3d c2b,cd e2g,2",
        "r2g,2e3d cb,cd e2r2",
        "r2g,2e3d cdcb, c2g,2",
        "r2g,2e3d ceag fedc",
        "r2g,2e3d cb,cd e3g,",
        "r2g,2e3d c2b,a, g,2c2",
    ]
    tails = [
        "a,2f3edc b,3a,b,cdb,c4",
        "a,2f3edc b,2g,2 d3b,c4",
        "a,2f3edc b,2d2 g,2b,2 c4",
        "a,2f3edc b,2g,2 b,cd b,c4",
        "a,2f3edc b,4d4c4",
        "a,2f3edc b,a,b,c d2b,2 c4",
        "a,2f3edc b,2d2 g,4c4",
        "a,2f3edc b,2d2 g,2r2c4",
        "a,2f3edc b,2 g,2 _2a,b,c4",
        "a,2f3edc b,4 r2g,2c4",
        "a,2f3edc b,a,b,c d4c4",
        "a,2f3edc b,g,a,b,c2b,2 c4",
        "a,2f3edc b,cdb, g,2f2 e4",
        "a,2f3edc b,2g,2 f2d2 e4",
        "a,2f3edc b,a,b,c d2f2 e4",
        "a,2f3edc b,2e2 _2 d2 e4",
        "a,2f3edc b,2 d3c b,a, g,4",
        "a,2f3edc b,2d2 _2cb, c4",
        "a,2f3edc b,2e2 d3c c4",
        "a,2f3edc b,2g,2 c3d e4",
        "a,2f3edc b,cd e f2 d2 e4",
        "a,2f3edc b,2g,2 c3b, c4",
        "a,2f3edc b,g,a,b, cde f g4",
        "a,2f3edc b,2r2 d2b,2 c4",
        "a,2f3edc b,2d2 f3d e4",
        "a,2f3edc b,cde d2r2 c4",
        "a,2f3edc b,g,a,b, c2d2 e4",
        "a,2f3edc b,2 r2 g,2 f2 e4",
        "a,2f3edc b,2g,2 _2 f2 e4",
        "a,2f3edc b,2g,2 _2d2 c4",
    ]
    with mp.Pool(4) as pool:
        sols = sum(
            pool.map(
                variant,
                [h + " " + t for h in heads for t in tails if part(h + " " + t)[-1][0] == 32],
            ),
            [],
        )
    import json
    from canon import plans, THEME
    import sys

    results = sorted(sols)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(results))
    print("Shortlist", len(results))
    for plan in plans:
        rank = next(
            j for j, s in enumerate(results) if list(s[1]) == plan and s[2] == THEME + " c4"
        )
        print("Rank", rank + 1, results[rank])
