"""Find concomitant forms of the leaping-sixth subject. A rough ranking
prunes the catalogue. The parts are finally chosen at the desk."""

from loom import *

diat = [0, 2, 4, 5, 7, 9, 11]


def deg(p):
    return 7 * ((p - 60) // 12) + diat.index(p % 12)


def pitch(d):
    return 60 + 12 * (d // 7) + diat[d % 7]
