"""Assemble a self-contained player, optionally embedding the recordings."""
from pathlib import Path
import base64
import json
import math

here = Path(__file__).resolve().parent

def data_uri(file, mime):
    return 'data:'+mime+';base64,'+base64.b64encode(file.read_bytes()).decode('ascii')

def movement(item, folder, embed):
    score = item['score']
    seconds = round(float(score['seconds']), 5)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('Invalid duration')
    clock = score['clock']
    def time(q):
        t = max(0, min(len(clock)-1, float(q)*2))
        j = int(t)
        return round(clock[j] + (t-j)*(clock[min(j+1, len(clock)-1)]-clock[j]), 4)
    markers = {}
    for q, label in score.get('cues', []):
        if 0 <= q < score['end'] and label:
            markers[time(q)] = str(label)
    if not markers or min(markers) > .2:
        markers[0] = 'Opening'
    cues = sorted(markers.items())
    if cues[0][0] > 0:
        cues[0] = (0, cues[0][1])
    # Include only what's drawn. Keep the note's sounding gate, pitch,
    # energy, instrument index within the score and theme emphasis.
    notes = sorted([round(e[0],4), round(e[1],4), e[2], round(e[3]*e[6]), e[9], e[11]]
                   for e in score['notes'])
    def recording(path):
        return data_uri(folder/path, 'audio/mpeg') if embed else str(path)
    takes = [[str(label), recording(path)] for label, path in item['takes'].items()]
    focus = [recording(path) for path in item.get('focus', [])]
    if focus and len(focus) != len(score['voices']):
        raise ValueError(item['title']+' needs one focus mix per voice')
    if not takes or not notes:
        raise ValueError(item['title']+' needs a recording and note events')
    bars = [time(i*score['meter']) for i in range(math.ceil(score['end']/score['meter']))]
    return dict(title=item['title'], subtitle=item.get('subtitle',''), group=item.get('group',''),
                credit=item.get('credit',''), seconds=seconds, cues=cues, voices=score['voices'],
                notes=notes, bars=bars, takes=takes, focus=focus)

def build(manifest, dest, embed=False):
    """Generate an offline page. Takes and focus mixes must be local MP3s relative to dest.parent."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tracks = [movement(item,dest.parent,embed) for item in manifest]
    if not tracks:
        raise ValueError('Empty programme')
    def read(name):
        return (here/name).read_text(encoding='utf8')
    page = read('page.html')
    values = {'style':read('page.css'), 'drawing':read('river.js'), 'player':read('room.js'),
              'roman':data_uri(here/'type/Roman.woff','font/woff'),
              'italic':data_uri(here/'type/Italic.woff','font/woff'),
              'license':read('type/OFL.txt'),
              'music':json.dumps(tracks,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')}
    for tag, value in values.items():
        marker = '/*'+tag+'*/'
        assert marker in page, tag
        page = page.replace(marker, value)
    dest.write_text(page, encoding='utf8')
    return dest
