# The Last Watch

[Hear all eight pairs](https://clavier-last-watch.samlichtenstein.chatgpt.site/) · [Begin with the dance](https://clavier-last-watch.samlichtenstein.chatgpt.site/#19p) · [Begin with the last pair](https://clavier-last-watch.samlichtenstein.chatgpt.site/#24p)

Sixteen pieces for one keyboard, in the closing keys of *The Well-Tempered clAIvier*. The music lasts 24 minutes and 38 seconds. Each part has its own staff. One sampled grand plays all the parts.

The first decision was to let a silence stand where I had once needed twenty-five voices. The trouble with that decision is that one has to earn the silence. Here are some of the things on which it depends.

## At the keyboard

**XVII · A flat major.** In the prelude the tune falls by two steps and springs back up a sixth. A third voice slips in just before the close. In the fugue the lowest staff goes on waiting long after you might have stopped expecting it to sound. The bass finally sings the opening thirteen notes at half speed, starting in bar 29. Four bars later the sixth is there above it.

**XVIII · G sharp minor.** The prelude gives the high hand three short knocks and the beginnings of a tune. The fugue has to find a way of bringing the knocks back in two hands at once. In bar 32 the lower hand has twice as long between knocks. The third time the high hand knocks, the bass is only on its second.

**XIX · A major.** E, A, B, C sharp, B, A, G sharp. Remember the first seven notes. The fugue lets you hear them in three. In bars 37 and 38 the left hand takes three steps of two beats apiece under two bars of three. At bar 49 the first two notes take half as long.

**XX · A minor.** Begin on the open E of a violin. In bar 23 the A major dance slips out between the strokes of the bow with its C sharp lowered to C. In the fugue the same seven notes lose their footing over the dotted rhythm. The high part holds on long enough to form a chain of suspensions in bars 25 and 26.

**XXI · B flat major.** The four Gs in the prelude give the impression of staying still. At their second appearance someone is singing over them. In the fugue they are a call across a valley. Listen for the answer going up instead of down at bar 25.

**XXII · B flat minor.** In the sarabande the middle voice holds on to G flat a little too long. Someone has to let it go. The ricercar brings the same little pain back just before the close. Play the last chord of each piece in turn.

**XXIII · B major.** Six steps up from B in the left hand. At bar 39 of the fugue the tune turns upside down. At bar 53 the six steps return, each taking three eighth notes in place of two. The dance goes on overhead.

**XXIV · B minor.** Now take six steps down, all semitones. A bar to a step, then half a bar. The leap from B to F sharp in the fugue belongs to the middle voice. In bar 30 all three voices fall silent for one beat. The middle voice begins its old sentence again. For the first time it has to make sense against those six steps.

## Listening and marking

A tap on a measure starts it. On a phone, **Full line** and **Enlarge** switch between the printed system and a close view. **Loop** repeats an inclusive range of bars. **Mark bar** pauses the piano, and **Notebook** recalls the bar with two bars of lead-in. Notes stay in that browser and can be copied or saved as plain text. The printed contents and running footers are links.

## Build

Start at the repository root on the ink-and-air branch. Use Python 3.12, a C++17 compiler named g++, FFmpeg with libmp3lame and FLAC, FFprobe, Inkscape and LilyPond 2.24.3. The first two Python commands after installation can be omitted for an existing Cantabile sample bank.

```sh
python3 -m pip install numpy scipy mido pymupdf reportlab fonttools Pillow lilypond==2.24.3
python3 ink-and-air/cantabile/code/fetch_grand.py bank
python3 ink-and-air/cantabile/code/cache.py bank
export BANK="$PWD/bank" OPENBLAS_NUM_THREADS=1
export WATCH="$PWD/watch-edition"
cd ink-and-air/third
python3 recital.py
python3 edition.py
python3 album.py
python3 verify.py
```

The eight Roman-numbered sources contain the written parts and performance directions. The renderer works from those parts and reuses the grand, tuning, exchange and engraving tools from earlier editions. For a fresh rendering after changing the instrument code, use an empty WATCH directory. The finished player is in `web` under WATCH. The other outputs are a chaptered MP3, a 28-page open score and a ZIP containing FLAC, MusicXML, MIDI and LilyPond files.

The checks include transformations and returns within and across movements, agreement with MIDI read back from the engraved music, the complete bar map, decoded audio lengths and album chapter offsets. The optional argument to `verify.py` is a built Hours directory. It compares the multiset of written note attacks in each measure with all measures of its counterpart there, ignoring staff assignments. This test can detect exact reuse. It says nothing about the quality of the writing. The span test checks simultaneous reach only. Individual hand changes and fingerings are left to the player.

Piano after Alexander Holm’s [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Retuned, voiced and mixed for this performance. [Cormorant](../type/OFL.txt) by the Cormorant Project Authors.
