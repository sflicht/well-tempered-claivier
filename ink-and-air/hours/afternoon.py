"""Hours · XIII to XVIII.  First the sixth, then its shadow in the minor.

Score positions are measured in quarters. In the short musical examples
a slash gives the length in eighths, and a dash means a rest.
"""
from copy import deepcopy
from pathlib import Path
import sys

SECOND = str(Path(__file__).resolve().parents[1] / 'cantabile' / 'second')
if SECOND not in sys.path:
    sys.path.insert(0, SECOND)
import session
from interpret import insert
from render_music import temperament_offsets


def music(code, s):
    def put(i, q, z, line, v=51, gate=.958):
        insert(s, i, q, z, line, v, gate)

    if code == '13p':
        # Diminish the dominant from both sides in contrary motion.
        put(2, 23.5, 24, 'c#3', 42)
        put(0, 44, 45, 'b4/0.5 a#4/0.5 g#4/0.5 e#4/0.5', 49)
        put(1, 44, 45, 'g#3/0.5 a#3/0.5 b3', 41)

    if code == '13f':
        # Keep both parts of each of the six canons. Change the
        # harmony around them and how the Aria shades their replies.
        put(3, 42, 45, 'd#3/6', 48)
        put(3, 91.75, 93, 'c#2/0.5 -/2', 45)
        put(3, 120, 123, 'd#3/4 b2/2', 50)
        put(0, 123, 126, 'b5/2 a#5 g#5/2 e#5', 60)
        put(3, 129, 132, 'd#3/4 b2/2', 48)
        put(1, 156, 157, 'g#4/2', 51)
        put(3, 156, 159, 'c#3/6', 45)
        # The borrowed song anticipates the ground. Allow its first
        # upward fourth to come clear before the other tune takes over.
        for e in s['voices'][0]['events']:
            if 162 <= e['t'] < 168:
                e['t'] += .5
                e.update(ink=1, v=52)
        for e in s['subject_entries']:
            if e['t'] == 162 and e['voice'] == 0:
                e['t'] = 162.5

    if code == '14p':
        # The sixth from XIII, with A natural. The other player
        # reads each page back from the far side of bar 9.
        put(0, 0, 4, 'a4/2 f#5/3 g#5/0.5 f#5/0.25 e#5/0.25 f#5/2', 56)
        put(0, 4, 8, 'c#6/3 b5 b5/4', 51)
        put(0, 8, 11, 'g#5/3 a5/0.5 b5/0.5 c#6/2', 52)
        put(0, 12, 16, 'd#6/3 c#6 b5 a5 g#5/2', 50)
        put(0, 28, 32, 'c#6/3 b5/0.5 c#6/0.5 b5/4', 49)
        upper, inner, bass = [v['events'] for v in s['voices']]
        def back(events, amount):
            return [dict(e, p=e['p']+amount, t=68-e['t']-e['d']) for e in reversed(events)]
        lead, royal = [[e for e in events if e['t'] < 34] for events in (upper, inner)]
        inner[:] = royal + back(lead, -12)
        assert [(e['t'], e['d'], e['p']) for e in upper] == [
            (e['t'], e['d'], e['p']) for e in back(inner, 12)]
        assert [(e['t'], e['d'], e['p']) for e in bass] == [
            (e['t'], e['d'], e['p']) for e in back(bass, 0)]

    if code == '14f':
        # The ascent through E sharp slips between the tenor's two
        # longer notes. Let the second descent linger a little longer.
        put(1, 34, 38, 'e4/4 -/2 e#4/2', 51)
        put(1, 76, 82, 'f#4/9 e#4 e4/2', 49)
        # At the change of key let the treble remember the beginning
        # of the crab canon. The ear has to find its way back to A.
        put(0, 158, 164, 'a4/2 f#5/3 g#5/0.5 f#5/0.25 e#5/0.25 f#5/6', 59)

    if code == '15p':
        # A second answer in the bagpipe's first two bars.
        put(1, 6, 12, 'b4/1.5 a4/0.5 b4 a4 f#4 a4 g4 b4 g4 f#4 a4 c5', 50, .9)
        put(1, 51, 54, 'a4/2 g4 b4 g4 b4', 52, .94)

    if code == '15f':
        put(2, 173, 175, 'e4 d4 c4 d4', 50, .9)
        put(2, 188, 192, 'd3/2 g3/2 d4/2 b3/2', 50, .91)

    if code == '16p':
        # An interruption inside the echo. End on B natural even though
        # the C to which it leads will sound in a different voice.
        put(1, 32, 38, 'bb4/3 a4 c5/3 a4 bb4/2 a4/2', 48)
        put(2, 38, 42, 'd4 c4 bb3 a3 g3/4', 52)
        put(0, 55, 56, 'bb4/0.5 a4/0.5 c5/0.5 b4/0.5', 52)

    if code == '16f':
        # At the end of the line about harps and organs, the manuals
        # make one last attempt at the prelude before the organ stops.
        put(0, 146, 154, 'g5/3 a5/0.5 g5/0.5 f#5/2 g5/0.5 a5/0.5 bb5/0.5 c6/0.5 d6 c6/0.5 bb5/0.5 a5/0.5 g5/0.5 f#5/0.5 g5/0.5 f#5/4', 61)
        put(4, 235, 236, 'f#2/2', 53)
        put(0, 244, 248, 'g5/2 f5/2 d5/2 eb5/2', 58)


    if code == '17p':
        # Give the contrary steps back to the rocking hand. At the
        # third verse the bass is last to realise we have changed key.
        put(3, 24, 30, 'bb2/6 bb2/4 db3/2', 44)
        put(2, 30, 36, 'c4/2 bb3 c4/2 eb4 g3/2 bb3 g3/2 eb3', 40)
        put(3, 36, 42, 'c3/3 db3/3 c3/3 eb3/3', 44)
        put(2, 37.5, 39, 'db4/2 bb3', 40)
        put(2, 40.5, 42, 'g3/2 eb3', 41)
        put(2, 55.5, 57, 'c4/2 ab3', 39)
        put(2, 58.5, 60, 'bb3 g3/2', 36)
        put(2, 60, 63, 'ab3/2 c4 c4 ab3 c4', 39)
        put(3, 78, 81, 'db3/4 bb2/2', 43)
        put(2, 84, 85.5, 'ab3/2 c4', 39)
        put(2, 103.5, 108, 'c4/3 g3/2 bb3 bb3/3', 39)

    if code == '17f':
        # Keep the double entrance in the dream intact. A long B
        # replaces the bare A at the turn into the fourth bar.
        put(2, 106.5, 108, 'b3/2 g#3', 42)
        put(1, 123, 124.5, 'f#4 g#4 a4', 49)
        put(3, 151.5, 153, 'f3 bb3 g3', 47)
        put(3, 159, 162, 'db3/6', 44)
        put(2, 170.5, 172.5, 'bb3 g3/3', 45)
        put(2, 183, 184.5, 'cb4/2 ab3', 45)
        put(1, 253.5, 255, 'f4 ab4/2', 49)

    if code == '18p':
        # Keep the knocks clear as they pass between the hands.
        put(2, 10, 12, 'e3/2 e3/2', 45)
        put(1, 30, 32, 'd#4/2 e4/2', 47)
        put(2, 36, 38, 'c#4/3 b3', 48)
        put(2, 40, 42, 'g#3/3 b3', 47)
        put(2, 50, 54, 'a#3/8', 48)
        put(2, 60, 64, 'g#3/3 b3/2 g#3/3', 49)

    if code == '18f':
        # Change which of the three lower voices keeps the common note.
        put(1, 56, 59, 'g#4/2 f#4 e4 c#4/2', 49)
        put(3, 72, 74, 'b3/2 d#4/2', 50)
        put(3, 120, 122, 'b3/2 d#3/2', 50)
        put(1, 234, 238, 'g#4/4 f#4/4', 52)
        put(3, 268, 270, 'a#3/4', 46)
        put(4, 266, 270, 'g#2/2 c#3/2 d#3/4', 47)
        put(1, 309, 312, 'g4/4 bb4/2', 49)


