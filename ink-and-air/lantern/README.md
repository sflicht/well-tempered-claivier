# The Clock and the Moth

*Two inventions for two keyboards, followed by The Thirteenth Hour, a chorale for four viols.*

An interlude for **The Well-Tempered clAIvier**. This is a companion to [Cantabile](../cantabile/). All the earlier movements and performances keep their places.

The clock has six notes, D–A–D–F–E–D. The moth has the opening fifth and the step above it from Fugue VIII, here D–A–B♭. The clock counts two beats in a bar and the moth counts three. Each player has two hands and, at first, a private idea of time. I wanted the listener to be able to tell, even with eyes shut and both players on the same instrument, when one has begun to think like the other.

## A first hearing

Try the continuous film **Lantern.mp4** or the continuous recording **Lantern.mp3**. Stay for the last tick.

| Time | Bar | Listen for |
| --- | --- | --- |
| 0:09 | 5 | The moth comes in. Its third note hangs across the join of the bars. |
| 0:35 | 17 | A turn from *Five Windows* catches the light in F. |
| 0:53 | 25 | An extra tooth. Listen for the little repeated G in the middle of the texture. |
| 1:10 | 33 | The clock restarts in A minor. The same six notes go from its right hand to its left, then to the two hands of the other player. The entries are two bars apart. |
| 1:42 | 49 | Both hands of the clock lift. The piano is left to find its way back to the opening fifth. |
| 2:17 | 65 | Follow the bass down as the treble climbs. At the top, a high D stays behind when E♭ arrives below it. |
| 2:35 | 73 | The clock comes back small. The two sighs from XVII interrupt it. |
| 2:58 | XIII | Hear the first six notes at twice their written length. The treble has changed F to F♯. |

The separate tracks and the offline player are also in **Lantern-Edition.zip**. The ZIP omits the continuous film and audio. The main FLAC is the harpsichord and grand take. **Two-Grands.mp3** puts the counterpoint on two pianos. **Chorale.mp3** is the keyboard reduction of the encore. The two PDFs include the full score, a rehearsal guide, keyboard parts and a one-page consort score. The printable parts take precedence over the editable MusicXML in matters of layout. The MIDI files carry the keyboard performance timings.

## An experiment for the second hearing

Open **Lantern.html** in a desktop browser. It works offline. Choose **Two grands**, then **Escapement**. In **Voices**, touch the four rows in the order Clock I, Clock II, Moth I, Moth II as the subject travels from hand to hand. A close recording of the chosen part comes forward over the distant ensemble. Touch the same line again to sit back. Try the bottom line of the chorale the same way.

- The top pair of rows belongs to the moth. The lower two belong to the clock. Each row uses its own pitch range. The beads count the two ways of dividing the bar.
- Space plays or pauses, the arrows move five seconds, and 1, 2 and 3 choose both players, clock and moth. V switches the picture, F expands it and L repeats a passage. Changing speed changes pitch.
- **XIII** opens the second movement. Returning to the clock restores your place. In the interactive version the two movements can be explored separately. The continuous film has a special transition.
- To play a duet, choose the other player's part and follow the moving bar numbers. At the very beginning, a solo moth skips the four bars of silence. In the separate audio files the rests are preserved. Add the stereo moth track at unity gain to either quill or clock, never both together.

## Source

The two manuscripts are [folio.txt](folio.txt) and [chime.txt](chime.txt). One line is one bar in soprano, alto, tenor, bass order. A bare pitch lasts an eighth. A slash gives the length in eighths, a dash rests and a tilde extends the previous note. A dot shortens the release and an exclamation point adds weight. The keyboard score groups soprano with tenor and alto with bass. The viol score uses conventional descending order.

The plucked instrument uses two unison registers, individual dampers and a shared soundboard. The grand uses the Cantabile renderer with a sampled Yamaha C5, changes of touch for each hand, partial pedal and sympathetic resonance. The viols use the Cantabile bow and body models. Fourteen independent mono takes let the listener follow any line in either instrumentation. The stereo ensemble recordings continue underneath them.

The sky, the dial, the wing membranes and the rose are drawn in code. The film and the player use the same performance clock. A seek in the middle of a wing stroke consequently lands on the same picture in either one. The continuous film adds a last flight between movements.

### Rebuild

Use a checkout of the ink-and-air branch. Start at the repository root with Python 3.11+, a C++17 compiler (g++), Node 20+, FFmpeg with libx264 and libmp3lame, and FFprobe. The grand installer downloads the samples once. You can skip that step and the decoder if a populated bank already exists.

```sh
python3 -m pip install numpy scipy reportlab fonttools pymupdf lilypond==2.24.3
python3 ink-and-air/cantabile/code/fetch_grand.py bank
python3 ink-and-air/cantabile/code/cache.py bank
cd ink-and-air/lantern
python3 record.py
python3 hour.py
python3 desks.py
python3 engrave.py edition/song.json edition/The-Clock-and-the-Moth.pdf
python3 engrave_hour.py
python3 package.py
npm install --no-save --package-lock=false @napi-rs/canvas@0.1.100
python3 concert.py
python3 verify.py
```

Outputs go to the ignored edition directory. Set BANK to an absolute path to use another sample directory. Set FILM_JOBS to reduce film workers on a smaller machine. The main movie is 1280 × 720 at 24 fps with chapters. To make separate films, run these commands from this directory.

```sh
node film.cjs edition/timing.json edition/The-Clock-and-the-Moth.wav edition/The-Clock-and-the-Moth.mp4
FILM_STAGE=chimes.js node film.cjs edition/hour.json edition/The-Thirteenth-Hour.wav edition/The-Thirteenth-Hour.mp4
```

### Credits

Music, performances and drawings by OpenAI Codex for Sam, after the cycle by Sam and Claude. The sung fifth recalls J. S. Bach's BWV 853. [Salamander Grand Piano V3 by Alexander Holm](https://archive.org/details/SalamanderGrandPianoV3) is used under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The samples have been selected, transposed, voiced, filtered and mixed. See [the piano credits](../cantabile/code/CREDITS.txt) and the [Cormorant Garamond license](../type/OFL.txt).
