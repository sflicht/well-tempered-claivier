# Ink & Air

**Two performances of The Well-Tempered clAIvier**  
An independent edition for Sam • December 2026

Extract this entire folder. Open **index.html** in a desktop browser. The player, music and pictures work offline. The two folders of numbered MP3s also work in a music player. Each numbered pair is one track so that the transition is part of the performance.

Choose **Highlights** to try nine short scenes. **First concert** is a continuous programme of about fifty minutes. I would start with Air, switch to Ink at the break in VIII, and give the last five pairs an uninterrupted hearing. The two editions each run just under two hours including the appendix.

## The two readings

**Ink** puts the notes back under one pair of imaginary hands. The interventions concern timing, emphasis, attack and release, the width of the room, and the space between pieces. Some of these scores require more than ten fingers. Listen to how quickly the gigue in III, the quarrel in VII and the bourrée in XIX can stop. Leave the silence in VIII and the long wait in XVII intact.

**Air** treats the instruments as characters. The entire cycle has new electronic registrations. Fourteen synthesized sounds range from a stopped pipe through a transient-rich plucked string, a noise-edged bowed sound and a bell with inharmonic partials. Air also changes some notes and the shape of whole passages. This is an imaginary ensemble. The bow and wind references describe the intended gesture.

- In **VI**, a new treble line crosses into F major before the station begins. The second statement gathers speed, then the voice above it borrows the turn into the third.
- In **VII**, listen for the alto’s theft, the too-loud answer and the choir suddenly changing its mind. In **VIII** the last note of the prelude is still fading as the alto begins. The first slow E♭ in the bass after the break is the ground on which every arrival depends.
- In **XVII**, the fifth expected escape has a hole in it. The bass misses its cue and the children start again without it. The real arrival far later belongs to the fifth player.
- In **XIX**, the second beat of the sarabande stretches and the gigue is plucked. Listen to the four different ways of letting go become one in the bourrée.
- In **XX**, a change of bow becomes a pluck on the low strand. That sound moves into the first cello, then returns to the soloist as the ensemble folds up.
- In **XXI**, the animated coils have one lobe per partial during the relay. The last call comes from the fourth player inside a chord built over 58.402 Hz. Try the same passage on Ink to hear what the piano loses as its strings decay.
- In **XXII**, the main tempo curve reflects around the midpoint, the inner voices emerge on the return and the music erases the same marks it made. The palindrome concerns the pitches and written durations. The phrasing and the tail of the room are directional.
- In **XXIII**, the oncoming fugue begins to anticipate the next step by one beat, then two, then four. The long cantus keeps its route. The tuning moves gradually from Bach–Lehman towards quarter-comma meantone until the open fifth exposes the wolf. The tuning then recovers.
- In **XXIV**, the arrival releases almost a beat earlier and 29 attacks are removed in seven parts. Listen for the return of I starting at the bottom of the ensemble. The earlier appearance of V stays. Its encore gives way to the first answer of the canon.
- **La porta stretta** is a new encore composed for Air. The posthorn begins on the final B. A G-major turn makes it possible to climb into C and hear the first subject again. Two players remain after the others have gone.

## How to explore

Switch **Ink** and **Air** at any point. The player finds the corresponding location in the other score using its own tempo map. Loading the other MP3 can take a moment. The time bar covers a complete pair. The small marker is the change of movement. Cue times in the notes refer to the current movement.

| View | What to watch |
| --- | --- |
| Theatre | Folded birds, bells, counter-rotating clocks, a family tree, an eclipse, an overtone portrait, a projected Möbius band and other scenes follow the score. |
| Piano roll | Pitch, note length and register against the white playhead. Diamonds indicate the highlighted opening portion of an entry. |
| Parts | One lane per written voice. Useful for seeing which player owns a repeated note. |

Choose a voice, then **Solo**. A simple synthesized study tone follows the selected line, including any note already underway. Use **Next entrance** to skip a rest. **Ensemble** brings back the actual recording. The menu changes visual emphasis only until you press Solo. Some scenes show a collective transformation, so use Parts for a precise isolated view.

Keyboard shortcuts are Space for playback, the arrow keys for five-second jumps, V for views, F for expansion, and I or A for the edition. If a button or slider has focus, its ordinary keyboard controls take precedence.

## Inside the folder

Each edition has 24 pairs and four extras. Air adds the encore. Number 25 is the table canon, 26 the tempo canon, 27 the permutations and 28 the walking quartet. Each movement has a separate performance file, MIDI and MusicXML. For example, the B-flat major fugue in Air has the files `air/21f.json`, `air/midi/21f.mid` and `air/notation/21f.musicxml`. The letter p identifies a prelude. The extras use f as a file suffix.

**MusicXML** preserves the written notes, parts and meter for editing. It represents the main musical directions with an approximate local tempo. The timing of the early release in XXIV is rounded to a beat in the notation. The fixed, tempered and evolving pitches, envelopes, room and detailed performance timing belong to the rendered editions. MIDI has the performance clock, lengths, velocities, pan and bends, with standard instrument approximations. It uses port meta-events for large ensembles and a two-semitone bend range. A sequencer that collapses all ports into one may misplay those tracks. The MP3s are the reference.

The accompanying [technical notes](BUILD.md) explain how to rebuild the performances and pictures. The master floating-point audio are generated during the build. The release contains compressed stereo audio.

## Provenance

The source is [sflicht/well-tempered-claivier at c40ccf60](https://github.com/sflicht/well-tempered-claivier/tree/c40ccf60f588dd6e7cf5c2b5729bd739cc06cd7d). Music by Sam and Claude, including material by J. S. Bach and other sources documented in the original pair notes. Examples include John Bull in XXIII, BWV 806 in XIX and the posthorn of BWV 992 in XXI. The new performance interpretations, selected rewrites, visual theatre and encore are for this independent edition. The [published project](https://sflicht.github.io/well-tempered-claivier/#/) remains available for comparison.

Ink uses FluidSynth with TimGM6mb by Tim Brechbill and David Bolton. No SoundFont is included. Cormorant Garamond is distributed with its SIL Open Font License in `type/OFL.txt`.