NOTES = {
    '13p': ('The sixth', 'The opening leap and its little turn return an octave lower. Follow the lower singer through the treble’s reply.', 24),
    '13f': ('Two songs', 'The tenor slips in early with a song. Give it time to leap up a fourth before the soprano enters above it.', 161.25),
    '14p': ('The other sixth', 'The A sharp of XIII has slipped down to A natural. The leap and its little turn are now the beginning of a crab canon.', 0),
    '14f': ('A private recollection', 'The treble plays the beginning of the crab canon again. A few beats later the floor gives way under F sharp minor.', 158),
    '15p': ('Two pipes', 'The two pipes trade their tune. Listen below them for the rocking fifth.', 72),
    '15f': ('A name in long notes', 'Above all four subjects, the treble makes a single last turn through B flat, A, C and B natural.', 192),
    '16p': ('The broken echo', 'At the end of the echo the four notes of the name from XV tumble out a whole octave lower. The alto supplies the C that B natural wants.', 52),
    '16f': ('The unplayed harps', 'Just before the silence, the highest voice makes one more attempt at the prelude’s ornaments. Listen for the instant it gives up.', 146),
    '17p': ('A second voice', 'The melody passes to the alto in F minor. The left hand keeps rocking as if nothing had happened.', 60),
    '17f': ('The father', 'The cadence slips away once more. Out of the silence a fifth voice finally sings alone, below the other four.', 213),
    '18p': ('At the door', 'The knocks have travelled from one hand to the other. Here they make a whole sentence.', 40),
    '18f': ('Daybreak', 'Hold the high C sharp in your ear while the last knock climbs by semitones. Its release to C natural lets in A flat major.', 262)
}

