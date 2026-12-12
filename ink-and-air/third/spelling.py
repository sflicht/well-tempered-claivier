"""Chromatic inflections in the last eight pairs, in LilyPond's Dutch names.

The little manuscripts pass concert MIDI numbers to the common copyist.
Recover the notes' harmonic functions here, before either engraving path.
Ordinary notes of the key keep the copyist's defaults.
"""

# Pitch classes are C = 0. These are decisions for these particular scores.
_INFLECTIONS = {
    # A flat. XVII's two B naturals turn back to C, while E leads to F.
    '17': {2: 'd', 4: 'e', 11: 'b'},
    # G sharp minor. The dominant itself has a leading note in the
    # prelude, mm. 22–25, and in m. 5 of the fugue. B sharp is also
    # the final major third. A natural belongs to the C sharp episode.
    '18': {0: 'bis', 2: 'cisis', 5: 'eis', 7: 'fisis', 9: 'a'},
    # A major. The two dances turn into F sharp minor. The fugue also
    # touches B minor in mm. 30–32, with A sharp against F sharp.
    '19': {3: 'dis', 5: 'eis', 7: 'g', 10: 'ais'},
    # A minor. See the B minor entry below for the exceptional A sharp.
    '20': {1: 'cis', 3: 'dis', 6: 'fis', 8: 'gis', 10: 'bes'},
    # B flat major. The G minor reply needs F sharp under the four calls.
    '21': {1: 'cis', 4: 'e', 6: 'fis', 8: 'aes', 11: 'b'},
    # B flat minor. D flat descends through C flat to B flat in m. 18
    # over the same inflection in the bass. D natural turns up to E flat
    # a bar later and supplies the major third in the fugue's last bar.
    '22': {1: 'des', 2: 'd', 4: 'e', 6: 'ges', 7: 'g', 9: 'a', 11: 'ces'},
    # B major. Successive sharp-side entries in D sharp minor and
    # G sharp minor. The return through E major restores A natural.
    '23': {2: 'cisis', 5: 'eis', 7: 'fisis', 9: 'a'},
    # B minor. E sharp is the leading note of F sharp minor. Keep it
    # in the descending F sharp, E sharp, E natural of the fugue too.
    '24': {0: 'c', 3: 'dis', 5: 'eis', 8: 'gis', 10: 'ais'},
}


def refine(k, s):
    """Set only written accidentals. Return the same score for convenience."""
    choices = _INFLECTIONS[k[:2]]
    for i, v in enumerate(s['voices']):
        for e in v['events']:
            pc = e['p'] % 12
            name = choices.get(pc)
            # XX, fugue, m. 19. The last eighth of the soprano's entry
            # turns B–A sharp–B over F sharp. In mm. 23–26 that same
            # piano key is B flat in the D minor passage.
            if k == '20f' and i == 0 and pc == 10 and e['t'] == 75.5:
                name = 'ais'
            if name is not None:
                natural = 'c d ef g a b'.index(name[0])
                alter = name[1:].count('is') - name[1:].count('es')
                assert (natural + alter) % 12 == pc, (k, i, e, name)
                e['spell'] = name
    return s
