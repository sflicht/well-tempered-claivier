# The Third Hearing

A new Prelude and Fugue I in C major for the Well-Tempered clAIvier. One sampled grand. The third reading can exceed the reach of two hands.

[One eighth apart, with the two scores](https://clavier-long-day.samlichtenstein.chatgpt.site/hearing/compare.html) · [Hearing room](https://clavier-long-day.samlichtenstein.chatgpt.site/hearing/) · [Earlier C major pair](https://sflicht.github.io/well-tempered-claivier/#/pair/1/fugue)

## The wager

There is a piece of the published prelude that I would be sorry to lose even if nobody ever noticed the rising octaves. The E♭ minor bass falls chromatically from B♭ to F♭. Without moving a hair the last note can stand up straight as E major. It costs six downward semitones to make the music rise.

The greater debt is to one note in bar 49. A G enters before the return of the arpeggios and takes possession of the top of the keyboard. The next four bars restore all 64 notes of the opening, complete with the original velocities and gates. From that G, all 19 notes of the coming fugue subject sing over them an octave higher and in double values. The opening belongs to Bach. That song makes it possible to come back to the opening with something of one's own to say.

I wanted to see how far this invitation could be extended. The prelude has two lines. The fugue has three. You can insert all three in the space between the two, without moving a single onset, cutting a single written duration or changing a single pitch. Two measures of 3/2 run against three of 4/4. The performances themselves have different tempi, balances and articulations.

## Three places where it might work

- **0:00, Prelude.** The little arch E–D–C–G has to be familiar enough to hear a second time after nearly a minute and a half. The high E takes five eighths to move. The bass goes about its work underneath it. The hands gradually pull so far apart that the space between them ought to begin to feel like an absence.
- **1:54, Fugue.** The earlier Scala strettarum had the great advantage that one could follow both lines all the way. It begins by cutting across the opening of Bach's fugue. Its own tune leaps, hangs on a G, tumbles and climbs back. I like the refusal of the neat ending E–F–E, despite the lower search cost. Its eight stretti come in groups of three, three and two. At 18–21 it yields to a long chain of suspensions. At 34–37 the hands climb together, then burst apart. On beat three of 37 the two Gs stand three octaves apart. I would be tempted to spend less time tying up the ends after that. The augmentation, Bach entering above it and the signature each ask for attention.
- **3:20, Together.** The new subject is a pair of leaps of a sixth. The first catches its breath, the second runs through. The longest version of this tune migrates down through three voices. At the closest chase it has finally found the bass. In the prelude alone the high E returns with the left hand briefly absent. Here the big leap in the bass of the fugue lands on E two octaves below it at just that instant. I want the same note to feel exposed the first time, then inevitable.

### Where to follow the chase

The clock below is relative to each reading. The pitch inversions are diatonic. Each of the nine entries in the table contains all eighteen notes. The gap measures the first attacks of the quicker pair.

| Fugue | Prelude | Fugue alone | Together | Slow line | Quick entries | Gap |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 7 | 0:19 | 0:22 | treble, inverted | alto then bass | 6 eighths |
| 19 | 13 | 0:38 | 0:45 | alto, inverted | bass then treble | 5 eighths |
| 28 | 19 | 0:58 | 1:09 | bass, upright | treble then inverted alto | 1 eighth |

In the third reading, start at 1:00 for the turn into minor and give the D♭ time to press against D natural. At 1:10.68 the two Es meet. At 1:12.20 one quick voice is only an eighth behind the other. The release belongs to bars 32–33, the F5 in the fugue and the F6 that answers it in the prelude. The last word of the fugue subject goes back to the middle voice that first spoke it.

The older prelude has a much more dramatic rise and fall. In its stereo recording the average signal level in bars 20, 37 and 49 is −30.4, −15.9 and −30.6 dBFS. The older fugue also places its strongest light right where the chase is closest. Its bars 37–38 average 6.2 dB above 19–21. In the new joint performance, fugue bar 28 comes in 8 dB below bar 33. I wanted the listener to lean in for the closest entry. These are measurements of the recordings, limited to those windows. They say nothing about whether the effect comes off.

### Where I have doubts

The distances in Scala provide a plot that can be told in one sentence. Here it is very easy to miss the middle voice at 19, and the inexhaustible motion of the quicker parts can become wearing well before the turn to minor. The exposed intervals in the prelude are a greater risk still. I would judge the prelude on whether the hands seem to be answering one another before there is any question of the fugue. The last reading cannot excuse a dull first one.

One lesson from The Long Day was how carelessly I had spent the effect of rhythmic agreement. In its Fugue I, 129 of the 168 onset times at which all three voices sound have all three striking together. Here the count is 76 of 287. The rising tenths of the published Scala are an argument for the beauty of such agreement when it costs something to reach it.

## Working parts

The final composition is in prelude.txt and fugue.txt. Each source row spans four quarters for alignment. A row is a fugue bar. Three rows are two prelude bars. Numbers are durations in sixteenths, defaulting to one. Capitals raise an octave, commas lower it, + and - alter a pitch, r rests and _ continues a held note.

- seek.py ranks placements of variants of the two leaps and their continuations. It keeps at most fifteen placements per variant after the pairwise tests in find.py. Among 3,337 shortlisted placements, the ones used are numbers 19, 27 and 3. The search includes a candidate tonic after the subject. In the music the eighteenth note ends on D and the continuation is free.
- canon.py defines the three choices. play.py checks all 162 notes, the five other statements and the two appearances of the prelude's call. Its tempo and weight curves are separate for each reading.
- draft.txt is the early outline of the outer parts. forge.py searches nearby pitches against the given inner parts. I rewrote passages after this step. The search cannot reconstruct the final score by itself.
- desk.py can print a passage on the common grid. The warnings in loom.py cover simultaneous unisons, consecutive parallel perfect fifths and octaves at changes of harmony, and some difficult dissonances. They miss other kinds of awkward writing.
- The PDF gives each voice a staff. Its red marginal numbers switch readings. Use the aligned MusicXML if a score editor tries to stretch unlike measures to the same width. MIDI has a common clock. For the recorded temperament and touch use the FLACs.

## Rebuilding

Use the ink-and-air branch, Python 3.12, FFmpeg with libmp3lame and FLAC, FFprobe, g++, Inkscape and LilyPond. From the repository root, omit the two bank setup commands if the samples are already present.

~~~sh
python3 -m pip install numpy scipy mido pymupdf reportlab fonttools Pillow lilypond==2.24.3
python3 ink-and-air/cantabile/code/fetch_grand.py bank
python3 ink-and-air/cantabile/code/cache.py bank
export BANK="$PWD/bank" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OUT="$PWD/hearing-edition"
cd ink-and-air/hearing
python3 play.py "$OUT"
python3 engrave.py "$OUT"
python3 audit.py "$OUT"
python3 album.py "$OUT"
python3 leaf.py "$OUT"
~~~

Serve the hearing subdirectory next to the existing Long Day edition, which supplies the typefaces, license, sample credits and link back to the cycle. The two extracts in the listening exercise use the final performance directions and a common gain. Each part is rendered separately, so their sum can differ slightly from the mixed master.

To repeat the search or examine the hinge at full resolution, run these from the same directory.

~~~sh
python3 seek.py "$OUT/shortlist.json"
python3 desk.py 25 30 l a
python3 forge.py 25 30 draft.txt
~~~

Piano after Alexander Holm's Salamander Grand Piano V3, CC BY 3.0, retuned, voiced and mixed. See the credits in the archive.
