# The Long Day

[The listening room](https://clavier-long-day.samlichtenstein.chatgpt.site/) · [The first call](https://clavier-long-day.samlichtenstein.chatgpt.site/#01p) · [At the meridian](https://clavier-long-day.samlichtenstein.chatgpt.site/#09p) · [The last watch](https://clavier-long-day.samlichtenstein.chatgpt.site/#17p)

Twenty-four preludes and fugues for Sam, in homage to J. S. Bach. C major to B minor in 77 minutes and 10 seconds. The first sixteen pairs were written after the last eight. The performances of [The Last Watch](../third/) stand as first recorded.

I knew the shape of the last silence before I knew how to begin. In the B minor fugue the player has a beat to decide whether to start again. When the middle part does begin, there is a bass underneath it that we know from the prelude. I wanted those six notes to have been on their way for a very long time.

The first bar, which I hope will do quite well on its own, makes a little journey in the opposite direction.

## Places to listen

**I–VIII** · 26′52″

Give the first bar to one hand alone. C E D C, then G A B C. The other hand learns the tune two octaves lower by bar 22. In the fugue it takes until [bar 32](https://clavier-long-day.samlichtenstein.chatgpt.site/#01f.32) to hear the eight notes in the space of a single bar again. In E flat minor a different third and a change of rhythm make a fugue subject of the tune. In [bar 34](https://clavier-long-day.samlichtenstein.chatgpt.site/#08f.34) the treble is given four bars to sing it.

In between, try [IV](https://clavier-long-day.samlichtenstein.chatgpt.site/#04p). Keep the first six notes in mind. The question comes back over the alto in bar 37 of the fugue. At [the next bell](https://clavier-long-day.samlichtenstein.chatgpt.site/#05p.19) it has an answer. Four of the notes have risen a semitone, and the two occurrences of E have become F sharp. In the [fugue in D](https://clavier-long-day.samlichtenstein.chatgpt.site/#05f.55), count nine eighth notes from the beginning of the treble entry. The bass now sings all twenty notes of the tune in contrary motion.

**IX–XVI** · 25′40″

The sound spreads out from the lowest string in E major. In its fugue three players start five beats apart. In [F minor](https://clavier-long-day.samlichtenstein.chatgpt.site/#12p) let the ear rest on the lowest part. Its F, E, E flat, D, D flat and C take six bars. In the fugue the six steps fit into six beats.

[The swallows](https://clavier-long-day.samlichtenstein.chatgpt.site/#15p) have the first eight notes of the day on G in sixteenths. In [G minor](https://clavier-long-day.samlichtenstein.chatgpt.site/#16p), the ground goes from G to D. Follow the middle line in bar 9 as it retraces those steps. When the bass sings them in bar 37 of the fugue, the upper voices have a dance to finish.

**XVII–XXIV** · 24′38″

The [dance at the latch](https://clavier-long-day.samlichtenstein.chatgpt.site/#19p) passes through four movements. One C sharp gives way to C natural. Then listen to the third voice in [the final fugue](https://clavier-long-day.samlichtenstein.chatgpt.site/#24f.29) just after the silence. The steps have come all the way from F minor.

## Listening and playing

The piano plays continuously from the selected movement. **Returns** opens four paths between related passages. Take as much time as you want before choosing **Next return**. Tap the score to hear a measure or choose **Loop** to repeat several. **Mark bar** pauses playback and opens a place to write. The notebook stays in this browser and can be exported as text. The three pictures on the cover of the PDF lead to the three tables of contents.

## Build

Use the same tools and sampled grand as [The Last Watch](../third/#build). From the repository root with the bank ready, run

```sh
export BANK="$PWD/bank" OPENBLAS_NUM_THREADS=1
export WATCH="$PWD/long-day-edition"
cd ink-and-air/day
python3 day.py
python3 bind.py
python3 record.py
python3 test_day.py
```

The Roman-numbered files here and in the adjacent `third` directory hold the notes, tempo and voicing directions. A fresh output directory is appropriate after changing the instrument. The `web` directory under WATCH holds the complete listening room. The other outputs are an 87-page open score, a single chaptered MP3 and a ZIP of individual FLAC, MusicXML, MIDI and LilyPond files.

The checks account for 23,034 note attacks in 1,864 measures. They include the highlighted transformations, MIDI read back from the engraved music, every system and measure boundary in the player, audio lengths, chapter offsets and decoded FLAC digests. The span check asks whether two hands can reach the notes sounding at any one instant. Fingering and the path from one position to the next still need a player's judgement.

Passing the path of a built Hours edition to `test_day.py` also compares the pitches, onset positions and durations in each measure to every measure of its earlier counterpart, ignoring part labels. No complete measure matched. This is a test for literal reuse only.

Piano after Alexander Holm’s [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Retuned, voiced and mixed for this performance. [Cormorant](../type/OFL.txt) by the Cormorant Project Authors.
