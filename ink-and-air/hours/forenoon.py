"""VII, VIII, X, XI and XII for the Hours edition, including both fugues VIII.

The manuscript patches use score quarters for positions and eighths for
durations. All pitches are written here. Keep the shared pulse of Cantabile II
and shape an answer with two hands moving independently on that pulse.
"""
from copy import deepcopy

NOTES = {
    '07p': ('Wachet auf', 'At the end the bass takes up the bells that first rang high above the chorale.', 166),
    '07f': ('The two choirs', 'The two choirs keep interrupting one another. At last the bells make space for the tenor to finish the tune.', 152),
    '08p': ('Night loom', 'As the shuttle slows, listen to the tune above it. Its last phrase will open the fugue.', 108),
    'eight': ('As long as you stay', 'The soprano holds B♭. The C♭ that followed it so closely at the start now belongs to the bass, nearly three octaves away.', 109),
    '08f': ('The slow voice', 'After the guest has sung, listen for E♭–B♭–C♭ in the tenor. The soprano follows one quarter note later, two octaves higher.', 158),
    '10p': ('Aria e Presto', 'Follow the middle voice as it leaves the rocking figure. The last note of the Presto still needs an answer.', 40),
    '10f': ('O Lamm Gottes', 'The two choirs find the beginning of the aria again. The bass descends by semitones before the chorale returns for its last line.', 237),
    '11p': ('Two knocks', 'The two high Cs get a softer reply an octave below. This time the tune slips up a semitone into D♭.', 69),
    '11f': ('The last lesson', 'The trumpet enters a semitone too high. Listen for the two knocks again when the violin offers a private lesson.', 164),
    '12p': ('The name, three times', 'Between the walking bass and the two crosses, the alto sings the principal subject of The Art of Fugue in half its written time.', 48),
    '12f': ('Four subjects', 'The crossing notes of the prelude come back in the bass. As the last of them resolves, the soprano begins to spell B–A–C–H.', 246),
}

# The principal theme, including the turn, in F minor. Its notes last
# exactly half as long on the page as those of the soprano at q164.
THEME = 'f3/2 c4/2 ab3/2 f3/2 e3/2 f3 g3 ab3/2.5 bb3/0.5 ab3/0.5 g3/0.5 f3/2'

