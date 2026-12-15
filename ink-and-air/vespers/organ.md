# The small positive

The quietest registration has the most work to do. At the end of the pastorale, try following the upper E until a new bass comes in below it. The E has been sinking with the rest of the instrument. For the duration of this last note, its pipe keeps the pitch it had when the key went down. The low B has already returned to the tuning of the fugue.

When the tune moves to the alto at bar 13, the lower voice gets a little more of the Principal. The upper voice has the lighter four-foot pipe. At bar 17 the two draw closer in colour. The four-foot sound lasts through the high answer in bar 21. As the answer falls away, the eight-foot pipes are left speaking.

In the ricercar the upper pair sits a little to the left and the lower pair to the right. The two choirs answer each other from bar 33. Only in bars 48–54 do the new attacks bring in the two-foot rank. Listen for the small change in the middle of the last cadence as the alto takes up the pastorale again. In *The last swallow* the leader has just a trace of the chimney flute. The lower reply has a little more wood in its sound.

## Inside the instrument

The five ranks are a stopped Gedackt 8′, Principal 8′, Rohrflöte 4′, Octave 4′ and Superoctave 2′. This is an imagined instrument. Each line can have its own stops and a pipe can take a new tuning on its next attack. A held note keeps its registration. The bell has its own tuning and decays freely.

[organ.cpp](organ.cpp) makes the sound from partials and filtered air. Each pipe has a repeatable spectrum, a delay before the fundamental fills out, and a small standing error. Some upper modes speak earlier. A shared wind supply reacts to the opening and closing of the pallets. The two eight-foot ranks stay close to the written pitch so that the beating against the bell remains audible. The upper ranks have a little more latitude.

[organ.py](organ.py) puts the lines in the same room. Early reflections come from image sources in a chapel with an off-centre listener. A diffuse stereo response follows, with a longer decay in the bass. The impulse responses are synthesized. There are no recordings of pipes or rooms in this instrument.

### Reproduction

Python 3.11 or later, NumPy, SciPy and a C++17 compiler named `g++` suffice on Linux. Import `render` from `organ`. The first call builds the shared object in a temporary directory. Use the registration `prelude`, `fugue` or `after`. Each event gives a zero-based part, start and release in seconds, MIDI note, cents from equal temperament, velocity and a one-based fractional bar number. Allow about 2.5 seconds after the last release. Render all parts in a single call so they share wind pressure, timing and gain.

The result is one stereo float32 array per part, including that part's reflections. At 44,100 samples per second they sum to a peak of 0.8 before mastering. Here is a check of the stem contract.

```python
import numpy as np
from organ import render

notes = [(v, 0.2, 3.35, p, 0., 64, 1.)
         for v, p in enumerate((76, 71, 68, 52, 40))]
a = render(notes, 6, 'prelude')
b = render(reversed(notes), 6, 'prelude')
assert len(a) == 5
assert all(x.dtype == np.float32 and x.shape == (264600, 2) for x in a)
assert all(np.array_equal(x, y) for x, y in zip(a, b))
assert abs(np.max(np.abs(sum(a))) - .8) < 1e-6
```
