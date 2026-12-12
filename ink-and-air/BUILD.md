# Rebuilding Ink & Air

Run these commands **inside the ink-and-air directory**. Use a fresh copy for experiments. The scripts replace generated output.

## Portable player

From a checkout of this branch, Python 3.10+ and its standard library are enough. The build reads the 52 original event scores and imports the repository's timing and MusicXML utilities from `../tools/render_music.py`. Set `CLAVIER_REPO` to the absolute path of the original project if it lives elsewhere.

```sh
python3 code/build_player.py
```

The result is `Ink-and-Air-Live.html`. To rebuild the same page from the **extracted album**, use `python3 code/build_player.py --stored`. This uses the bundled performance JSON and works without the original checkout. Add `--studio` to either command to create the companion `index.html` that also uses local MP3s. For edits confined to the interface, run `python3 code/assemble.py` after building once.

The stage scripts are plain JavaScript and Canvas 2D. The live orchestra uses Web Audio, including procedural mono sources, stereo position, per-player channels, impulse responses and a compressor. The score clock determines both the picture and the sound. A 125 ms timer schedules ahead. Browser throttling in the background can still interrupt playback. The export in `stage/bounce.js` takes a snapshot, renders with OfflineAudioContext in 24-second blocks with a five-second history and overlapping joins, then writes 16-bit stereo PCM.

## Studio edition

The full render requires Linux, Python, NumPy, SciPy, g++ with C++17, libfluidsynth.so.3, FFmpeg with libmp3lame, and FFprobe. Allow about 7 GB of free space. Install TimGM6mb at `/usr/share/sounds/sf2/TimGM6mb.sf2` or set `CLAVIER_SF2` to a GM bank. The piano's attack and resonant modes depend on that file. There is no audio device requirement.

```sh
python3 -m pip install numpy scipy
bash code/rebuild.sh
python3 code/package.py
```

For the extracted album use `bash code/rebuild.sh --stored` instead. That mode retains the printed parts and the JSON. The package script writes and verifies `Ink-and-Air-Studio.zip`. Movies are separate. Four workers are used by default for movement rendering. Set `JOBS=2` to reduce concurrent work. The mastering and audit steps use four workers.

For a change to Air XXIV, after the initial build, regenerate performances and scores, then render just the pair.

```sh
python3 code/build_player.py --studio
python3 code/editions.py --xml
python3 code/make.py air 24p 24f --stored
python3 code/records.py air24
python3 code/audit.py
```

## Score and sound

- `code/performance.py` shapes each movement. `code/arrangement.py`, `comedy.py` and `finale.py` hold Air interventions. `write_coda.py` writes the encore, `garden.py` and `branches.py` make the eight routes, and `windows.py` contains the chaconne.
- `code/piano.h` captures attacks and models split partials, sympathetic resonance and early reflections. `stops.h` and `comedy.h` render the electronic instruments. `audio.cpp` mixes and reverberates at 44.1 kHz. `records.py` preserves decays across the prelude and fugue joins. `paths.py` renders every Garden route with the same gain.
- `code/live.py` prepares compact stage data. `stage/levels.json` stores the live gains. To recalculate them after changing the browser instruments, use `python3 code/build_player.py --stored --studio --calibrate` with Node. This renders all of Ink and Air. Garden uses a separate fixed gain.
- `stage/theatre.js` dispatches pictures. `code/assemble.py` inserts the special scenes and player scripts. Edit those source files, since the next build overwrites `stage/scored.js` and the two assembled pages.

The `notes` rows in the individual performance JSON files use the following positions. The clock array samples seconds at half-quarter intervals.

| Index | Meaning |
| --- | --- |
| 0, 1 | Attack and end of gate in seconds |
| 2, 3, 4 | MIDI key, velocity, cents above equal temperament |
| 5, 6 | Instrument number, amplitude factor |
| 7, 8, 9 | Stereo pan, tone colour, voice index |
| 10, 11, 12 | Written onset in quarter notes, entry highlight, written duration in quarters |

MusicXML carries written pitches, rhythms, parts and meter. Ties may divide a long note. Fine timing, registration, resonances and evolving intonation belong to the performances. Type 1 MIDI uses 1,920 ticks per quarter, two channels per player and port changes every seven players. It assumes a two-semitone bend range and approximates timbre with GM patches. A sequencer that folds all ports into one can misplay the large ensembles.

## Tests

```sh
python3 code/check_scores.py
python3 code/check_midi.py
python3 code/audit.py
npm install --no-save --package-lock=false @napi-rs/canvas
node code/verify.cjs
```

The first two checks require the printed and MIDI parts. After a source-only build, generate those with `python3 code/editions.py --xml`. The audit requires the studio recordings and decodes each to verify duration, channels, tags and the three immediate joins. It writes a SHA-256 manifest of the MP3s. The canvas test requires only the player build and Node with the canvas package. It checks clocks, solo frames, repeated seeks and the eight routes. Run the [browser checks](tests/README.md) separately to exercise actual playback.

## Films

Use the same Node dependency as for the canvas test, plus FFmpeg with H.264 and AAC and the studio tracks. The tested setup used Node 22+. For matching titles install Cormorant Garamond, DM Sans and DM Mono locally. Font fallback can change the lettering. The pictures are calculated from score time at 1600 × 900 and 24 frames per second. Each command replaces its corresponding movie.

```sh
python3 code/film.py
python3 code/blackbird.py 011
python3 code/blackbird.py windows
```

The first command makes the eight chapters of *The Stolen Crown*. The second follows Thorns, Leaves and Moonlight through *The Forking Garden*. Substitute any three binary digits to follow a different path. The third films *Five Windows*.