# part, start, stop, notes, velocity, gate
INK = {
    '07p': [
        # Keep the tenor whole. Step against its first rising third and
        # let the bass pick up the end of the obbligato in the ninth bar.
        (2, 16, 19, 'eb2/4 c3/2', 49, .935),
        (2, 29, 30, 'f2/2', 49, .92),
        (2, 35, 36, 'bb2 d3', 51, .88),
        (2, 43, 44, 'd3/2', 50, .94),
        (2, 50, 52, 'c3/2 eb3/2', 48, .938),
        (2, 89, 90, 'd3/2', 48, .923),
        # Answer the high chime of bar 21 from its own height.
        (0, 91, 96, 'f5/2 bb5 g5/0.5 eb5/0.5 eb5/2 d5/0.5 c5/0.25 d5/0.25 eb5/0.5 c5/0.5 ab4 bb4/0.5 c5/0.5', 56, .9),
        (2, 98, 100, 'c3/4', 46, .924),
    ],
    '07f': [
        (1, 172, 176, 'g4/2 ab4/6', 53, .968),
        (3, 178, 179, 'f2/2', 50, .943),
        (1, 188, 192, 'c4 d4 f4 g4 ab4/4', 54, .955),
    ],
    # The bass now rises from C flat while the soprano descends.
    '08p': [(2, 111, 114, 'ab2/6', 46, .979)],
    'eight': [(1, 44, 45, 'gb3 db4', 49, .956)],
    # An answer before the question. Delay the fall from C flat
    # so the tenor's B flat gives way under the soprano's C flat.
    '08f': [(2, 158, 166, 'gb3/2 eb3/2 bb3/2 cb4/3 bb3 f3/2 d3/4', 55, .981)],
    '10p': [
        (1, 40, 52, 'g3 b3 c4 b3 a3 g3 f#3 a3 b3 a3 g3 f#3 e3 g3 a3 b3 a3 g3 f#3 e3 d#3 f#3 d#3 a3', 43, .957),
        # The counter-line turns its first third around at both exchanges.
        (0, 80, 82, 'd5 b4 e5 c#5', 57, .876),
        (0, 104, 106, 'g4 e4 a4 f#4', 55, .876),
    ],
    '10f': [
        # Take the lament from bars 2–4 of the prelude into 12/8.
        # Two long steps, then four short ones. Keep the first two Es
        # of the aria and push the third a little beyond its own bass.
        (2, 237, 249, 'e3/6 d#3/6 d3/3 c#3/3 c3/3 b2/3', 54, .991),
        (1, 237, 249,
         'e5/3 e5/2 d#5 e5/2 d#5 f#5/0.5 g5/0.5 f#5/0.5 e5/0.5 d#5/0.5 c#5/0.5 '
         'b4 c5/0.5 b4/0.5 a4/0.5 g4/0.5 g4/0.5 f#4/0.5 e4/0.5 f#4/0.5 g4/0.5 b4/0.5 '
         'c5 b4/0.5 a4/0.5 g4/0.5 f#4/0.5 f#4 g4/0.5 f#4/0.5 e4', 57, .955),
    ],
    # Keep the incorrect trumpet entry. Change the return to the
    # home key, including the tail of the inversion in the violino.
    '11f': [
        (3, 197, 198, 'ab2/0.5 c3/0.5 db3/0.5 eb3/0.5', 40, .934),
        (1, 203.5, 204, 'c5', 52, .762),
        (3, 210.75, 213, 'c3/0.5 g3/0.5 a3/0.5 bb3/0.5 g3/0.5 c3/0.5 a2/0.5 bb2/0.5 c3/0.5', 59, .922),
    ],
    '12p': [
        (2, 5, 6, 'bb2 g2', 46, .94),
        (2, 9, 10, 'd3 db3', 48, .94),
        (0, 38, 40, 'd5 b4 c5 ab4', 58, .98),
        (1, 48, 57, THEME, 59, .984),
        (1, 57, 60, 'c4/2 db4/2 c4/2', 50, .958),
        (2, 48, 57, 'f2 ab2 f3 f3 c3 c3 ab2 ab2 c3 c3 c3 c3 c3 c3 d3 d3 f2/2', 43, .86),
    ],
    '12f': [(3, 246, 254, 'c3/2 db3/2 c3/2 b2/2 c3/4 f3/4', 59, .974)],
}

