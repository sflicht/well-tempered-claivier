from loom import *
import sys


def load(source="prelude.txt"):
    sub = (HERE / "fugue.txt").read_text().splitlines()
    out = HERE / source
    pre = out.read_text().splitlines()
    assert len(sub) == len(pre) == 36
    lines = []
    for n, row in enumerate(sub):
        top, bottom = pre[n].split("|")
        lines.append(
            " | ".join([top.strip(), *(x.strip() for x in row.split("|")), bottom.strip()])
        )
    return read(lines)


def line(V, lo, hi):
    z = grid(V)
    for n in range(lo - 1, hi):
        print(n + 1)
        for i, v in enumerate(z):
            if not any(t in v for t in range(16 * n, 16 * n + 16)):
                continue
            print(
                "".join(
                    (nt(v[t][0]) if t in v and v[t][1] == t else "-" if t in v else ".").ljust(4)
                    + (" " if t % 4 == 3 else "")
                    for t in range(n * 16, 16 * n + 16)
                )
            )


if __name__ == "__main__":
    V = load()
    a = sys.argv[1:]
    if "f" in a:
        V[0] = []
        V[4] = []
    if "p" in a:
        V[1:4] = [[], [], []]
    nums = [int(k) for k in a if k.isdigit()]
    lo, hi = (nums + [1, 36])[:2] if len(nums) != 1 else [nums[0]] * 2
    if "l" in a:
        line(V, lo, hi)
    look(V, lo, hi, all="a" in a)
