"""The Name in the Fold. A fugue for one keyboard, in C minor."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import wtclib as wt

NAMES = 'Soprano Alto Tenor Bass'.split()

# A pulse shared by all four voices. Both inscriptions take exactly the
# same time, and both recover the original pace during the written rest.
TEMPO = [(0, 74), (8, 74), (28, 76), (36, 75), (47, 76), (48, 74),
         (56, 74), (60, 72), (63, 69), (64, 70), (67, 70), (68, 74),
         (76, 74), (96, 76), (102, 75), (104, 72), (112, 72), (116, 74),
         (122, 74), (124, 73), (127, 69), (128, 70), (131, 70), (132, 74),
         (136, 74), (148, 76), (160, 77), (164, 76), (167, 73), (168, 70),
         (171, 69), (172, 64), (176, 64)]

# Velocity at the centre of each phrase, by bar and voice. A zero
# means there is no fresh attack in that part.
BALANCE = [
    (61, 0, 0, 0), (59, 0, 0, 0), (53, 61, 0, 0), (55, 59, 0, 0),
    (58, 55, 0, 0), (55, 49, 64, 0), (57, 52, 62, 0),
    (56, 53, 51, 64), (60, 52, 51, 63),
    (0, 56, 59, 53), (0, 52, 57, 51), (0, 54, 61, 55),
    (66, 55, 51, 56), (63, 56, 52, 54), (61, 58, 55, 60),
    (58, 57, 54, 56), (0, 0, 0, 50),
    (57, 0, 0, 0), (55, 0, 0, 0), (51, 60, 0, 0), (52, 58, 0, 0),
    (58, 55, 0, 0), (57, 50, 62, 0), (58, 53, 61, 0),
    (55, 50, 49, 62), (54, 50, 48, 58),
    (0, 56, 48, 47), (0, 53, 45, 46), (0, 55, 49, 49),
    (66, 54, 50, 54), (67, 57, 53, 58), (61, 59, 56, 60), (51, 0, 0, 0),
    (59, 0, 0, 0), (58, 0, 62, 0), (55, 64, 60, 0), (59, 62, 51, 65),
    (0, 55, 66, 62), (69, 56, 64, 58), (67, 57, 56, 70),
    (66, 73, 57, 67), (63, 68, 56, 61), (60, 60, 53, 55), (52, 54, 52, 0),
]
MARKS = [(1, 'Rectus'), (10, 'Falling and rising'), (13, 'E♭ major'),
         (17, 'The name'), (18, 'Inversus'), (27, 'Suspensions'),
         (30, 'F minor'), (33, 'In the mirror'), (34, 'Stretto'),
         (36, 'G minor'), (40, 'C minor'), (43, 'Both at once')]


def touch(data):
    """Write the attack and the lift of each key into its score event."""
    for i, voice in enumerate(data['voices']):
        entries = [x['t'] for x in data['subject_entries'] if x['voice'] == i]
        seq = voice['events']
        for j, event in enumerate(seq):
            bar, q, duration = event['bar'], event['t'], event['d']
            u = q % 4
            v = BALANCE[bar - 1][i]
            assert v, (bar, voice['name'])
            # The quavers of the broken triad are one gesture. Lean on the
            # sixth degree, lift before the sudden drop to the leading note.
            entry = next((x for x in entries if x <= q < x + 8), None)
            if entry is not None:
                step = int((q - entry) * 4)
                if step < 16:
                    accent, gate = {0: (2, .87), 4: (-1, .97), 6: (0, .985),
                                    8: (4, .88), 12: (-1, .81)}[step]
                elif step < 24:
                    accent = (3, -1, -2, -3, 1, -2, -1, -3)[step - 16]
                    gate = .91 if step in (19, 23) else .978
                else:
                    accent, gate = {24: (1, .97), 26: (-2, .96), 28: (-3, .84)}[step]
                event['th'] = True
            elif bar in (17, 33):
                accent, gate = {0.5: (2, .96), 1: (-1, .82),
                                1.5: (3, .98), 2: (0, .90)}[u]
            elif bar == 43 and i < 2:
                accent, gate = {0: (1, .91), 1: (0, .97), 1.5: (-2, .94),
                                2: (3, .88), 3: (-1, .98)}[u]
            else:
                accent = 2 if u == 0 else 1 if u == 2 else 0 if u % 1 == 0 else -2
                if duration <= .25:
                    # The upward answer in the first episode starts on the
                    # third beat and carries through to the following bar.
                    gate = .883 if q % 2 == 1.75 else .966
                    if bar in (10, 11, 12) and u >= 2:
                        accent += 1
                else:
                    gate = .981 if duration >= 1.5 else .897
                    if j+1 < len(seq):
                        delta = abs(seq[j+1]['p'] - event['p'])
                        if delta in (1, 2):
                            gate = .991
                        elif delta >= 7 and duration <= 1:
                            gate = .826
                    if duration >= 2:
                        accent += 1
            if bar in (27, 28) or duration >= 3.5:
                gate = .993
            if bar == 29 and i == 1 and u >= 2:
                accent += int((u - 2) * 4)
            if bar == 41 and i == 0 and u == 1:
                accent += 3
            if bar == 42 and i == 0:
                gate = .89
            if j+1 < len(seq) and q+duration == seq[j+1]['t'] and seq[j+1]['p'] == event['p']:
                gate = min(gate, .87)
            event.update(v=v+accent, gate=gate)


def score():
    d = json.loads((ROOT/'extras/mobius-fugue/fugue.json').read_text())
    m = d['metadata']
    m.pop('walk', None)
    m.update(subtitle='The Name in the Fold', instrument='Keyboard', bpm=74,
             composer='OpenAI Codex, after Sam and Claude. Subject after J. S. Bach, BWV 1079.',
             tempo_text='Andante con moto', edition='Vespers',
             score_tagline='The Well-Tempered clAIvier • Fuga a quattro',
             tempo_map=[[q, bpm, 'ramp'] for q, bpm in TEMPO],
             markers=[dict(t=(bar-1)*4, label=label) for bar, label in MARKS])
    s, a, t, b = lines = [dict(enumerate(line,1)) for line in d['literal_bars']['bars'].values()]

    # Keep the first two subjects two hands apart. The countersubject
    # passes up to the soprano again at the entrance of the tenor.
    for k in (3, 4, 5):
        s[k] = wt.transpose(s[k], -12, -7)
    for k in (3, 4):
        a[k] = wt.transpose(a[k], -12, -7)
    a[5] = 'D4:1 C4:1 B3:1 A3:1 G3:1 A3:1 B3:1 G3:1 C4:1 D4:1 Eb4:1 C4:1 D4:2 F4:2'
    s[6] = 'R:2 Eb5:1 F5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 D5:1 Eb5:1 C5:1 D5:4'
    a[6] = 'G4:4 C5:2 Bb4:2 Eb4:4 G4:4'
    s[7] = 'G5:4 Eb5:4 F5:2 D5:2 Eb5:4'
    a[7] = 'B4:4 C5:2 Bb4:2 Ab4:2 G4:6'
    t[8] = 'R:2 G3:1 F3:1 D3:1 F3:1 G3:1 A3:1 G3:1 A3:1 Bb3:1 G3:1 D3:4'
    s[9] = 'F#5:4 G5:4 D5:2 C5:2 D5:4'
    a[9] = 'A4:4 Bb4:4 C5:2 A4:2 Bb4:4'
    t[9] = 'R:2 D3:1 Eb3:1 G3:2 D3:2 F#3:2 D3:2 G3:2 R:2'

    # In the tenor, a falling run and its rising answer in each bar.
    b[11] = wt.transpose(b[11], 12, 7)
    b[10] = 'C3:2 Eb3:2 Ab3:2 G3:2 F3:2 G3:2 A3:4'
    t[12] = 'Eb4:1 D4:1 C4:1 Bb3:1 Ab3:1 Bb3:1 C4:1 Ab3:1 Bb3:1 C4:1 D4:1 Eb4:1 F4:1 Eb4:1 D4:1 C4:1'
    b[12] = 'C3:4 F3:4 Bb2:8'
    a[13] = 'R:2 G4:1 Ab4:1 Bb4:1 C5:1 D5:1 Bb4:1 Eb5:1 F5:1 G5:1 Eb5:1 F5:2 C5:2'
    t[13] = 'Bb3:4 Eb4:2 Bb3:2 G3:4 Ab3:4~'
    b[15] = 'C4:2 Bb3:2 Eb3:4 F3:4 F#3:4'

    # Leave a beat between the lift and the first note of the name.
    s[16] = 'G5:14 R:2'
    a[16] = 'Eb5:4 D5:1 Eb5:1 F5:1 Eb5:1 D5:6 R:2'
    t[16] = 'C4:8 B3:6 R:2'
    b[16] = 'G3:14 R:2'
    b[17] = 'R:2 Bb3:2 A3:2 C4:2 B3:4 R:4'

    # Second face. The answer and the countersubject turn upside down.
    for k in (20, 21, 22):
        s[k] = wt.transpose(s[k], -12, -7)
        a[k] = wt.transpose(a[k], -12, -7)
    s[23], s[24] = a[23], a[24]
    a[23] = 'B3:4 G4:4 D4:4 D4:4'
    a[24] = 'G4:4 Bb4:2 C5:2 Ab4:2 C5:2 Bb4:4'
    s[25] = 'C5:4 Bb4:4 D5:4 Eb5:4'
    a[25] = 'F#4:4 G4:4 A4:4 G4:4'
    t[25] = 'R:2 Bb3:1 A3:1 G3:1 A3:1 G3:1 F#3:1 D3:1 Eb3:1 D3:1 F#3:1 Bb3:4'
    s[26] = 'D5:4 G4:4 F#4:2 G4:6'
    a[26] = 'Bb4:4 D4:2 Eb4:2 D4:8'

    # The upper two lines of the suspension chain lie in the right hand.
    # The alto is first to escape, climbing an octave in two beats.
    for k in (27, 28):
        a[k] = wt.transpose(a[k], -12, -7)
    for k in (31, 32):
        b[k] = wt.transpose(b[k], 12, 7)
    a[29] = 'Bb3:4 Ab3:4 G3:2 C4:2 E4:2 G4:2'
    b[29] = 'C2:8 C3:8'
    a[30] = 'R:2 Eb5:1 D5:1 C5:1 Db5:1 C5:1 Bb4:1 G4:1 Ab4:1 Bb4:1 C5:1 Db5:2 Eb5:2'
    b[30] = 'F3:2 G3:2 Ab3:4 C3:4 F3:4'
    a[31] = 'C5:4 F5:4 G5:2 Bb5:2 Ab5:4'
    t[31] = 'C4:12 F4:4'
    t[32] = 'F4:4 C4:8 B3:4'
    s[33] = 'R:2 A5:2 Bb5:2 G5:2 Ab5:4 R:4'

    # In the stretto, bend the tenor's cadence so the four middle entries
    # can drift a fourth down. The last pair return to the home key.
    for row, bar in ((a, 36), (b, 37), (t, 38), (s, 39)):
        for k in (bar, bar+1):
            row[k] = wt.transpose(row[k], -5, -3)
    s[36] = 'Eb5:4 G5:4 Ab5:2 G5:2 A5:4'
    t[36] = 'C4:1 D4:1 Eb4:1 F4:1 G4:1 F4:1 Eb4:1 G4:1 F4:2 G4:2 D4:4'
    s[37] = 'F#5:4 G5:4 D5:4 Eb5:4'
    t[37] = 'A3:4 D3:8 Bb3:4'
    s[38] = 'R:16'
    a[38] = 'Bb4:8 C5:4 A4:4'
    a[39] = 'Bb4:4 D4:8 G4:4'
    b[39] = 'G3:2 F3:2 Bb2:4 D3:4 Eb3:4'
    a[40] = 'Eb4:4 G4:4 Eb4:2 F4:2 G4:4'
    t[40] = 'C4:4 Bb3:4 C4:4 G3:4'
    s[41] = 'B5:4 C6:2 Bb5:2 G5:4 C6:4~'
    t[41] = 'D4:2 C4:4 G3:2 F3:4 Eb3:4'
    s[42] = 'C6:3 D6:5 R:8'
    t[42] = 'G3:4 F3:4 Ab3:2 C4:2 B3:4'
    b[42] = 'C3:4 B2:4 D3:4 G3:4'

    # Upper voices cross on E-flat. Two voices, one key. Leave the major
    # third in the left hand, a semitone above the old axis in pitch class.
    t[43] = 'G3:4 C4:4 F3:8'
    b[43] = 'C3:16~'
    t[44] = 'E3:16'
    b[44] = 'C3:16'

    bars = {}
    vv = []
    for i, (name, row) in enumerate(zip(NAMES, lines)):
        notes = bars[name] = [row[j] for j in range(1, 45)]
        vv.append(dict(name=name, abbr=name[0], clef='treble' if i < 2 else 'bass',
                       events=wt.events_for(notes, (4, 4))))
    d['voices'] = vv
    d['literal_bars']['bars'] = bars
    for x in d['subject_entries']:
        bar = int(x['t'] / 4 + 1)
        key = ('G minor' if bar in (3, 8, 20, 25, 36, 37, 38, 39) else
               'F minor' if bar == 30 else 'E♭ major' if bar == 13 else 'C minor')
        form = 'Inversus' if bar in (18, 20, 23, 25, 30, 35, 37, 39, 41) else 'Rectus'
        x['label'] = f"{form} · {NAMES[x['voice']]} · {key}"
    touch(d)
    return d


def check(d):
    """Test what the inscription and the two-hand arrangement promise."""
    from critic import Score, analyse

    def phrase(i, bar):
        return [e for e in d['voices'][i]['events'] if e['bar'] == bar]

    first, last = phrase(3, 17), phrase(0, 33)
    pitches = [e['p'] for e in first]
    assert pitches == [58, 57, 60, 59]
    assert [e['p'] for e in last] == [p + 22 for p in pitches[::-1]]
    assert all(a['p'] + z['p'] == 139 and a['d'] == z['d'] and
               z['t']-a['t'] == 64 for a, z in zip(first, last))

    report = analyse(d)
    assert len(report['themes']) == 18
    assert all(x['rhythm_ok'] == '15/15' for x in report['themes'])
    for k in ('parallels_error', 'parallels_weak', 'beat_parallels',
              'bad_doublings', 'dissonance_unresolved', 'dissonance_unverified'):
        assert not report['summary'][k], k

    # Carry every feasible left/right split forward. Forbid transferring a
    # held key between hands. A unison must use the same hand in both parts.
    music = Score(d)
    previous, meetings = [{}], []
    for t in music.onsets:
        keys = sorted((music.note(i, k)['p'], (i, k))
                      for i, (k, _) in music.sounding(t).items())
        if len(set(p for p, note in keys)) < len(keys):
            meetings.append(music.loc(t))
        possible = []
        for split in range(len(keys)+1):
            if any(hand and hand[-1][0]-hand[0][0] > 12
                   for hand in (keys[:split], keys[split:])):
                continue
            if 0 < split < len(keys) and keys[split-1][0] == keys[split][0]:
                continue
            hands = {key: i < split for i, (_, key) in enumerate(keys)}
            if any(all(old.get(k, h) == h for k, h in hands.items()) for old in previous):
                possible.append(hands)
        assert possible, music.loc(t)
        previous = possible
    assert meetings == ['b43.2']
    print(f"{report['bars']} bars, {len(music.onsets)} onset times, one shared key at {meetings[0]}")


if __name__ == '__main__':
    check(score())