# Individual dynamic inflections in MIDI units. Shape the spaces between
# the entries. Several of these are decrescendos beneath a sustained note.
LINES = {
 '07p': [(0,16,0,-2,2), (16,23,1,5,1), (76,82,0,2,-2), (91,96,0,3,-3), (166,176,2,5,0), (176,184,1,2,-2)],
 '07f': [(16,28,1,3,0), (44,49,0,-2,2), (88,93,3,2,5), (108,112,1,4,1), (112,116,2,4,1), (152,156,1,3,-1), (156,172,2,4,1), (178,184,2,4,-1), (188,192,1,3,0)],
 '08p': [(0,12,1,-1,-3), (48,59,0,-1,3), (96,103,1,2,-2), (108,114,2,0,3), (114,120,1,3,0), (120,126,0,2,-5)],
 'eight': [(0,6,1,0,3), (42,45,1,-2,2), (78,81,1,2,4), (83,86,1,1,-3), (90,96,2,3,1), (109,114,1,-3,-1), (111,115,2,-1,-4), (123,129,0,3,0), (134,141,1,1,4)],
 '08f': [(18,30,3,3,-2), (50,58,2,1,-3), (70,80,3,4,0), (104,114,3,4,1), (130,135,0,-4,0), (144,154,3,4,1), (159,163,2,5,0), (160,164,0,0,3)],
 '10p': [(0,4,1,-3,0), (4,16,2,3,0), (40,44,1,1,4), (44,52,1,3,-2), (68,76,0,2,0), (78,84,2,1,3), (108,116,2,-3,-1), (136,140,0,2,-3)],
 '10f': [(13.5,24,2,3,0), (42,66,0,2,-3), (108,126,2,3,0), (132,155,1,3,1), (216,228,2,3,0), (237,241,1,-4,0), (240,248,2,4,0), (247,251,1,0,-4), (252,259,0,3,0), (281,288,1,-1,-4)],
 '11p': [(9,15,1,3,-1), (40.5,42,1,3,0), (69,72,0,2,-5), (72,76,0,-2,2), (90,97,1,4,0), (99,104,0,0,3), (111,118,1,1,-3)],
 '11f': [(8,16,1,3,-1), (64,69,3,3,0), (136,140,2,3,0), (164,168,1,3,1), (168,172,0,0,-5), (173,176,3,4,0), (196,200,1,-2,3), (210,214,2,4,0), (227,229,0,0,-3), (229.5,232,3,1,-3)],
 '12p': [(0,4,0,1,3), (6,10,0,4,-2), (32,40,2,3,0), (38,40,0,1,-3), (48,56,0,-2,1), (48,57,1,1,4), (53,57,2,-2,0), (57,64,0,0,-4)],
 '12f': [(2,12,2,-2,3), (49,58,2,1,4), (102,110,2,3,0), (134,143,2,3,-1), (164,174,0,2,-1), (196,204,1,1,-3), (200,220,4,3,-1), (224,232,3,3,0), (234,240,1,4,0), (246,251,3,3,-1), (250,258,0,3,0), (258,263,2,2,-1)],
}

def revise(code, s, a):
    from interpret import insert, cue
    import performance
    s, a = deepcopy((s,a))
    v = s['voices']
    for patch in INK.get(code, ()):
        insert(s,*patch)
    if code == '11f':
        for voice in v:
            for e in voice['events']:
                if e['t']==211:
                    e.pop('arpeggio',None)
    cues = {
        '07p': [(92,'An answer to the high bells')],
        '07f': [(188,'The alto slips through')],
        '08p': [(111,'The bass rises')],
        'eight': [(44,'A step before the turn')],
        '08f': [(159,'The tenor leads')],
        '10p': [(0,'Aria'), (4,'The lament'), (40,'The middle voice'), (68,'Presto'), (108,'A canon'), (138,'An open question')],
        '10f': [(234,'The chorale alone'), (237,'The lament from the aria')],
        '11p': [(118.5,'Wait for the two Cs')],
        '11f': [(210.75,'The violin turns')],
        '12p': [(48,'The fourth subject, hidden in the alto')],
        '12f': [(246,'The cross from the prelude')],
    }
    for q, label in cues[code]:
        cue(s,q,label)
    a['cues']=sorted([(t,name) for t,name in a['cues'] if t not in dict(cues[code])] + cues[code])
    if code in ('08f','10f','12p','12f'):
        i,t,label = {
          '08f':(2,159,'The fifth'),
          '10f':(2,237,'The lament'),
          '12p':(1,48,'Contrapunctus I'),
          '12f':(3,246,'BWV 857'),
        }[code]
        s['subject_entries'].append(dict(voice=i,t=t,label=label))
        s['subject_entries'].sort(key=lambda x:x['t'])
        a['entries']=deepcopy(s['subject_entries'])
    clock = a['clock']
    def sec(q):
        u=q*2
        k=min(int(u),len(clock)-2)
        return clock[k]+(u-k)*(clock[k+1]-clock[k])
    old={(n[9],n[10]):n for n in a['notes']}
    out=[]
    for i,voice in enumerate(v):
        line=voice['events']
        for j,e in enumerate(line):
            q,p,d=e['t'],e['p'],e['d']
            oldrow=old.get((i,q))
            new=any(i==part and l<=q<r for part,l,r,*_ in INK.get(code,()))
            dur=sec(q+d)-sec(q)
            if not new:
                assert oldrow is not None and oldrow[2]==p, (code,i,q,p)
                n=oldrow[:]
                if n[12]!=d:
                    n[12]=d
                    n[1]=round(n[0]+dur*e.get('gate',.94),6)
            else:
                lag=.003*(1-i) if i<3 else -.005
                at=max(0,sec(q)+lag)
                bend=performance.well[p%12] if code in ('10p','10f','08f','12p','12f') else 0.
                accent=1 if q%1==0 else -1
                if code=='10f':accent=2 if q%1.5==0 else -1
                if code=='12p' and i==1:accent=1 if d>=1 else -1
                head=int((code=='12p' and i==1 and q<57) or (code=='12f' and q<250)
                         or (code=='10f' and i==2) or (code=='08f' and 159<=q<163))
                n=[round(at,6),round(at+dur*e['gate'],6),p,e['v']+accent,round(bend,4),0,1,0,0,i,q,head,d]
            for l,r,part,lo,hi in LINES[code]:
                if i==part and l<=q<r:
                    n[3]+=round(lo+(hi-lo)*(q-l)/(r-l))
            if code in ('10p','12p','11f') and i==2 and j+1<len(line) and line[j+1]['p']==p:
                n[1]=min(n[1],n[0]+dur*.88)
            if code=='10p' and q==139:
                n[1]=min(a['scoreTime'],n[0]+dur*.986)
            n[1]=round(min(n[1],a['scoreTime']),6)
            n[3]=max(18,min(90,n[3]))
            e['v']=n[3]
            e['gate']=round((n[1]-n[0])/dur,5)
            if new:
                e['bar']=int(q/a['meter'])+1
            out.append(n)
    a['notes']=sorted(out)
    # Avoid washing out the attacks inside the chromatic lines.
    for row in a.get('pedal',[]):
        q=row[0]
        if (code=='10f' and 237<=q<249) or (code=='12f' and 246<=q<250) or (code=='12p' and 48<=q<57):
            row[2]=min(row[2],.38)
    return s,a


