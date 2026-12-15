from stretto import *
from canon import THEME


def form(x=0, direction=1, mult=1, at=0):
    return [(at + t * mult, d * mult, pitch(x + direction * deg(p))) for t, d, p in part(THEME)]


def test(u, v, bass):
    cost = 0
    count = 0
    last = None
    for t in range(max(min(u), min(v)), min(max(u), max(v)) + 1):
        if not t in u or not t in v:
            continue
        x, y = u[t], v[t]
        a, b = x[0], y[0]
        iv = (a - b) % 12
        if a <= b:
            return 200
        if last and (x[1] == t or y[1] == t):
            if (
                (last[0] - a) * (last[1] - b) > 0
                and (last[0] - last[1]) % 12 == iv
                and iv in (0, 7)
            ):
                return 200
        last = a, b
        if a - b > 17:
            cost += (a - b - 17) * 0.03
        if a - b <= 2:
            cost += 0.3
        count += 1
        if iv in (3, 4, 7, 8, 9, 0) or (iv == 5 and not bass):
            if iv == 0:
                cost += 0.38
            if iv == 7:
                cost += 0.08
            continue

        def test(q):
            p, k, r, u, n = q
            if n and 0 < abs(p - n) <= 2:
                if k < t and n < p and r - t <= 4:
                    return 0.35
                if u and 0 < abs(p - u) <= 2 and r - k <= 2:
                    return 0.1
                if k == t and r - k <= 2:
                    return 2.5
            return 7

        cost += min(test(x), test(y)) * (1 if t % 4 else 2.1) + (0.6 if iv in (1, 11) else 0.05)
    return cost if count >= 10 else 200


def search(form=form):
    best = []
    for n in [2, 0, 1]:
        for inv in [1, -1]:
            m = [7, 0, -7][n]

            def items(tgt):
                for i in range(-5, 6):
                    for sign in [-1, 1]:
                        if inv == sign == -1:
                            continue
                        for t in range(0, 41, 2):
                            key = ((1 - tgt) * 7 + i, sign, 1, t)
                            yield key, grid([form(*key)])[0]

            a, b = [j for j in range(3) if j != n]

            def ranked(p):
                for k, r in items(p):
                    x = test(r, u, n == 2) if p < n else test(u, r, p == 2)
                    if x < 20:
                        yield x, k, r

            base = (m, inv, 2, 0)
            u = grid([form(*base)])[0]
            A = list(ranked(a))
            B = list(ranked(b))
            for c, k, v in A:
                for d, l, w in B:
                    if c + d >= 34 or k[-1] == l[-1] or abs(k[-1] - l[-1]) > 20:
                        continue
                    if len({k[1], l[1], inv}) < 2:
                        continue
                    e = test(v, w, b == 2)
                    if c + d + e > 45:
                        continue
                    x = [None] * 3
                    x[n] = base
                    x[a] = k
                    x[b] = l
                    best.append((round(c + d + e, 2), tuple(x)))
    return sorted(best)


if __name__ == "__main__":
    best = search()
    print(len(best))
    for x, k in best[:10]:
        print(x, k)
    if best:
        v = [[], *(form(*p) for p in best[0][1]), []]
        for t in range(0, 64, 16):
            print(" | ".join(printpart(u, b, t, t + 16) for u, b in zip(v, HOME)))
        look(v, 1, 4)
