"""Earlier written texts for the five pieces unchanged since Cantabile II.

Prelude III preserves a second draft in its own source. Prelude XI is the
text played in Cantabile, before pair11.py rewrote the dialogue. For the
appendix pieces, restore the differing literal bars from the repository at
09df80071fab983bd5de78f5d43c57aeec74b361. No network or Git history needed.
Only the written score is returned. Both readings use the room's common player.
"""
import json
import os
import runpy

from house import ROOT
from wtclib import events_for

_BEFORE='Before the November revision'
EXTRA={
    '03p': (108,132,
            'In bar 20 of Hours the three bells between the tune and the bass ring an octave lower.',
            'Second draft'),
    '11p': (66,90,
            'After the pause in Hours, two high Cs answer an octave lower and rise just a half step to D♭.',
            'Cantabile I'),
    '26f': (174,198,
            'One after another, all four voices in Hours climb from D♯ to E where they once fell from F♯.',
            _BEFORE),
    '27f': (236,260,
            'In bar 62 of Hours the top voice climbs G–A–B♭–C–D while the tenor drops from B♭ to G.',
            _BEFORE),
    '28f': (140,156,
            'After the long drop from high E♭ to G, the top voice in Hours reaches up to A♭ and settles back on G.',
            _BEFORE),
}

# Only the changed bars are transcribed. Numbers count from one.
_ARCHIVE={
    '26f': ('cycle/appendix/canones/tempo-canon.json',[
        (0,29,'E5:6 F#5:2 A5:2 B5:2 C#6:6 B5:2 F#5:2 G#5:2'),
        (0,32,'G#5:12 B5:2 G#5:2 F#5:2 E5:6'),
        (1,25,'E4:12 F#4:4 A4:4 B4:4'),
        (1,32,'B4:4 G#4:4 F#4:4 E4:12'),
        (2,22,'A3:6 B3:6 C#4:12~'),
        (2,32,'F#3:6 E3:18'),
        (3,18,'F#2:8 A2:8 B2:8'),
        (3,31,'B2:8 G#2:8 F#2:8'),
    ]),
    '27f': ('cycle/appendix/contrapunctus-permutationum/score.json',[
        (0,53,'G5:2 Bb5:2 Eb5:2 G5:2 F5:4 D5:4'),
        (0,62,'Bb4:1 A4:1 G4:1 A4:1 D5:1 C5:1 Bb4:1 A4:1 G4:1 Bb4:1 C5:1 D5:1 E5:1 C5:1 D5:1 E5:1'),
        (2,12,'R:4 B3:4 A3:1 G3:1 E3:1 D3:1 C#3:1 E3:1 A3:1 G3:1'),
        (2,40,'Eb4:8 C4:1 Db4:1 Eb4:1 C4:1 Ab3:1 C4:1 Eb4:1 C4:1'),
        (2,62,'D4:8 Bb3:8'),
        (2,68,'A2:2 D3:2 F3:2 A3:2 G3:4 B3:4'),
        (3,72,'G2:2 D3:2 B2:2 D3:2 G3:2 D3:2 G2:4'),
    ]),
    '28f': ('extras/mobius-fugue/fugue.json',[
        (0,37,'D6:4 Eb6:4 G5:4 F5:4'),
        (1,10,'R:4 Eb5:12'),
    ]),
}


def earlier(k):
    if k=='03p':
        source=runpy.run_path(str(ROOT/'cycle/03-c-sharp-major/prelude.py'))
        # build() returns its complete score and also expects an output path.
        score=source['build'](out=os.devnull,second_draft=True)
        score['metadata']['score_tagline']='Second draft'
        return score
    if k=='11p':
        return json.loads((ROOT/'cycle/11-f-major/prelude.json').read_text())
    if k not in _ARCHIVE:
        return None
    path,readings=_ARCHIVE[k]
    score=json.loads((ROOT/path).read_text())
    voices=score['voices']
    bars=score['literal_bars']['bars']
    for i,bar,text in readings:
        bars[voices[i]['name']][bar-1]=text
    # Restore pre-review markings along with the written notes. Parse whole
    # parts to resolve ties spanning two bars, especially in the second violin.
    if k=='26f':
        score['metadata']['instrument']='Player piano: one melody at four speeds (4:3:2:1), converging'
        melody=score['canon']['melody'].split()
        melody[34]='A4:2'
        melody[-3]='F#4:2'
        score['canon']['melody']=' '.join(melody)
    if k=='27f':
        score['metadata']['instrument']='Keyboard - four independent voices'
    for i in {v for v,_,_ in readings}:
        part=voices[i]
        marks={e['t']:(e['v'],e['gate']) for e in part['events']}
        if k=='26f' and i==3:
            marks.update({104:(81,.975),184:(86,.975)})
        if k=='28f' and i==1:
            marks.update({37:(67,.975),40:(69,.975)})
        part['events']=events_for(bars[part['name']],score['metadata']['meter'])
        for event in part['events']:
            event['v'],event['gate']=marks[event['t']]
    return score