def proof():
    """Read the nested themes back from both manuscripts on the same clock."""
    import house  # resolve the Cantabile and critic imports when run alone
    import session
    from critic import analyse

    pages = {}
    def word(code, part, left=0, right=10000):
        return [(n['p'],n['d']) for n in pages[code]['voices'][part]['events']
                if left <= n['t'] < right]

    for code in NOTES:
        initial, old = session.piece(code)
        s, a = revise(code, initial, old)
        pages[code] = s
        assert a['clock'] == old['clock']
        assert len(a['notes']) == sum(len(v['events']) for v in s['voices'])
        report = analyse(s)
        for flag in ('parallels_error','parallels_weak','bad_doublings','reach_errors'):
            assert report['summary'][flag] == 0, (code,flag)
        assert [x['loc'] for x in report['beat_parallels']] == (
            ['b54.1'] if code=='12f' else [])
        assert [x['loc'] for x in report['dissonance'] if x['sev']=='error'] == (
            ['b42.4', 'b43.2', 'b43.2', 'b43.3', 'b43.3', 'b43.3', 'b43.4']
            if code=='11f' else [])
        cantus = {'07p':1, '10f':0}.get(code)
        if cantus is not None:
            assert word(code,cantus) == [(e['p'],e['d']) for e in initial['voices'][cantus]['events']]
    assert word('08p',0,120)==word('eight',1,0,6)
    assert [p+24 for p,d in word('08f',2,159,162)] == [p for p,d in word('08f',0,160,162.75)]
    assert [p for p,d in word('10p',2,4,16)] == [p for p,d in word('10f',2,237,249)]
    assert word('12p',1,48,57) == [(p-24,d/2) for p,d in word('12f',0,164,182)]
    assert word('12p',0,0,4) == [(p+24,d) for p,d in word('12f',3,246,250)]
    print('Verified the chorales, the two fifths of VIII, the lament of X and both exchanges in XII.')


if __name__=='__main__':
    proof()
