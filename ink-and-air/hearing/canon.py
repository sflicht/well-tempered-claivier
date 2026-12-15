from loom import *
from stretto import deg, pitch

THEME = "r2g,2e3d cb,cd e2r2 a,2f3edc b,cde d2r2"
# Each singer has a diatonic offset, direction, time factor and delay.
plans = [
    [(7, -1, 2, 0), (1, 1, 1, 14), (-5, 1, 1, 26)],
    [(3, 1, 1, 40), (0, -1, 2, 0), (-7, 1, 1, 30)],
    [(2, 1, 1, 12), (-1, -1, 1, 14), (-7, 1, 2, 0)],
]


def setup(j, n):
    return [
        [(t * k + delay, d * k, n + pitch(i + s * deg(p))) for t, d, p in part(THEME)]
        for i, s, k, delay in plans[j]
    ]


def describe(j, n):
    v = setup(j, n)
    for t in range(0, 80, 16):
        print(" | ".join(printpart(u, b, t, t + 16) for u, b in zip(v, HOME[1:4])))


if __name__ == "__main__":
    for j, n in enumerate([-5, 5, 0]):
        describe(j, n)
