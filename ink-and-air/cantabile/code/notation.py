"""Cantabile study scores and piano MIDI, with a read-back of both formats.

Use the existing Air engraving as the source for the inherited scores. Keep
its enharmonic spellings, polymetre, labels and ties. The two new manuscripts
go through the same repository MusicXML engraver. MIDI follows the recorded
performance, including staggered attacks, key releases and tuning differences.
"""
from bisect import bisect_right
from collections import defaultdict
import json
import math
import os
from pathlib import Path
from struct import pack, unpack_from
import sys
import xml.etree.ElementTree as ET

PPQ = 1920
CHANNELS = [i for i in range(16) if i != 9]
CYCLE = [f'{i:02}{k}' for i in range(1, 30) for k in ('pf' if i <= 24 else 'f')]


def check(ok, *why):
    if not ok:
        raise ValueError(' '.join(map(str, why)))


def ordered_parts(performance):
    voices = [[] for _ in performance['voices']]
    for n in performance['notes']:
        check(len(n) == 13 and 0 <= n[0] < n[1] and 0 <= n[9] < len(voices),
              performance['p'], 'bad note', n)
        voices[n[9]].append(n)
    for line in voices:
        line.sort(key=lambda n: n[0])
    return voices


def quarter(clock, seconds):
    # Invert the same piecewise linear clock used for the playhead.
    i = max(0, min(len(clock)-2, bisect_right(clock, seconds)-1))
    return .5*(i + (seconds-clock[i])/(clock[i+1]-clock[i]))


def tempo_us(clock):
    return [round(2_000_000*(b-a)) for a, b in zip(clock, clock[1:])]


def engrave(score, path, a):
    here = Path(__file__).resolve()
    repo = os.environ.get('CLAVIER_REPO')
    if not repo:
        repo = next(p for p in here.parents if (p/'tools/render_music.py').is_file())
    sys.path.insert(0, str(Path(repo)/'tools'))
    try:
        from render_music import create_musicxml
        # Give the pianist a pulse at each large change of character. The
        # manuscript's fine-grained performance curves would otherwise
        # print a new metronome mark nearly every bar. In Five Windows
        # measure the opening pulse from the pickup, after the silent count.
        first = min(n[10] for n in a['notes'])
        points = []
        for q in sorted({0, *(q for q,_ in a.get('cues', []))}):
            i = round(2*max(first,q))
            j = min(i+6, len(a['clock'])-1)
            if i >= j:
                continue
            bpm = round(30*(j-i)/(a['clock'][j]-a['clock'][i]))
            if not points or abs(bpm-points[-1][1]) >= 3:
                points.append([q,bpm])
        meta = dict(score['metadata'], tempo_map=points, bpm=points[0][1])
        create_musicxml(dict(score, metadata=meta), path)
    finally:
        sys.path.pop(0)


def pedals(a):
    last = 0
    for q, end, depth in a.get('pedal', []):
        check(last <= q < end and 0 < depth <= 1, 'invalid pedal', q, end, depth)
        yield q, depth
        yield end, 0.
        last = end