# Read in order from the top part downwards. Changes are in MIDI
# velocity units, added to the performed line rather than the score.
BALANCE = {
    '13p': [(0, 3, (2, -2, -3)), (24, 30, (-3, 4, -2)), (42, 48, (-1, 2, -3))],
    '13f': [(42, 45, (0, 1, 1, -3)), (114, 120, (0, -1, 2, -2)),
            (161, 164, (-2, -3, 4, -2)), (167, 172, (0, 3, -2, -2))],
    '14p': [(0, 4, (2, -1, -2)), (4, 31, (-2, 2, -2)), (31, 37, (-2, -2, 2)),
            (37, 64, (2, -2, -2)), (64, 68, (-1, 2, -2))],
    '14f': [(30, 42, (-2, 2, 0, -3, -1)), (76, 84, (0, 2, -1, -3, -2)),
            (158, 164, (3, -2, -1, -3, -2)), (244, 268, (0, -1, -2, 1, -2))],
    '15p': [(6, 12, (-2, 3, -1)), (51, 54, (-1, 2, -2)), (72, 84, (-3, 3, -1))],
    '15f': [(168, 176, (-2, 1, 2, -2)), (188, 192, (-1, 0, 2, -2)),
            (192, 198, (-2, 1, 2, 0)), (198, 208, (2, -2, -1, -3))],
    '16p': [(32, 38, (-3, 2, -1, 0)), (38, 42, (-2, -1, 3, 0)),
            (52, 55, (-4, 0, 0, 0)), (56, 59, (0, 2, -2, 0))],
    '16f': [(76, 84, (-2, 0, 2, 0, -2)), (146, 150, (2, -1, -1, -2, -3)),
            (151, 154, (-3, -2, -2, -2, -2)), (236, 250, (-1, 0, 1, -2, -1))],
    '17p': [(24, 30, (1, 1, -1, -2)), (48, 57, (-1, 2, 0, -2)),
            (60, 70, (-2, 3, -1, -2)), (102, 108, (-3, -2, -1, -3))],
    '17f': [(96, 108, (-1, 1, 0, -1, 0)), (168, 174, (0, -1, 2, -2, 0)),
            (210, 216, (-3, -2, -2, -3, 0)), (216, 228, (-3, -3, -1, -2, 2)),
            (252, 262, (-2, -2, 2, -1, -2))],
    '18p': [(10, 12, (-2, 1, -1, 0)), (36, 40, (-2, 1, 1, -1)),
            (40, 48, (-2, 2, -2, -1)), (74, 80, (-2, -2, -1, -3))],
    '18f': [(86, 94, (-2, -1, 3, -1, -2)), (156, 162, (2, -1, 0, -1, -1)),
            (262, 270, (0, 0, 4, -2, -3)), (270, 274, (1, 0, -1, -1, 0)),
            (288, 298, (-2, 2, 0, -1, -1))]
}

PEDAL = dict(zip(NOTES, (.78, .74, .8, .75, .72, .8, 1, 1, .8, .77, .64, .72)))


def revise(code, s, a):
    """Return an independent score and matching performance."""
    s, a = deepcopy((s, a))
    music(code, s)
    old = {(n[9], round(n[10], 5), n[2]): n for n in a['notes']}
    pans = {n[9]: n[7] for n in a['notes']}
    clock = a['clock']
    offsets = [0]*12 if code.startswith('13') else temperament_offsets('bach-lehman')

    def at(q):
        ix = min(len(clock)-2, int(2*q))
        return clock[ix] + (clock[ix+1]-clock[ix])*(2*q-ix)

    notes = []
    for i, voice in enumerate(s['voices']):
        end = 0
        for e in voice['events']:
            q, p, d = e['t'], e['p'], e['d']
            assert q >= end-1e-5 and d > 0, (code, i, end, q, d)
            end = q+d
            e['bar'] = int((q+1e-6)//a['meter'])+1
            n = old.get((i, round(q, 5), p))
            if n is None or abs(n[12]-d) > 1e-5:
                on = at(q) + (0 if code == '14p' or not q else .004-.002*i)
                off = on + (at(end)-at(q))*e.get('gate', .95)
                n = [round(on, 6), round(off, 6), p, e.get('v', 52), offsets[p%12],
                     0, 1, pans[i], 0, i, q, int(bool(e.get('theme'))), d]
            if code == '13f' and i == 0 and 162.5 <= q < 168.5:
                n[11] = old[(0, q-.5, p)][11]
            if code == '14f' and i == 1 and q in (34, 76, 80.5):
                n[11] = 1
            v = n[3] + sum(delta[i] for x, y, delta in BALANCE[code] if x <= q < y)
            e['v'] = n[3] = int(max(1, min(127, v)))
            notes.append(n)
        assert end <= a['end']+1e-5
    for key in ('literal_bars', 'entry_verification'):
        s.pop(key, None)
    a['notes'] = sorted(notes)
    a['entries'] = deepcopy(s['subject_entries'])
    a['pedal'] = [[x, z, round(d*PEDAL[code], 4)] for x, z, d in a['pedal']
                  if code != '18p' or not 40 <= x < 48]
    if code in ('14f', '16p', '16f'):
        title, _, q = NOTES[code]
        a['cues'] = sorted(list(a['cues']) + [(q, title)], key=lambda e: e[0])
    return s, a
