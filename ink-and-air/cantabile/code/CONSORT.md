# Bowed consort

The renderer takes the performance in seconds, including cents, note lengths, velocity, amplitude, pan and the written player index. All players use bowed strings. Each player keeps a separate acoustic body and a single sequence of bow strokes, even when the original instrument field changes.

## Render

Use Python 3.10 or later, NumPy, SciPy and g++ with C++17 support. Keep `bow.cpp` and `consort.py` together. The Python script builds the C++ excitation model in a temporary directory. No sample bank, MIDI driver or playback device is involved.

```sh
python3 consort.py performance.json quartet.wav --veil 0.85
python3 consort.py performance.json answer.wav --start 15 --end 34 --solo 0 2 --veil 0.85
```

The output is a stereo, 44.1 kHz floating-point WAV. By default each render peaks at 0.88. For a level-matched comparison of parts, note the printed gain of the complete performance and use `--gain` with the same number for the excerpts. The explicit gain bypasses normalization. Check the printed peak before converting to a fixed-point format.

| Setting | Effect |
| --- | --- |
| `--veil 0` to `--veil 1` | Move the contact point toward the fingerboard, ease the pressure, taper ends and bring the inner parts underneath the melody. Default 0. |
| `--wet 0.315` | Reflection and diffusion amount. Use 0 for a close, dry sound. |
| `--rt 1.97` | Approximate decay time of the room in seconds. |
| `--solo 0 2` | Render just the first and third desks. Numbering starts at zero. |
| `--start` and `--end` | Crop at performance times in seconds, including the room sound carried in from the preceding music. |

The score format is a JSON object with `voices` (an ordered array of names), `seconds` (duration including decay), and `notes`. Each note has the following fields in order.

```
[attackSeconds, gateEndSeconds, midiPitch, velocity, cents, instrument,
 linearGain, pan, shade, voiceIndex, writtenBeat, entryFlag, writtenLength]
```

Entries for a player should form a single line, with small overlaps for legato when indicated. If the entire score is centred, players are seated discreetly to either side. For a completely centred dry render, average the output channels.

## Where to listen

When another voice arrives under a held note that will resolve by step, the player leans into the dissonance. This decision survives soloing the player. Look for `dissonance` in the Python file and `pull` in the C++ file. Repeated pitches, wide leaps and large gaps tend to change bow direction. A closely slurred line eases the initial grip. The pitch, contact point, motion of the hair and vibrato are all time dependent. At release the driven partials move apart as they decay.

The body combines a low air mode, individual bending modes, and a dense set of upper resonances. The room adds early reflections for each seat and a shared diffuse tail. The models are synthetic, informed by bowed instruments. The player and instrument parameters are interpretations, without a claim to reconstruct a particular historical instrument or performance.
