# At one keyboard

A performance of the 24 pairs and the five additional pieces in *Air*. The notes include the local revisions in that edition. This pass changes the playing. Every pitch, tuning displacement, written onset and value, voice assignment and subject flag survives. The orchestral patches and their level adjustments come out.

The question behind this reading is what can be heard to **continue** as the surface changes. Two answers are the persistence of a melodic line across different hands and the persistence of a dissonance in memory after the key is released. They call for different kinds of touch. Some notes need time and weight. Some need a much quieter successor.

## A few places to listen

Times are approximate, counted from the start of the indicated movement before adding recording tails.

* **Prelude I.** A high strand appears briefly at 0:13. The octave bands swell around 2:02, then recede until we can hear that strand quite clearly around 2:41. The first appearance is almost inside the figuration. The second has its own dynamic and an unusually quiet right hand beneath it.
* **Prelude VII.** Wachet auf has to carry over the running notes. Give the chorale a late, close touch with the fingers almost touching across the change of note. A little distance between the moving notes leaves the middle of the keyboard free.
* **Pair VIII.** The figure in the prelude keeps rocking as the soprano arrives fractionally late. The bass answers, then carries the melody in the fugue at 2:10. Let it have equal standing with the two quotations crossing it.
* **Fugue XII.** Make room at 2:40 for the low fifth voice, then take almost forty seconds to work up to full weight.
* **Fugue XV.** Follow the four lines of the hymn from soprano at 0:30 to tenor at 1:01, alto at 1:33 and bass at 1:58. The other parts ease off with each entrance. At 2:11 there is no longer a privileged singer.
* **Pair XVII.** The rocking hand in the lullaby stays softest when the tune passes into the alto around 0:50. In the fugue, let the children keep evading the cadence. The father enters low and quietly after the silence at 2:40. Save the sense of arrival for 3:11.
* **Prelude XX.** On one staff a single player suggests a ground bass under a song. The low notes of the lament can be held through two intervening attacks while the returning middle notes take less than their written length.
* **Fugue XXI.** From 3:06 each participant in the relay leaves a key down, some for tens of seconds. A piano will lose those sounds. The music has to migrate up the keyboard while they are still in memory. The climb gathers pace, the highest partial is struck at 3:34, the last call sounds at 3:42. Its first leap is a little stronger than the repeated notes that follow.
* **Prelude XXII.** A short clearing in the texture at 0:50. Leave time for the dissonance at the tomb at 1:20. The fall at 1:30 can move again.
* **Fugue XXIV.** Give the early attempts to remember Fugue I some space. Listen for the two nearly equal, overlapping entrants at 3:16, the next pair at 3:25 and the third at 3:33. At 3:52 the accumulating chord gets softer as it rises. Eight seconds later two players remain. They can finish without a final accent.
* **Four clocks.** Here the players agree exactly on their pulse. The entrances change the balance without displacing time.

## Reproduction

Python 3, standard library only. Supply the directory of the original *Air* performance JSON files and a separate output directory.

```sh
python3 reading.py <air-directory> <output-directory>
```

Each output has the same filename, 13 fields per note and half-quarter clock spacing as its source. The existing edition tag identifies the source material. The piano uses program 0, amplitude multiplier 1, center pan and neutral shade. The performer sets attack time, key release and velocity. A renderer supplies the recording, pedal, room and final tail. For a simultaneous unison on the same tuned key, take the stronger stroke and longest release. Separate voice events remain in the data for the score and any visualizations. Long key holds are allowed to decay naturally. A repeated attack later in the phrase needs a fresh hammer stroke.

The opening table of `reading.py` gives each piece its own map of pace and dynamics. Locations are measured in written quarter notes. Each point gives a central velocity and a percentage of the local Air tempo. The final column places small additional waits before specific arrivals. The second table sets articulation, freedom of timing, initial balance and passages in which one or more voices should come forward. Internal part numbers begin at zero.

Within that design the player groups lines at rests, entrances and plausible lifts, attends to held dissonances and their resolutions, and varies release and attack around each line's own turning point. The function `treatment` contains exceptions such as the high octave bands in I, the knock in XVIII, the two strands in XX and the posthorn in XXI. There is no random timing component.

The script checks that every score event survives, the clock is strictly increasing, each part remains in order and every attack has a positive duration. It prints the movement, event count, old and new playing times in seconds, and velocities at minimum, fifth percentile, median, ninety-fifth percentile and maximum.

The 53 movements contain 36,378 written events including 214 extra strokes at exact unisons. Their combined playing time is 1:57:52.6 before tails, about five seconds longer than the source. The fastest takes gain time and the quieter ones sometimes linger. About 95% of the written events fall between velocities 42 and 83. The distant octave bands of Prelude I go as low as 14.
