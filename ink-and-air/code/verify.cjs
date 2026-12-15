'use strict';
// Run from the album root with: node code/verify.cjs
// This exercises the actual renderer and both score tables, without a DOM,
// audio device, MP3s or browser. Hash comparisons are within the same run
// so they don't require a particular system font or a saved golden image.
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {performance} = require('node:perf_hooks');
const {createCanvas} = require('@napi-rs/canvas');
const start = performance.now();
const theatre = require('../stage/scored.js');
const book = require('../stage/data.json');
const routes = require('../stage/routes.json');
const modes = ['Theatre', 'Atlas', 'Roll', 'Parts'];
const canvas = createCanvas(320, 180);
const ctx = canvas.getContext('2d');
const parts = new Map();
const counts = {notes: 0, frames: 0, solos: 0, seeks: 0, clockChecks: 0};
const close = (a, b, label) => {
  if (Math.abs(a - b) < 1e-6) return;
  assert.fail(label + ' expected ' + b + ', got ' + a);
};

function checkTrack(track, ed, no) {
  assert.equal(track.ed, ed);
  assert.equal(track.no, no);
  assert.equal(track.m.length, no <= 24 ? 2 : 1);
  assert(track.seconds > 0 && Number.isFinite(track.seconds));
  assert.equal(track.cut, no <= 24 ? track.m[0].duration : 0);
  close(track.m.reduce((sum, m) => sum + m.duration, 0), track.seconds, ed + no + ' duration');
  for (const [index, m] of track.m.entries()) {
    const {id, b, e, voices, end, duration} = m;
    assert(id && !parts.has(id), 'Missing or duplicate movement ' + id);
    parts.set(id, m);
    assert.equal(m.no, no, id);
    assert.equal(m.ed, ed, id);
    assert.equal(m.pre, no <= 24 && index === 0, id);
    assert(voices.length && e.length && m.bar > 0 && m.gain > 0 && Number.isFinite(m.gain), id);
    assert.equal(b[0], 0, id);
    assert.equal(b.length, 2 * end + 1, id + ' half-beat clock');
    assert(b.at(-1) <= duration + .001, id + ' clock ends after the recording');
    for (let i = 1; i < b.length; i++) {
      assert(b[i] > b[i-1] && Number.isFinite(b[i]), id + ' non-increasing clock');
      // Check exact table points and linear interpolation independently.
      close(theatre.when(i / 2, b), b[i], id);
      close(theatre.at((b[i-1] + b[i]) / 2, b), (i - .5) / 2, id);
      counts.clockChecks += 2;
    }
    close(theatre.at(duration + 1, b), end, id + ' release');
    close(theatre.when(-1, b), 0, id + ' before first beat');
    for (const [beat, label] of m.cues) {
      assert(beat >= 0 && beat < end && theatre.when(beat, b) < duration && label, id + ' invalid cue');
    }
    for (const [beat, i] of m.entries) {
      assert(beat >= 0 && beat < end && voices[i], id + ' invalid entry');
    }

    const used = new Set();
    let previous = 0;
    for (const [k, note] of e.entries()) {
      const [on, off, key, level, i, beat, length, flag, , stop, amp, pan] = note;
      // A prelude may ring into its fugue, so compare gate releases against
      // the complete pair. The next movement starts at the exact cut.
      if (!(note.length === 13 && note.every(Number.isFinite) &&
            on >= previous && on < duration && off > on &&
            off <= (m.pre ? track.seconds : duration) + .001 &&
            Number.isInteger(key) && key >= 0 && key <= 127 && level > 0 &&
            Number.isInteger(i) && voices[i] && beat >= 0 &&
            length > 0 && beat + length <= end + .001 && (flag === 0 || flag === 1) &&
            Number.isInteger(stop) && stop >= 0 && stop <= 15 && amp > 0 && Math.abs(pan) <= 1)) {
        assert.fail(id + ' malformed note ' + k + ' ' + JSON.stringify(note));
      }
      previous = on;
      used.add(i);
    }
    assert.equal(used.size, voices.length, id + ' empty voice');
    counts.notes += e.length;
  }
}

