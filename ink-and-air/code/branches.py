"""The Forking Garden. Retune the four middle alternatives on their existing pulse."""
def retouch(bits,src):
    _,b,c=map(int,bits)
    def pitch(changes):
        for voice,edits in zip(src['voices'],changes):
            for note in voice['events']:
                if note['t'] in edits:
                    note['p']=edits[note['t']]
    if not b:
        # Keep the two simultaneous versions of the call. The original
        # tenor Eb is exposed against the bass D once, then falls to D.
        # After the fifth bar the descent continues through F7 to Bb.
        pitch([{50.5: 69, 53.5: 74, 58.5: 65, 59: 69, 59.5: 72},
               {49: 65, 51: 58, 52.5: 55, 55: 60, 57: 55, 58: 62, 60: 62, 60.5: 60, 62: 55, 63.5: 65, 67: 60, 68: 62},
               {55.5: 55, 56.5: 54, 57: 51, 64: 53, 68: 53, 71: 54, 71.5: 50},
               {64: 41, 67: 41, 68: 46, 71: 38}])
    else:
        # Keep all four rapid calls. Lead the upper counterlines back up
        # before the answering bird can get trapped in their wake.
        pitch([{52: 79, 52.5: 84, 53: 82, 53.5: 79, 58: 77, 58.5: 79, 59: 77, 59.5: 74, 67.5: 72, 68.5: 67, 70.5: 74},
               {49: 67, 55: 65, 60: 65, 63: 65, 64: 69, 69.5: 62},
               {49: 55, 53: 55, 55: 60, 58: 60, 60: 62, 61: 58, 62: 58, 63: 60, 67.5: 57, 68: 55, 71: 54, 71.5: 54},
               {49.5: 48, 50.5: 43, 53: 39, 55.5: 46, 56.5: 41, 57: 46, 58: 45, 59: 41, 61: 46, 63: 41, 67: 48, 71: 38}])
    if not c:
        # The first four entries keep the whole call. Place the fourth
        # an octave below, and launch the new swoop on Bb, over Ab.
        pitch([{78: 72, 79.5: 77, 80: 79, 80.5: 81, 81: 82, 81.5: 81, 82: 79, 82.5: 77, 83: 75, 83.5: 74, 84: 70, 85.5: 77, 86: 74, 86.5: 70, 87: 79, 88: 77, 88.5: 75, 89: 74, 89.5: 72, 90: 70, 90.5: 74, 91: 72, 91.5: 70, 92: 70, 92.5: 69},
               {81: 67, 82: 70, 82.5: 67, 83: 67, 84: 65, 86: 67, 86.5: 65, 87: 70, 88: 69, 88.5: 63, 89: 67, 89.5: 63, 90: 65, 93.5: 57, 94: 60, 94.5: 62, 95.5: 54},
               {84: 62, 84.5: 60, 85: 58, 85.5: 60, 86: 55, 87: 55, 89: 58, 89.5: 55, 91: 55, 91.5: 55, 92: 54, 92.5: 50, 93: 50, 94: 54, 95: 50},
               {73: 46, 74: 43, 77: 48, 79: 46, 80: 41, 81: 36, 82.5: 43, 83: 39, 83.5: 36, 84: 44, 85: 43, 85.5: 41, 86: 39, 86.5: 38, 87: 39, 90: 41, 92: 38, 95: 38}])
    else:
        # Keep the treble, including the B natural. Give its descent a
        # tonic minor six-four on D instead of doubling the leading tone.
        pitch([{},
               {74: 60, 74.5: 63, 76: 62, 77: 67, 78: 67, 84: 58, 85: 55, 91: 58, 92: 60},
               {80: 55, 81: 50, 90: 48, 91: 51, 92: 51},
               {74: 48, 81: 38, 89: 48, 95: 38}])
    return src
