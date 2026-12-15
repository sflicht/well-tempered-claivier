"""Checks for the complete Vespers edition, including the portable player."""
import base64
import json
import math
import subprocess
import zipfile

import engrave
from play import OUT, TEMP, notation, durations
import critic
import mirror


def check_score(name):
    s = json.loads((OUT/(name+'.json')).read_text())
    take = json.loads((OUT/(name+'-take.json')).read_text())
    events = [v['events'] for v in s['voices']]
    written = sorted((i, e['t'], e['d'], e['p']) for i, voice in enumerate(events) for e in voice)
    played = sorted((n[9], n[10], n[12], n[2]) for n in take['notes'])
    assert written == played, name
    assert take['end'] == math.prod(durations[name])
    assert all(b > a for a, b in zip(take['clock'], take['clock'][1:]))
    report = critic.analyse(s)['summary']
    for test in ('parallels_error', 'parallels_weak', 'beat_parallels', 'bad_doublings',
                 'dissonance_unresolved', 'dissonance_unverified'):
        assert report[test] == 0, (name, test, report[test])
    if name == 'mirror':
        mirror.check(s)
    if name == 'prelude':
        last = events[0][-1]
        assert (last['t'], last['d'], last['p']) == (130.5, 13.5, 76)
        assert abs(last['cents'] - TEMP[4] + 4800*math.log2(81/80)) < .002
        assert [e['t'] for e in events[4]] == [0, 48, 72, 96]
        assert all(abs(e['cents'] - TEMP[4]) < .002 for e in events[4])
        # The left hand plays the middle line whenever the two upper
        # voices get too far apart. The lowest staff goes to the pedals.
        left = False
        for tick in range(24*12):
            bar, step = divmod(tick, 12)
            if step in engrave.ALTO.get(bar+1, ()):
                left = not left
            hand = [e['p'] for i in (1, 2 if left else 0)
                    for e in events[i] if e['t'] <= tick/2 < e['t']+e['d']]
            if hand:
                assert max(hand)-min(hand) <= 12, (bar+1, step, hand)
    if name == 'after':
        assert len(events[0]) == len(events[1]) == 94
        for a, b in zip(events[0], events[1]):
            assert (a['t']+6, a['d'], a['p']-12) == (b['t'], b['d'], b['p'])
    notation.verify_xml(OUT/(name+'.musicxml'), take)
    notation.verify_midi(OUT/(name+'.mid'), take)
    assert (OUT/'plates'/(name+'.ly')).read_text() == engrave.source(name, s)
    print(name, len(written), 'attacks')
    return len(written)


def media():
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_chapters', '-show_streams',
        '-of', 'json', OUT/'Vespers.mp4']))
    streams = {s['codec_type']: s for s in info['streams']}
    v = streams['video']
    assert (v['width'], v['height'], int(v['nb_frames'])) == (1280, 720, 10624)
    assert abs(float(streams['audio']['duration']) - 442.633) < .002
    assert len(info['chapters']) == 4
    assert all(abs(float(x['start_time']) - y) < .002 for x, y in
               zip(info['chapters'], [0, 147.400, 233.626, 373.165]))
    with engrave.fitz.open(OUT/'Vespers.pdf') as doc:
        assert len(doc) == 10
    def book(page):
        return json.loads((OUT/page).read_text().split('const book=', 1)[1].split(';</script>', 1)[0])
    live, travel = book('index.html'), book('Vespers.html')
    files = travel.pop('files')
    assert live == travel
    expected = {'Vespers.pdf'}
    for part in live['parts']:
        keys = [k for k, label in part['options']] + list(range(len(part['score']['voices'])))
        expected.update(f"audio/{part['id']}-{key}.mp3" for key in keys)
    assert set(files) == expected and len(files) == 26
    for key, blob in files.items():
        assert base64.b64decode(blob, validate=True) == (OUT/key).read_bytes(), key
    with zipfile.ZipFile(OUT/'Vespers-Edition.zip') as archive:
        assert archive.testzip() is None
        for name in ('Vespers.html', 'Vespers.pdf', 'Vespers.mp3', 'Vespers-Grand.mp3', 'Vespers.flac'):
            assert archive.read(name) == (OUT/name).read_bytes(), name
    print('Film, book, 25 audio tracks and archive checked.')


if __name__ == '__main__':
    assert sum(map(check_score, durations)) == 1711
    media()