assert.equal(book.ink.length, 28);
assert.equal(book.air.length, 30);
for (const ed of ['ink', 'air']) {
  book[ed].forEach((track, i) => checkTrack(track, ed, i===29?31:i + 1));
}
// Flip editions at fractional beats. The performance times are allowed to
// differ, but the score location after both flips must be unchanged.
book.ink.forEach((track, i) => track.m.forEach((ink, j) => {
  const air = book.air[i].m[j];
  assert.equal(ink.end, air.end, ink.id);
  for (const ratio of [.0093, .4651, .9738]) {
    const t = ink.b.at(-1) * ratio;
    const other = theatre.when(theatre.at(t, ink.b), air.b);
    close(theatre.when(theatre.at(other, air.b), ink.b), t, ink.id + ' edition switch');
  }
}));
const paths = Array.from({length: 8}, (_, i) => i.toString(2).padStart(3, '0'));
assert.deepEqual(Object.keys(routes).sort(), paths);
for (const bits of paths) {
  const route = routes[bits];
  checkTrack(route, 'air', 30);
  assert.equal(route.path, bits);
  assert.deepEqual(route.m[0].forks, [...bits].map(Number));
  assert.deepEqual(route.m[0].b, routes['000'].m[0].b, bits + ' incompatible clock');
}
assert.equal(parts.size, 114);

function render(m, seconds, mode = 'Theatre', solo = -1, hud = 1) {
  const label = [m.id, mode, seconds.toFixed(4), solo].join(' ');
  try {
    // Reuse the same target across seeks, changing scenes, voices and clocks.
    const q = theatre.draw(ctx, canvas.width, canvas.height, m, seconds, mode, solo, hud);
    close(q, theatre.at(seconds, m.b), label);
    const pixels = canvas.data(); // force the native canvas to rasterize
    const first = pixels.readUInt32LE(0);
    let varied = false;
    for (let n = 0; n < pixels.length; n += 4 * 73) {
      if (pixels[n+3] !== 255) assert.fail('transparent background');
      if (pixels.readUInt32LE(n) !== first) varied = true;
    }
    assert(varied, 'flat frame');
    counts.frames++;
    if (solo >= 0) counts.solos++;
    return createHash('sha256').update(pixels).digest('hex');
  } catch (err) {
    err.message = label + ' ' + err.message;
    throw err;
  }
}

// At a mid-note instant check four different drawings and the selected
// voice in each. Vary the distant seek between start and final release.
const replay = [];
for (const m of parts.values()) {
  const note = m.e[Math.floor(m.e.length * .58)];
  const at = (note[0] + Math.min(note[1], m.duration)) / 2;
  const hashes = new Set();
  for (const mode of modes) {
    const hash = render(m, at, mode);
    hashes.add(hash);
    const solo = render(m, at, mode, note[4]);
    if (mode === 'Parts' && m.voices.length > 1) {
      assert.notEqual(solo, hash, m.id + ' unresponsive voice highlight');
    }
    render(m, (m.no + replay.length) % 2 ? m.duration - .005 : 0, mode, -1, 0);
    replay.push({m, at, mode, hash});
  }
  assert.equal(hashes.size, modes.length, m.id + ' duplicate view');
  assert.equal(m.lines.length, m.voices.length, m.id);
  assert.equal(m.lines.flat().length, m.e.length, m.id);
}
// Revisit after Atlas cache eviction and unrelated scenes. Check exact
// pixels, not only that the renderer can seek without throwing.
for (const {m, at, mode, hash} of replay) {
  assert.equal(render(m, at, mode), hash, m.id + ' ' + mode + ' changed after seeking');
  counts.seeks++;
}

// Give the short-lived visual jokes and the finale's handoffs explicit coverage.
for (const [no, beats] of [
  [7, [107.9, 112.4, 181]], [8, [99, 106]], [11, [167, 169.5, 172.6, 231.8]],
  [16, [26.5, 152, 238]], [18, [86, 262, 290]], [21, [222, 243, 251]],
  [24, [171.5, 208, 211.5, 236, 244, 249]]
]) {
  for (const ed of ['ink', 'air']) {
    const m = book[ed][no-1].m[1];
    for (const beat of beats) render(m, theatre.when(beat, m.b));
  }
}

for (const q of [1,23,33,42,48,56,77,84,98,107,118,137]) {
  const m=book.air[29].m[0];
  render(m,theatre.when(q,m.b));
}

// Future choices must not change the music or the picture before the fork.
const endings = new Set();
for (const bits of paths) {
  const m = routes[bits].m[0];
  for (let i = 0; i < 3; i++) {
    const common = routes[bits.slice(0, i).padEnd(3, '0')].m[0];
    const fork = (i+1) * 24;
    const before = n => n[5] < fork;
    assert.deepEqual(m.e.filter(before), common.e.filter(before), bits + ' changed its prefix');
    const t = theatre.when(fork - .25, m.b);
    assert.equal(render(m, t), render(common, t), bits + ' leaked a future fork');
  }
  endings.add(render(m, theatre.when(118, m.b), 'Theatre', -1, 0));
}
assert.equal(endings.size, paths.length, 'Repeated visual ending');
console.log({movements: parts.size, modes, paths: endings.size, ...counts,
  elapsedSeconds: +((performance.now() - start) / 1000).toFixed(2)});
