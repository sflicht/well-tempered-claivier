"""Test alternatives to the two outside lines against three fixed lines.
The long slurs and the contours of the draft are given. Search separately
for hazards in the two-part prelude and the five-part meeting."""

from desk import load
from loom import *
from itertools import product
import sys, heapq
from functools import lru_cache


def scale(t):
    b = t // 16 + 1
    return (
        (0, 2, 4, 5, 7, 9, 11)
        if b < 3 or 5 <= b <= 7 or 17 <= b <= 18 or b >= 28
        else (
            (0, 2, 4, 6, 7, 9, 11)
            if b < 14
            else (
                (0, 2, 3, 4, 6, 7, 9, 11)
                if b <= 16
                else ((0, 2, 4, 5, 7, 9, 10) if b < 25 else (0, 1, 2, 3, 5, 7, 8, 10, 11))
            )
        )
    )


def options(t, v, o):
    # only pitches in a neighbourhood of the draft.
    if t >= 560:
        return [v]
    return [
        p
        for p in range(max(27 if o else 62, v - 8), min(59 if o else 89, v + 8) + 1)
        if p % 12 in scale(t) or p == v
    ]


def melodic(u, v, orig, prev, top, dur):
    if not u:
        return 0
    n = v - u
    h = abs(n)
    k = orig - prev
    cost = 0.0
    if n == 0:
        cost += 11 if k else 1.6
    if h == 6:
        cost += 11
    if h > 9 and h != 12:
        cost += 18
    if h > 12:
        cost += 30
    if h >= 5 and dur == 1:
        cost += 5
    if n * k < 0:
        cost += 4 if abs(k) < 4 else 6
    if abs(k) <= 2 and h > 2:
        cost += (h - 2) * 1.45
    if h > 5:
        cost += 0.35 * (h - 5)
    if h == 1 and u % 12 in (1, 3, 6, 8, 10) and v % 12 in (1, 3, 6, 8, 10):
        cost += 15
    if h == 3 and min(u, v) % 12 in (5, 8, 1):
        cost += 3
    if h == 3 and min(u, v) % 12 in (0, 3, 5, 8) and max(u, v) % 12 in (3, 6, 8, 11):
        cost += 1
    return cost + 0.28 * abs(n - k)