def mark_score(doc, a, inherited):
    root = doc.getroot()
    work = root.find('work/work-title')
    work.text = work.text.removesuffix(' • Air').removesuffix(' • Cantabile') + ' • Cantabile'
    title = root.find('movement-title')
    title.text = title.text.removesuffix(' · Air').removesuffix(' · Cantabile') + ' · Cantabile'
    tempi = [60_000_000/u for u in tempo_us(a['clock'])]
    lines = ordered_parts(a)
    check(len(root.findall('part')) == len(lines), a['p'], 'wrong number of parts')
    for part, (staff, line) in enumerate(zip(root.findall('part'), lines)):
        div = int(staff.findtext('.//divisions'))
        pos = first = 0
        # Playback changes needn't introduce additional visible tempo marks.
        timed = [(round(q*div), 'damper-pedal', f'{100*d:.3f}') for q,d in pedals(a)]
        if part == 0:
            timed.extend((i*div//2, 'tempo', f'{tempo:.7f}') for i,tempo in enumerate(tempi))
        timed.sort(reverse=True)
        for measure in staff.findall('measure'):
            original = list(measure)
            del measure[:]
            for el in original:
                if el.tag == 'sound' and 'tempo' in el.attrib:
                    continue
                if el.tag == 'direction':
                    # Preserve the units of the printed marks, including
                    # the scaled bars of XIX. The hidden clock below plays
                    # the exact pulse, even through gradual tempo changes.
                    met = el.find('.//metronome')
                    if met is not None and inherited:
                        q = (pos+int(el.findtext('offset', '0')))/div
                        tempo = tempi[min(len(tempi)-1, max(0, int(q*2)))]
                        # The engraver already selected the value that
                        # occupies one sounding quarter (a half in XIX).
                        met.find('per-minute').text = str(round(tempo))
                    for sound in el.findall('sound[@tempo]'):
                        el.remove(sound)
                if el.tag == 'note':
                    end = pos+int(el.findtext('duration'))
                    while timed and timed[-1][0] < end:
                        when, field, value = timed.pop()
                        sound = ET.SubElement(measure, 'sound', {field:value})
                        if when != pos:
                            ET.SubElement(sound, 'offset', sound='yes').text = str(when-pos)
                    if el.find('pitch') is not None and el.find("tie[@type='stop']") is None:
                        # MusicXML dynamics are percentages of MIDI velocity 90.
                        el.set('dynamics', f'{100*line[first][3]/90:.3f}')
                        first += 1
                    pos = end
                measure.append(el)
        check(first == len(line), a['p'], part, 'missing note heads')
        if timed:  # A final damper release may coincide with the last barline.
            check(len(timed) == 1 and timed[0] == (pos, 'damper-pedal', '0.000'),
                  a['p'], 'directions past end', timed)
            measure.insert(len(measure)-1, ET.Element('sound', {'damper-pedal':'0'}))
    ET.indent(doc, space='  ')


def verify_xml(path, a):
    """Reassemble ties, counting rests and the sounding lengths of tuplets."""
    staffs = ET.parse(path).findall('part')
    lines = ordered_parts(a)
    check(len(staffs) == len(lines), path, 'part count')
    pc = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
    signatures = []
    for i,(staff,line) in enumerate(zip(staffs, lines)):
        div = int(staff.findtext('.//divisions'))
        pos = heads = played = 0
        held = None
        changes = []
        for measure in staff.findall('measure'):
            for el in measure:
                if el.tag == 'attributes' and i == 0:
                    time = el.find('time')
                    if time is not None:
                        num = int(time.findtext('beats'))
                        den = int(time.findtext('beat-type'))
                        # MIDI requires the denominator as a power of two.
                        click = 36 if den == 8 and num%3 == 0 else 96//den
                        signatures.append((round(PPQ*pos/div), 0x58,
                                           bytes([num, int(math.log2(den)), click, 8])))
                    key = el.find('key')
                    if key is not None:
                        signatures.append((round(PPQ*pos/div), 0x59,
                                           pack('bb', int(key.findtext('fifths')),
                                                int(key.findtext('mode') == 'minor'))))
                if el.tag == 'sound':
                    q = (pos+int(el.findtext('offset','0')))/div
                    if 'tempo' in el.attrib:
                        check(i == 0 and 2*q == played, path, 'tempo position', q)
                        expected = a['clock'][played+1]-a['clock'][played]
                        check(abs(30/float(el.get('tempo'))-expected) < .000001,
                              path, 'tempo duration', q)
                        played += 1
                    if 'damper-pedal' in el.attrib:
                        changes.append((q, float(el.get('damper-pedal'))/100))
                if el.tag != 'note':
                    continue
                duration = int(el.findtext('duration'))
                pitch = el.find('pitch')
                if pitch is not None:
                    key = (12*(1+int(pitch.findtext('octave'))) + pc[pitch.findtext('step')]
                           + int(pitch.findtext('alter','0')))
                    if el.find("tie[@type='stop']") is None:
                        check(held is None, path, i, 'unterminated tie', pos)
                        held = line[heads]
                        check(abs(held[10]-pos/div) < .00005, path, i, 'onset', pos/div, held)
                        check(round(float(el.get('dynamics'))*.9) == held[3],
                              path, i, 'dynamics', pos)
                        heads += 1
                    check(held is not None and held[2] == key, path, i, 'pitch', key, pos/div)
                    if el.find("tie[@type='start']") is None:
                        check(abs(held[10]+held[12]-(pos+duration)/div) < .00005,
                              path, i, 'written release', held)
                        held = None
                else:
                    check(held is None, path, i, 'rest inside a tie')
                pos += duration
        check(held is None and heads == len(line), path, i, 'incomplete part')
        check(played == (0 if i else len(a['clock'])-1), path, 'tempo count')
        expected = [(round(q*div)/div, round(d,5)) for q,d in pedals(a)]
        check(len(expected) == len(changes)
              and all(q == x and abs(d-y) < .00001 for (q,d),(x,y) in zip(expected, changes)),
              path, 'pedal directions')
    return signatures


# Standard MIDI file primitives, following the Ink and Air editions.
def vl(value):
    check(0 <= value < 2**28, 'invalid MIDI delta', value)
    data = [value & 127]
    while value >= 128:
        value >>= 7
        data.append(128 | (value & 127))
    return bytes(reversed(data))


def meta(code, data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return bytes([255, code]) + vl(len(data)) + data


def track(events, end):
    data = bytearray()
    pos = 0
    for tick, order, payload in sorted(events):
        data.extend(vl(tick-pos) + payload)
        pos = tick
    data.extend(vl(max(0,end-pos)) + meta(47, b''))
    return b'MTrk'+pack('>I',len(data))+data


def write_midi(path, a, signatures):
    clock = a['clock']
    end = (len(clock)-1)*PPQ//2
    events = [(0,-1,meta(3,a['title']+' · Cantabile'))]
    events.extend((tick,0,meta(code,data)) for tick,code,data in signatures)
    events.extend((i*PPQ//2,1,meta(81,u.to_bytes(3,'big'))) for i,u in enumerate(tempo_us(clock)))
    events.extend((round(q*PPQ),2,meta(6,text)) for q,text in a.get('cues', []))
    tracks = [track(events,end)]
    # A voice is a separate, independently mutable track. The largest
    # scores use the MIDI port meta-event to keep bends independent.
    port = used = 0
    for name, line in zip(a['voices'],ordered_parts(a)):
        # Finger legato can let a key ring through two intervening strokes.
        # Allocate the least recently released channel for each new note.
        free = [0, 0]
        notes = []
        for n in line:
            t = round(PPQ*quarter(clock,n[0]))
            off = round(PPQ*quarter(clock,n[1]))
            ch = free.index(min(free))
            if free[ch] > t:
                ch = len(free)
                free.append(0)
            free[ch] = off
            notes.append((t,off,ch,n))
        if used+len(free) > len(CHANNELS):
            port += 1
            used = 0
        channels = CHANNELS[used:used+len(free)]
        used += len(free)
        events = [(0,-8,meta(3,name)),(0,-7,meta(33,bytes([port])))]
        for channel in channels:
            # Explicitly set pitch bend sensitivity to two semitones.
            events.append((0,-6,bytes([192+channel,0])))
            for j,(cc,value) in enumerate([(101,0),(100,0),(6,2),(38,0),(101,127),(100,127)]):
                events.append((0,-5+j,bytes([176+channel,cc,value])))
            for q,d in pedals(a):
                events.append((round(q*PPQ),1,bytes([176+channel,64,round(127*d)])))
        for t,off,ch,n in notes:
            channel = channels[ch]
            bend = round(8192+40.96*n[4])
            events.extend([(off,2,bytes([128+channel,n[2],0])),
                           (t,3,bytes([224+channel,bend&127,bend>>7])),
                           (t,4,bytes([144+channel,n[2],n[3]]))])
        tracks.append(track(events,end))
    path.write_bytes(b'MThd'+pack('>IHHH',6,1,len(tracks),PPQ)+b''.join(tracks))


def verify_midi(path, a):
    """Decode the written stream, integrate its tempo changes in real time,
    and check each hammer, key release, tuning bend, velocity and pedal.
    """
    data = path.read_bytes()
    lines = ordered_parts(a)
    length, kind, ntracks, ppq = unpack_from('>IHHH',data,4)
    check(data[:4] == b'MThd' and (length,kind,ntracks,ppq) == (6,1,len(lines)+1,PPQ),
          path, 'invalid MIDI header')
    cursor = 14
    def read_vl():
        nonlocal cursor
        value = 0
        while True:
            byte = data[cursor]
            cursor += 1
            value = value*128+(byte&127)
            if byte < 128:
                return value

    tickmap, seconds, seconds_per_tick = [], [], []
    def time(tick):
        j = bisect_right(tickmap,tick)-1
        return seconds[j]+(tick-tickmap[j])*seconds_per_tick[j]

    owners = set()
    for track_id in range(ntracks):
        check(data[cursor:cursor+4] == b'MTrk',path,'track header')
        size, = unpack_from('>I',data,cursor+4)
        cursor += 8
        end = cursor+size
        tick = index = 0
        port = None
        done = False
        sounding = {}
        bends = {}
        channels = set()
        pedal = defaultdict(list)
        while cursor < end:
            tick += read_vl()
            status = data[cursor]
            cursor += 1
            if status == 255:
                tag = data[cursor]
                cursor += 1
                size = read_vl()
                payload = data[cursor:cursor+size]
                cursor += size
                if tag == 81:
                    check(track_id == 0 and tick == len(tickmap)*ppq//2, path, 'tempo location')
                    sec = time(tick) if tickmap else 0
                    check(abs(a['clock'][len(tickmap)]-sec) < .0002, path, 'tempo drift', sec)
                    seconds.append(sec)
                    tickmap.append(tick)
                    seconds_per_tick.append(int.from_bytes(payload,'big')/1e6/ppq)
                elif tag == 33:
                    port, = payload
                elif tag == 47:
                    done = True
                    check(cursor == end, path, 'premature end of track')
                continue
            voice, channel = divmod(status,16)
            check(track_id and channel != 9 and port is not None, path, 'invalid MIDI channel')
            channels.add(channel)
            key = data[cursor]
            cursor += 1
            if voice == 12:
                check(key == 0,path,'expected grand piano')
                continue
            value = data[cursor]
            cursor += 1
            check(key < 128 and value < 128,path,'invalid MIDI data byte')
            if voice == 11:
                if key == 64:
                    pedal[channel].append((tick,value))
            elif voice == 14:
                check(channel not in sounding,path,'bend while playing')
                bends[channel] = (128*value+key-8192)/40.96
            elif voice == 9:
                check(channel not in sounding, path, 'overlapping channel')
                n = lines[track_id-1][index]
                check(key == n[2] and value == n[3] and abs(bends[channel]-n[4]) <= .013,
                      path, track_id, 'wrong note', n)
                check(abs(time(tick)-n[0]) < .001,path,track_id,'wrong attack',n)
                sounding[channel] = n
                index += 1
            elif voice == 8:
                n = sounding.pop(channel)
                check(n[2] == key and abs(time(tick)-n[1]) < .001,
                      path, track_id, 'wrong key release',n)
            else:
                raise ValueError(f'Unexpected MIDI message {status}')
        check(done and cursor == end and not sounding, path, 'incomplete MIDI track')
        if track_id:
            check(index == len(lines[track_id-1]), path, track_id, 'MIDI note count')
            for ch in channels:
                check((port,ch) not in owners, path, 'shared MIDI channel',port,ch)
                owners.add((port,ch))
                check(pedal[ch] == [(round(q*ppq),round(127*d)) for q,d in pedals(a)],
                      path, 'pedal mismatch', ch)
        else:
            check(len(tickmap) == len(a['clock'])-1
                  and abs(time(len(tickmap)*ppq//2)-a['clock'][-1]) < .0002,
                  path, 'MIDI clock length')
    check(cursor == len(data),path,'unexpected trailing MIDI data')


def build(dest, originals, scores):
    """Write and validate all 55 pairs of .musicxml and .mid files."""
    dest, originals = Path(dest), Path(originals)
    folder = dest/'scores'
    folder.mkdir(parents=True,exist_ok=True)
    count = 0
    for name in CYCLE+['stay','eight']:
        a = json.loads((dest/'performances'/(name+'.json')).read_text())
        xml = folder/(name+'.musicxml')
        mid = folder/(name+'.mid')
        if name in ('stay','eight'):
            engrave(scores[name],xml,a)
            doc = ET.parse(xml)
        else:
            doc = ET.parse(originals/'notation'/xml.name)
        mark_score(doc,a,name in CYCLE)
        doc.write(xml, encoding='utf-8', xml_declaration=True)
        signatures = verify_xml(xml,a)
        write_midi(mid,a,signatures)
        verify_midi(mid,a)
        count += len(a['notes'])
    print(f'Checked 55 MusicXML and 55 Type 1 MIDI scores, {count:,} written and performed notes.')
