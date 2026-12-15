"""The Third Hearing. Working units are sixteenths. The parts are
written in lines of four quarters, including those that sing in three halves.
"""

import re
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = [72, 60, 60, 48, 36]


def part(s, base=60, t=0, limit=None):
    line = []
    for token in re.findall("[a-gA-Gr_][+^,-]*[0-9]*", s):
        letter = token[0]
        n = re.search("[0-9]+", token)
        d = int(n[0]) if n else 1
        if letter == "_":
            a, b, p = line[-1]
            line[-1] = a, b + d, p
        elif letter != "r":
            p = (
                base
                + "c d ef g a b".index(letter.lower())
                + 12 * (int(letter.isupper()) + token.count("^") - token.count(","))
                + token.count("+")
                - token.count("-")
            )
            line.append((t, d, p))
        t += d
    if limit is not None:
        assert t == limit, (s, t, limit)
    return line


def read(lines):
    V = [[] for _ in HOME]
    for n, line in enumerate([x for x in lines if x and not x.startswith("%")]):
        cells = line.split("|")
        assert len(cells) == 5, (n + 1, cells)
        for i, cell in enumerate(cells):
            v = V[i]
            m = re.match(r"\s*_([0-9]+)", cell)
            off = 16 * n
            if m:
                t, d, p = v[-1]
                assert t + d == off, (n + 1, i, t, d)
                v[-1] = t, d + int(m[1]), p
                cell = cell[m.end() :]
                off += int(m[1])
            if cell.strip():
                try:
                    v.extend(part(cell, HOME[i], off, (n + 1) * 16))
                except AssertionError as ex:
                    raise ValueError(n + 1, i, ex) from None
    return V


def nt(p):
    if p is None:
        return "."
    return "C C# D Eb E F F# G Ab A Bb B".split()[p % 12] + str(p // 12 - 1)


def name(p, base):
    return (
        "c c+ d e- e f f+ g g+ a b- b".split()[p % 12].replace("b-", "b-")
        if base == p // 12 * 12
        else name0(p, base)
    )


def name0(p, base):
    z = "c c+ d e- e f f+ g g+ a b- b".split()[p % 12]
    q = (p - base) // 12
    return (z.upper() + "^" * (q - 1)) if q > 0 else z + "," * (-q)


def printpart(v, base, start, end):
    t = start
    s = ""
    for q, d, p in v:
        if q + d <= start or q >= end:
            continue
        if q > t:
            s += "r" + str(q - t) + " "
        m = min(q + d, end) - max(q, start)
        s += ("_" if q < start else name0(p, base)) + (str(m) if m != 1 else "") + " "
        t = q + d
    if t < end:
        s += "r" + str(end - t)
    return s.strip()


def grid(V):
    return [
        {
            t
            + j: (
                p,
                t,
                t + d,
                (v[n - 1][2] if n and sum(v[n - 1][:2]) == t else None),
                (v[n + 1][2] if n + 1 < len(v) and v[n + 1][0] == t + d else None),
            )
            for n, (t, d, p) in enumerate(v)
            for j in range(d)
        }
        for v in V
    ]


def sl(z, t):
    return [g[t][0] if t in g else None for g in z]


def look(V, lo=1, hi=36, all=False):
    z = grid(V)
    span = [(0, 4), (1, 2, 3), tuple(range(5))]
    notes = [sl(z, t) for t in range(hi * 16)]
    c = Counter()
    for t in range((lo - 1) * 16, hi * 16):
        m = notes[t]
        if not any(m):
            continue
        problems = set()
        diss = []
        col = set()
        for subset in span:
            ix = [i for i in subset if m[i]]
            if len(ix) < 2:
                continue
            bass = min(m[i] for i in ix)
            last = notes[t - 1] if t else [None] * 5
            for i, j in combinations(ix, 2):
                x, y = m[i], m[j]
                if x == y:
                    problems.add(f"un{i}{j}")
                if x < y:
                    col.add("X" + str(i) + str(j))
                a, b = last[i], last[j]
                iv = abs(x - y) % 12
                if a and b and (x - a) * (y - b) > 0 and abs(a - b) % 12 == iv and iv in (0, 7):
                    problems.add(f"{iv}par{i}{j}")
                if iv in (0, 3, 4, 7, 8, 9) or iv in (5, 6) and min(x, y) != bass:
                    continue
                fig = ""
                for k in [i, j]:
                    p, q, end, prev, nxt = z[k][t]
                    if nxt and abs(nxt - p) <= 2:
                        fig += "s" if q < t else "p" if prev and abs(prev - p) <= 2 else "r"
                    elif prev and abs(prev - p) <= 2:
                        fig += "a"
                    else:
                        fig += "!"
                key = f"{i}{j}={iv}{fig}"
                if key not in diss:
                    diss.append(key)
                if (not any(a in fig for a in "rsp")) or (
                    t % 4 == 0 and not any(a in fig for a in "sp")
                ):
                    problems.add(key)
        for label in problems:
            c[label] += 1
        if all or problems:
            if t % 4 != 0 and not any(t in g and g[t][1] == t for g in z) and m == notes[t - 1]:
                continue
            print(
                f"{1+t//16:2}.{t%16:02}",
                " ".join(
                    (nt(p) if p else ".").rjust(4) + (" " if not p or z[i][t][1] == t else "-")
                    for i, p in enumerate(m)
                ),
                ",".join(sorted(problems)),
                " ".join(diss) if all else "",
                " ".join(sorted(col)),
            )
    return c