def weave(V, start, end, width=145):
    zz = grid(V)

    # fixed lines and their weak notes
    def passing(a, t):
        if not a:
            return 0
        p, q, r, u, n = a
        left = u and 0 < abs(u - p) <= 2
        right = n and 0 < abs(n - p) <= 2
        if left and right and r - q <= 2:
            return 1
        if q < t and right and n < p and r - t <= 3:
            return 1
        if right and r - q <= 2 and t % 4:
            return 0.7
        return 0

    def heads(t, idx):
        return zz[idx][t][0] if t in zz[idx] else None

    prior = lambda j: next((p for t, d, p in reversed(V[j]) if t < start), None)
    prior0 = prior(0), prior(4)
    states = [(0, prior0, (0, 0), None)]
    for t in range(start, end):
        t0 = t - 1
        sung = [v[t] for v in zz[1:4] if t in v]
        upper = max([v[0] for v in sung], default=50)
        lower = min([v[0] for v in sung], default=58)
        new = [t in zz[j] and zz[j][t][1] == t for j in (0, 4)]
        if (
            not any(new)
            and not any(t == a[1] for a in sung)
            and all(heads(t, j) == heads(t - 1, j) for j in range(5))
        ):
            continue
        op = tuple(heads(t, j) for j in (0, 4))
        oprev = tuple(heads(t0, j) for j in (0, 4))
        active = tuple(bool(x) for x in op)
        cand = [options(t, v, i) if new[i] else [] for i, v in enumerate(op)]
        fw = [
            (v[0], heads(t0, i), passing(v, t), v[2] - t)
            for i in range(1, 4)
            if (v := zz[i].get(t))
        ]
        prevs = []
        for l, j in enumerate([0, 4]):
            a = zz[j].get(t)
            prevs.append((a[1], a[2] - t) if a else (-10, 0))

        @lru_cache(None)
        def partial(j, v, u):
            if not v:
                return 0.0, 0.0
            attacked = new[j]
            began, rem = prevs[j]
            c = pending = 0.0
            if attacked:
                if v != op[j]:
                    c += 0.75 + 0.57 * abs(v - op[j])
                if oprev[j]:
                    c += melodic(u, v, op[j], oprev[j], not j, t - zz[4 * j][t0][1])
            for p, k, passive, ds in fw:
                if p == v:
                    return 150.0, 0.0
                h = abs(v - p)
                iv = h % 12
                if p > v if not j else v > p:
                    c += 3 + abs(v - p) * 0.8
                if j and h < 5:
                    c += 0.85
                if k and u and (k - p) * (u - v) > 0 and iv in (0, 7) and abs(k - u) % 12 == iv:
                    c += 140
                if iv in (0, 3, 4, 7, 8, 9) or not j and iv in (5, 6):
                    continue
                if passive == 1:
                    c += 0.85 if iv in (1, 11) else 0.38
                    continue
                if passive:
                    c += 1.4
                    continue
                if attacked and u and 0 < abs(v - u) <= 2 and rem <= 2:
                    c += 1.25 if t % 4 else 2.3
                    pending = max(pending, 8.0)
                elif began < t and rem <= 3:
                    c += 1.0 if not j else 2.8
                    pending = max(pending, 9.0)
                elif iv in (10, 6) and rem <= 4:
                    c += 3
                    pending = max(pending, 7.0)
                else:
                    c += 8.5 + min(rem, ds) + (2.5 if t % 4 == 0 else 0)
                if iv in (1, 11):
                    c += 3
            return c, pending

        pool = {}
        for val, last, pend, node in states:
            P, Q = last
            for a, b in product(cand[0] or [P], cand[1] or [Q]):
                p = a if active[0] else None
                q = b if active[1] else None
                c0, p0 = partial(0, p, P if oprev[0] else None)
                c1, p1 = partial(1, q, Q if oprev[1] else None)
                val2 = val + c0 + c1
                if p and q:
                    iv = (p - q) % 12
                    if iv in (0, 7):
                        val2 += 1.6 if iv == 0 else 0.9
                        if P and Q and (P - p) * (Q - q) > 0 and (P - Q) % 12 == iv:
                            val2 += 120
                    elif iv not in (3, 4, 8, 9):
                        r, s = prevs
                        step0 = new[0] and P and 0 < abs(p - P) <= 2
                        step1 = new[1] and Q and 0 < abs(q - Q) <= 2
                        if (step0 or r[0] < t) and r[1] <= 3:
                            val2 += 1.25 if not t % 4 and r[0] < t else 2.2
                            p0 = max(p0, 14.0)
                        elif step1 and s[1] <= 2:
                            val2 += 2.0
                            p1 = max(p1, 14.0)
                        else:
                            val2 += 20
                        if iv in (1, 11):
                            val2 += 1.75
                    if len({x % 12 for x in [p, q] + [a0[0] for a0 in fw]}) == 2 and len(fw) >= 2:
                        val2 += 0.95
                for j, (v, u) in enumerate([(p, P), (q, Q)]):
                    if pend[j] and (new[j] or not v):
                        if not v or not u or not (0 < abs(v - u) <= 2):
                            val2 += pend[j]
                        elif v > u:
                            val2 += 0.7
                penalty = (
                    p0 if new[0] or not p else max(p0, pend[0]),
                    p1 if new[1] or not q else max(p1, pend[1]),
                )
                key = (a, b, penalty)
                if key not in pool or pool[key][0] > val2:
                    pool[key] = (val2, (a, b), penalty, (node, t, a, b))
        states = heapq.nsmallest(width, pool.values(), key=lambda x: x[0])
    node = states[0][-1]
    changed = {}
    while node:
        node, t, a, b = node
        changed[t] = (a, b)
    for i, k in enumerate([0, 4]):
        V[k] = [(t, d, changed[t][i] if t in changed else p) for t, d, p in V[k]]
    return V


if __name__ == "__main__":
    lo, hi = map(int, sys.argv[1:3])
    V = weave(load(sys.argv[3] if len(sys.argv) > 3 else "prelude.txt"), (lo - 1) * 16, hi * 16)
    lines = []
    for t in range(0, 16 * hi, 16):
        lines.append(" | ".join(printpart(V[i], HOME[i], t, t + 16) for i in [0, 4]))
    print("\n".join(lines[lo - 1 :]))
    look(V, lo, hi)
