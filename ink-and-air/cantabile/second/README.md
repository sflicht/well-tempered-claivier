# Cantabile II · In tempo

[Listening notes](LISTEN.md) · [First edition](../README.md)

Can a fugue move us because of something we heard in its prelude? The test here is a delayed recognition. The remembered thing can be very small. A missing eighth in a dance, two knocks on the same note, an interval that had seemed to be incidental.

The concert lasts 1:52:05. The new three-part VIII takes the place of its four-part predecessor. *Five Windows* stands just before XXIV. There are five encores and a separate performance of the four-part VIII. The [player](ui/room.js) pairs the revised music with the first *Cantabile* on the same sampled instrument. In VIII there is a third take, *Pulse*, to separate the decisions of the performer from those of the composer.

## Extent of the changes

* Both scores in I, II, IV, VII, XI, XIII, XVII, XVIII, XIX, XXI and XXII have individual manuscripts in the numbered pair files. A manuscript can include earlier material as well as newly composed passages. The revisions range from redistributing the obbligato under a chorale to writing an entirely new prelude.
* In VIII the final three bars of the prelude lead directly to the three-part fugue. [Seven bars of the latter](pair08.py) have new writing. In XV the pipes of the prelude now come back during the simultaneous statement of the four hymn lines. In XXIV the prelude gains just two notes at its opening. The fugue has a new final paragraph. These three joins are in [pages.py](pages.py).
* [Five Windows](windows.py) changes the distribution of the five voices, the approach to the high C and the descent from it. It keeps the 61 bars of its predecessor.
* The remaining ten pairs, the encores and the four-part alternative keep the written notes from the earlier *Cantabile*. [interpret.py](interpret.py) gives them individual pulse, articulation, handovers and pedalling. The changes of speed within some pieces, notably VI, belong to their form.
* [album.py](album.py) contains the comparison map. The two versions need not have the same length. In XIX and XXI the new preludes share so little with their predecessors that only the beginning and ending are aligned. The graph follows sound time in the selected performance.

## Build

Use a checkout of the branch including the parent editions and the original score sources. From the root of the repository, on Linux with Python 3.12, a C++17 compiler (g++), FFmpeg with libmp3lame and FLAC, and FFprobe, run the following. Allow 3 GB for the sample bank, caches and outputs.

```sh
cd ink-and-air/cantabile
python3 -m pip install numpy scipy
python3 second/proof.py
python3 code/fetch_grand.py bank
OPENBLAS_NUM_THREADS=1 JOBS=3 python3 second/session.py all
```

The fetch is only needed once. The build checks all 207 sample digests and decodes the samples before recording. It uses the [grand](../code/grand.py), [bowed model](../code/CONSORT.md) and [score utilities](../code/notation.py) from the first edition. [Piano credits](../code/CREDITS.txt). The typefaces come from the parent [Ink and Air](../../type) edition. The generated media and the piano samples stay outside Git.

* **second/edition/index.html** opens the full room locally. Keep the sibling directories together. **second/In-Tempo.zip** contains that folder, 97 recordings including the comparison takes, focus mixes and two FLAC masters, 56 MusicXML scores, 56 performance MIDI files, three playlists and the listening guide.
* **second/In-Tempo.html** is a single offline file for the two featured works. **second/Five-Pairs.mp3** is a chaptered 21-minute sequence of IV, XVII, XVIII, XIX and XXII. The two other standalone MP3s are the new piano takes of VIII and Five Windows.

To work only on the scores or to repeat part of a build, the commands below can be run separately. The rendering commands assume a decoded bank. Set BANK to its absolute path if it is elsewhere.

```sh
python3 second/session.py scores
python3 code/cache.py bank
python3 second/session.py render eight pulse stay
python3 second/session.py special
python3 second/session.py archive
```

Use `render` without movement names to record all the piano parts. Use `special` after changing either featured score to update the bowed recordings, original takes and voice mixes. The `archive` step recreates the earlier 27 other readings. Once all parts are present run `python3 second/session.py album`.

[proof.py](proof.py) compares written pitches, rhythms and part assignments, checks the local changes in VIII and the high point in Five Windows, and checks the endpoints of the correspondence maps. The album step also reads back MIDI and MusicXML, decodes each recording to verify format and duration, and tests the ZIP. The MIDI files carry the performance timing. The microtuning, room and instrument behaviour are in the rendered sound.
