"""Assemble a self-contained score player, optionally embedding the recordings."""
from pathlib import Path
from paths import AIR
import base64
import json
import math

here = Path(__file__).resolve().parent

def data_uri(file, mime):
    return 'data:'+mime+';base64,'+base64.b64encode(file.read_bytes()).decode('ascii')

def timeline(q, xs, ys):
    """Piecewise linear correspondence of two lists of landmarks."""
    from bisect import bisect_right
    i = max(0, min(len(xs)-2, bisect_right(xs, q)-1))
    return ys[i] + (q-xs[i])*(ys[i+1]-ys[i])/(xs[i+1]-xs[i])

def version(item, label, folder, embed):
    score = item['score']
    seconds = round(float(score['seconds']), 5)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('Invalid duration')
    clock = list(map(float, score['clock']))
    end = float(score['end'])
    anchors = list(map(float, item.get('anchors', [0, end])))
    if (not anchors or anchors[0] != 0 or anchors[-1] != end or
        any(a >= b for a,b in zip(anchors, anchors[1:]))):
        raise ValueError('Anchors must increase from 0 to score end')
    if len(clock) < 2 or any(a >= b for a,b in zip(clock, clock[1:])):
        raise ValueError('Clock values must increase')
    def time(q):
        t = max(0, min(len(clock)-1, float(q)*2))
        j = int(t)
        return round(clock[j] + (t-j)*(clock[min(j+1, len(clock)-1)]-clock[j]), 5)
    markers = {}
    for q, text in score.get('cues', []):
        if 0 <= q < end and text:
            markers[time(q)] = str(text)
    if not markers or min(markers) > .2:
        markers[0] = 'Opening'
    cues = sorted(markers.items())
    if cues[0][0] > 0:
        cues[0] = (0, cues[0][1])
    # Include only what is drawn and the half-beat clock for correspondence.
    notes = sorted([round(e[0],4), round(e[1],4), e[2], round(e[3]*e[6]), e[9], e[11]]
                   for e in score['notes'])
    def recording(path):
        return data_uri(folder/path, 'audio/mpeg') if embed else str(path)
    takes = [[str(key), recording(path)] for key, path in item['takes'].items()]
    focus = [recording(path) for path in item.get('focus', [])]
    if focus and len(focus) != len(score['voices']):
        raise ValueError(item['title']+' needs one focus mix per voice')
    if not takes or not notes:
        raise ValueError(item['title']+' needs a recording and note events')
    bars = [time(i*score['meter']) for i in range(math.ceil(end/score['meter']))]
    descriptions={'Revised':'New score · New performance',
                  'Pulse':'Earlier score · New performance',
                  'First':'Earlier score · Earlier performance'}
    return dict(title=item['title'], subtitle=item.get('subtitle',''), group=item.get('group',''),
                credit=item.get('credit',''), seconds=seconds, cues=cues, voices=score['voices'],
                notes=notes, bars=bars, takes=takes, focus=focus, label=label,
                description=item.get('description', descriptions.get(label, '')),
                clock=clock, anchors=anchors, listen=[])

def movement(item, folder, embed):
    editions = item.get('versions', {'':item})
    if not editions:
        raise ValueError('No editions for '+item['title'])
    versions = [version({**item, **v}, label, folder, embed) for label,v in editions.items()]
    ref = versions[0]['anchors']
    for v in versions:
        anchors = v['anchors']
        if len(anchors) != len(ref):
            raise ValueError('All versions must have the same number of landmarks')
        for q, text in item.get('listen', []):
            if not 0 <= q < ref[-1]:
                raise ValueError('Listen point outside first version')
            at = 2*timeline(q, ref, anchors)
            j = min(int(at), len(v['clock'])-2)
            lo,hi = v['clock'][j:j+2]
            v['listen'].append([round(lo + (at-j)*(hi-lo),5), str(text)])
    return dict(title=item['title'], subtitle=item.get('subtitle',''), group=item.get('group',''),
                seconds=versions[0]['seconds'], finish=item.get('finish',False), versions=versions)

def build(manifest, dest, embed=False):
    """Generate an offline page. MP3 paths are relative to dest.parent.

    For each work use a 'versions' mapping in preferred order, with score
    and takes keyed as for the original single edition. Optional 'anchors'
    are corresponding written quarter positions for that version, starting
    with 0 and ending with score['end']. Any 'listen' links on the work are
    (quarter, label) pairs in the first version's score.
    """
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tracks = [movement(item,dest.parent,embed) for item in manifest]
    if not tracks:
        raise ValueError('Empty programme')
    def read(name):
        return (here/name).read_text(encoding='utf8')
    page = read('page.html')
    values = {'style':read('page.css'), 'drawing':read('river.js'), 'player':read('room.js'),
              'roman':data_uri(AIR/'type/Roman.woff','font/woff'),
              'italic':data_uri(AIR/'type/Italic.woff','font/woff'),
              'license':(AIR/'type/OFL.txt').read_text(encoding='utf8'),
              'music':json.dumps(tracks,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')}
    for tag, value in values.items():
        marker = '/*'+tag+'*/'
        assert marker in page, tag
        page = page.replace(marker, value)
    dest.write_text(page, encoding='utf8')
    return dest
