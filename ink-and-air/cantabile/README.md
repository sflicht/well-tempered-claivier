# Cantabile

Two recompositions and a new performance of the complete *Air* book for one grand piano. [Listening notes](LISTEN.md) describe the music and the player. [At one keyboard](code/READING.md) covers the readings of the existing pieces.

* [Five Windows](code/stay.py) is a single 61-bar song in C minor. Five lines share the opening subject of I. The earlier suite of short episodes is still in the parent edition.
* [VIII · As long as you stay](code/eight.py) is a 47-bar fugue in E-flat minor. The middle voice begins and ends it. Its source is the VIII of Sam and Claude, including the subject head of Bach's BWV 853.
* The [other 53 performances](code/reading.py) keep the prior edition's pitches, written times and tuning. The player gives the new fugue and the four-part VIII separate places. On the two new works you can bring one voice forward at a time on the piano or switch to the [bowed model](code/CONSORT.md).

## Build

Work in this directory inside a checkout of the **ink-and-air** branch. The build uses the adjacent edition's score code and the original repository's notation utilities. It can run without the earlier audio builds. Tested on Linux with Python 3.12, NumPy, SciPy, g++ supporting C++17, FFmpeg with libmp3lame and FLAC, and FFprobe. Allow about 2 GB of free space. The scripts overwrite their own generated files.

```sh
python3 -m pip install numpy scipy
python3 code/build.py scores
python3 code/fetch_grand.py bank
OPENBLAS_NUM_THREADS=1 python3 code/build.py record
python3 code/build.py album
```

Only the fetch needs network access once dependencies are installed. It downloads 207 recordings of the Yamaha C5 and its mechanism from a fixed revision of Tone Piano and checks every SHA-256 digest. [Sample credits and licence](code/CREDITS.txt). Use `python3 code/fetch_grand.py bank --check` to verify the bank offline. The source samples and generated recordings are excluded from Git.

Run `python3 code/build.py all` for subsequent builds. Use `--jobs 1` to limit concurrent rendering. To test an edit to one manuscript after building the scores and decoding the bank, use the following commands.

```sh
python3 code/featured.py edition
python3 code/grand.py bank edition/performances/stay.json sketch.wav
```

Rebuild all stages before distributing an album so the focus mixes, scores and timelines agree. The score stage checks the earlier music against written event identities and reads back all 55 MusicXML and MIDI pairs. The album stage decodes 67 audio files and checks their duration, sample rate and channel count, then tests the ZIP archive.

## Outputs

- **Cantabile.html** contains the two new works, both instruments and eight voice studies in one offline file.
- **Cantabile.zip** contains the 55-work room, 57 full recordings, eight study mixes, two piano masters in FLAC, all study scores, timing data and notes. Extract it to play locally.
- **Five-Windows.mp3** and **Cantabile-VIII.mp3** are copies of the first two piano tracks.

## Performance

The performances are numerical scores with a time in seconds for each attack and release, a separate clock for navigation and a score position for notation. The field layout is shared with [Ink & Air](../BUILD.md). Both new scores set the balance of each line bar by bar, with local changes of pace, fingering, pedal depth and emphasis.

The grand blends five recorded velocity layers, corrects problematic microphone delays, joins unisons, applies a continuous damper model and adds mechanical and sympathetic sounds. In six sustained soprano notes the renderer estimates the frequencies of the recorded string modes and lets a small component of them ring longer. This is especially audible in the high B-flat of VIII. The signal passes through a stereo room model and a fixed gain for each piece with soft peak limiting. The 24-bit masters preserve the rendered mixes. The source bank is an MP3 selection from Salamander Grand Piano V3.

The player uses the attack and release data to draw its lines. The controls switch among aligned audio files, so no browser sampler is needed. The two front pieces have a separate piano reading per voice with the remaining parts about 13 dB lower. To change how the ear follows a voice, see [focus.py](code/focus.py). To change the picture, see [river.js](code/river.js).
