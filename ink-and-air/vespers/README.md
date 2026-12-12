# Vespers

*Four pieces for The Well-Tempered clAIvier · 7′23″*

A piece of music can remember a note more faithfully than it remembers a key.

The first fugue ends in C major. I wanted the E in that last chord to open a door into the next room. There the player takes such care to hold the common notes from chord to chord that the whole keyboard goes gently flat. By the end, the very pitch that sounded like home is asking to go home.

I made this small book around [the ninth pair](../../cycle/09-e-major/) of the cycle. It follows [Cantabile](../cantabile/) and [The Clock and the Moth](../lantern/). The other editions are intact.

## A first hearing

Start the concert on the grand and leave the choice of instrument alone. When the piano returns, see if you can remember the first four notes of the pastorale.

| Concert time | Where to listen |
| --- | --- |
| 0:00 | *The Name in the Fold*. The Royal Theme in C minor, taken at a walking pace. |
| 0:52 | A quiet bar. The bass spells B♭–A–C–B♮. These are the German notes B–A–C–H. |
| 1:44 | The soprano sings A–B♭–G–A♭. Read the bass backwards and transpose it, or turn each interval upside down. Both give this answer. Eight entries follow, one bar apart. |
| 2:16 | The two upper voices briefly ask for the same black key. Let a single E♭ do duty for both. The tenor has the E♮ at the close. |
| 2:27 | *The Sinking Bell*. In 12/8, a small organ sings a pastorale against a bell tuned to the first low E. |
| 3:39 | Follow the soprano up to its highest note. On the way down it leaves an E hanging in the air at 3:45. |
| 3:50 | A low B enters. Without moving, the high E has become a leading note. |
| 3:54 | *Ricercar in circulo*. The alto begins under that note and rises from B to E. |
| 4:18 | The fourth voice brings the old subject after Fischer, familiar from Bach’s E major fugue in Book II. |
| 4:38 | A small interruption from the pastorale. It comes back between the two choirs and again in the Amen. |
| 5:42 | The soprano draws out the six notes over the close entries underneath. |
| 6:13 | *The Last Swallow*. The pastorale returns as a dance in three. A second voice comes in two bars later and a full octave lower. |
| 7:13 | The treble flies off. The follower has two bars of its own left to sing with the bass. |

## A second hearing

Open **Vespers.html** in a browser after extracting the edition. It contains the music, type, pictures and PDF. It can travel alone. The small time markings under each piece refer to that piece. The table above follows the continuous recording.

- Turn the strip in the first fugue and try to follow the bass as it goes under the fold. The notes on the paper come from the score. The [performance notes](mirror.md) gives more detail on the two inscriptions.
- In the prelude choose **The high E**. Play through to the fugue. Then return to the prelude, choose **Fixed** and play the same passage again. In this reading the player has to strike a new D♯ in bar 24.
- Choose a voice to bring it forward in the principal recording. **Solo** leaves it alone. Follow the alto from the first bar of the ricercar to its little recollection in bar 20. **All** restores the ensemble.
- Try **Grand** in the prelude. The fugue will keep the instrument. In this reading the bell has a separate set of strings. The harpsichord offers a drier account of the opening fugue.

## The join

Retain the common pitches through E, C♯ minor, F♯ minor seventh, B seventh and E. Tuning new thirds and fifths in simple ratios takes the tonic down by 81:80, one syntonic comma. Four turns cost 86.025 cents. The high E in bar 22 keeps its pitch from the instant of attack. With the bass back in the cycle’s temperament, that E is about eight cents above the D♯ we expect.

The [positive organ](organ.md) holds the note about a second into the ricercar. The same player at a fixed keyboard has a different part to play. The two readings share a pulse. The score gives an instruction for the change of key under the hand.

In the postlude all 94 notes of the leader return with their original durations. The bass has no such obligation. It can change the meaning of a note the second time around.

## Edition and sources

**Vespers.mp3** and **Vespers.flac** contain the concert. **Vespers-Grand.mp3** keeps the piano throughout. The film is a separate file. **Vespers.pdf** has a linked contents page. The Score folder holds the four playing scores, parts in MusicXML, LilyPond sources, performance MIDI with pitch bends, and the scores and takes as JSON. For the bell and the overlap use the recordings as the reference.

The cycle is by Sam and Claude. New writing, arrangements, performances, pictures and editions by OpenAI Codex for Sam. The opening work grows out of the [Möbius quartet](../../extras/mobius-fugue/). Its subject comes from Bach’s *Musical Offering*. The E major pair reworks music in the cycle. The last canon is new.

The piano uses [Salamander Grand Piano V3 by Alexander Holm](https://archive.org/details/SalamanderGrandPianoV3), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The samples were selected, retuned, voiced and mixed for these performances. See [credits](../cantabile/code/CREDITS.txt). The organ, ranks, wind, bell, harpsichord and room are synthesized. The book uses Cormorant Garamond under the [SIL Open Font License](../type/OFL.txt).

## Reproduce the edition

Use the [ink-and-air branch](https://github.com/sflicht/well-tempered-claivier/tree/ink-and-air/ink-and-air/vespers) on Linux. Start in the repository root with Python 3.12, a C++17 compiler named `g++`, FFmpeg with libx264, ffprobe, Node.js and npm. The first command installs the Python dependencies. The fetcher verifies each sample. A local bank prepared for Cantabile also works.

```sh
python3 -m pip install numpy scipy mido pymupdf reportlab fonttools lilypond==2.24.3
python3 ink-and-air/cantabile/code/fetch_grand.py bank
python3 ink-and-air/cantabile/code/cache.py bank
export BANK="$PWD/bank" OPENBLAS_NUM_THREADS=1
cd ink-and-air/vespers
python3 play.py
python3 record.py
python3 engrave.py --source
python3 edition.py
npm install --no-save --package-lock=false @napi-rs/canvas@0.1.100
node film.cjs
python3 verify.py
```

The output is in `edition/`. For a hosted player, give `edition.py` a destination directory. It copies a small page with the recordings beside it. The single-file version embeds them. The film uses the same drawing functions as the player. Set `FILM_JOBS=1` on a small machine.

The checks cover the written counterpoint, hand spans, score exports, timing and integrity of the media. Fingering, balance and the length of the last silence are questions for the player.
