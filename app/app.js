/* The Well-Tempered clAIvier: listening app.
   Plain JavaScript, no build step.  Reads catalog.json (written by tools/build_app.py), plays the
   rendered MP3s or a live synth driven by the score, and scrolls the engraved score strip in time
   with whichever is playing.  Routes live in the hash: #/, #/pair/15, #/pair/15/fugue,
   #/appendix/table-canon, #/extras/mobius, #/guide (optional ?v=earlier, ?t=seconds). */
'use strict';
(() => {
  // ------------------------------------------------------------------------------------------
  // Small helpers
  // ------------------------------------------------------------------------------------------
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = s => { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
  const fmtLong = s => { const m = Math.round((s || 0) / 60); return m < 1 ? '< 1 min' : m + ' min'; };
  const fmtSize = b => b >= 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' KB';
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const store = {
    get(k, d) { try { const v = localStorage.getItem('wtc:' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('wtc:' + k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } },
    del(k) { try { localStorage.removeItem('wtc:' + k); } catch (e) { /* storage unavailable */ } },
    trySet(k, v) { try { localStorage.setItem('wtc:' + k, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };
  const jsonCache = new Map();
  const loadJSON = url => {
    if (!jsonCache.has(url)) jsonCache.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(url + ': ' + r.status); return r.json(); }));
    return jsonCache.get(url);
  };
  const textCache = new Map();
  const loadText = url => {
    if (!textCache.has(url)) textCache.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(url + ': ' + r.status); return r.text(); }));
    return textCache.get(url);
  };
  const h = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
  // Scripts used by only some views (the Moebius strip, the Theatre) load when first needed.
  const scriptCache = new Map();
  const loadScript = src => {
    if (!scriptCache.has(src)) scriptCache.set(src, new Promise((resolve, reject) => {
      const s = document.createElement('script'); s.src = src; s.async = true;
      s.onload = () => resolve(); s.onerror = () => { scriptCache.delete(src); reject(new Error(src + ' did not load')); };
      document.head.appendChild(s);
    }));
    return scriptCache.get(src);
  };
  function saveFile(blob, name) {   // hand the viewer a file (bookmarks export)
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  }

  // ------------------------------------------------------------------------------------------
  // Catalogue
  // ------------------------------------------------------------------------------------------
  let CAT = null;
  let ORDER = [];              // every piece, in display order
  const ROUTES = {};           // route -> piece id
  const P = id => CAT.pieces[id];
  const groupOf = p => CAT.groups.find(g => g.pieces.includes(p.id));
  const dataOf = (p, version) => (version === 'earlier' && p.earlier) ? p.earlier : p;
  const groupLabel = g => g.kind === 'pair' ? `Pair ${g.roman} · ${g.key}` : g.title;
  const pieceLabel = p => p.short + (p.sub ? ' · ' + p.sub : '');
  const hrefOf = (p, version, extra) => '#/' + p.route + ((version === 'earlier' || extra) ? '?' + [version === 'earlier' ? 'v=earlier' : '', extra || ''].filter(Boolean).join('&') : '');

  // ------------------------------------------------------------------------------------------
  // Timing: score quarters <-> seconds under the movement's tempo map (as tools/render_music.py)
  // ------------------------------------------------------------------------------------------
  function scoreEnd(score) {
    let end = 0;
    for (const v of score.voices) if (v.e.length) { const e = v.e[v.e.length - 1]; end = Math.max(end, e[0] + e[1]); }
    return end;
  }
  function makeTiming(score) {
    const m = score.tmap && score.tmap.length ? score.tmap : [[0, score.bpm, 0]];
    const end = scoreEnd(score);
    const secOf = q => {
      let sec = 0;
      for (let k = 0; k < m.length; k++) {
        const [t0, b0] = m[k]; const nx = m[k + 1] || [Infinity, b0, 0]; const [t1, b1, ramp] = nx;
        if (q <= t0) break;
        const e = Math.min(q, t1);
        if (ramp && b1 !== b0 && isFinite(t1)) { const bt = b0 + (b1 - b0) * (e - t0) / (t1 - t0); sec += 60 * (t1 - t0) / (b1 - b0) * Math.log(bt / b0); }
        else sec += (e - t0) * 60 / b0;
        if (q <= t1) break;
      }
      return sec;
    };
    const qOf = sec => {
      if (sec <= 0) return 0;
      let lo = 0, hi = end + 64;
      for (let k = 0; k < 44; k++) { const mid = (lo + hi) / 2; if (secOf(mid) < sec) lo = mid; else hi = mid; }
      return (lo + hi) / 2;
    };
    const barQ = score.meter[0] * 4 / score.meter[1];
    return { secOf, qOf, end, total: secOf(end), barQ, barOf: q => 1 + Math.floor(Math.max(0, Math.min(q, end - 1e-3)) / barQ + 1e-6) };
  }
  // A rubato clock (renders/<name>.clock.json, written next to a render played with rubato):
  // {step_quarters, seconds}, the audio second at every step of score time from quarter 0.  Linear
  // between steps; past the last step it runs on at the last step's pace.  null if unusable.
  function makeClock(c) {
    const step = c && +c.step_quarters > 0 ? +c.step_quarters : 0.5;
    const S = (c && Array.isArray(c.seconds) ? c.seconds : []).map(Number);
    if (S.length < 2 || !S.every(isFinite) || S.some((s, k) => k && s < S[k - 1])) return null;
    const n = S.length, lastQ = (n - 1) * step;
    let pace = 0;
    for (let k = n - 1; k > 0 && !(pace > 0); k--) pace = (S[k] - S[k - 1]) / step;
    if (!(pace > 0)) return null;
    const secOf = q => {
      if (q <= 0) return S[0];
      if (q >= lastQ) return S[n - 1] + (q - lastQ) * pace;
      const x = q / step, k = Math.floor(x);
      return S[k] + (S[k + 1] - S[k]) * (x - k);
    };
    const qOf = sec => {
      if (sec <= S[0]) return 0;
      if (sec >= S[n - 1]) return lastQ + (sec - S[n - 1]) / pace;
      let lo = 0, hi = n - 1;                  // S[lo] <= sec < S[hi]
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] <= sec) lo = m; else hi = m; }
      return (lo + (sec - S[lo]) / (S[hi] - S[lo])) * step;
    };
    return { secOf, qOf, step, seconds: S };
  }
  const clockCache = new Map();
  const loadClock = url => {
    if (!clockCache.has(url)) clockCache.set(url, loadJSON(url).then(makeClock).catch(() => null));
    return clockCache.get(url);
  };

  // ------------------------------------------------------------------------------------------
  // Live synth (the listening room's engine): any temperament, per-note cents, solo/mute
  // ------------------------------------------------------------------------------------------
  const TNAMES = { 'equal': 'Equal', 'bach-lehman': 'Bach–Lehman 1722', 'werckmeister3': 'Werckmeister III', 'kirnberger3': 'Kirnberger III', 'vallotti': 'Vallotti', 'meantone': '¼-comma meantone' };
  const TBLURB = {
    'equal': 'Every fifth narrowed by 2¢. All keys identical; no key has a colour of its own.',
    'bach-lehman': 'Lehman’s reading of the loops on Bach’s 1722 title page: C–E region sweet, sharp keys brighter, every key playable.',
    'werckmeister3': 'Four narrowed fifths (C–G–D–A, B–F♯). Near keys pure-ish, remote keys tense.',
    'kirnberger3': 'Four narrowed fifths C–G–D–A–E, the rest pure: very pure C major, sharper remote keys.',
    'vallotti': 'Six narrowed fifths F–B, six pure. A gentle circulating temperament.',
    'meantone': 'Pure major thirds in the near keys, a howling wolf between G♯ and E♭. The system the well-tempered keyboard escaped.',
  };
  // One note of the synth's keyboard sound, into dest (a voice's level).  elapsed > 0: a chased note,
  // which enters at the level its decay has reached.  Returns the oscillator.
  function sound(ctx, wave, dest, when, dur, hz, p, v, elapsed) {
    const o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
    o.setPeriodicWave(wave); o.frequency.value = hz;
    f.type = 'lowpass'; f.frequency.value = Math.min(9000, 900 + v * 40 + (p - 40) * 30);
    const peak = Math.pow(v / 127, 1.6) * 0.16, tau = Math.max(0.25, Math.min(2.4, 1.9 - (p - 60) * 0.03));
    g.gain.setValueAtTime(0, when);
    if (elapsed > 0) {
      const lvl = peak * 0.25 + peak * 0.75 * Math.exp(-elapsed / tau);
      g.gain.linearRampToValueAtTime(lvl, when + 0.015); g.gain.setTargetAtTime(peak * 0.25, when + 0.015, tau);
    } else { g.gain.linearRampToValueAtTime(peak, when + 0.005); g.gain.setTargetAtTime(peak * 0.25, when + 0.005, tau); }
    const off = when + Math.max(0.05, dur); g.gain.setTargetAtTime(0, off, 0.07);
    o.connect(f); f.connect(g); g.connect(dest); o.start(when); o.stop(off + 0.6);
    return o;
  }
  function wavHeader(frames, rate) {   // 16-bit stereo PCM
    const v = new DataView(new ArrayBuffer(44)), text = (i, s) => { for (const c of s) v.setUint8(i++, c.charCodeAt(0)); };
    text(0, 'RIFF'); v.setUint32(4, 36 + frames * 4, true); text(8, 'WAVEfmt '); v.setUint32(16, 16, true);
    v.setUint16(20, 1, true); v.setUint16(22, 2, true); v.setUint32(24, rate, true); v.setUint32(28, rate * 4, true);
    v.setUint16(32, 4, true); v.setUint16(34, 16, true); text(36, 'data'); v.setUint32(40, frames * 4, true);
    return v.buffer;
  }
  const Synth = {
    ctx: null, master: null, wave: null, live: new Set(), timer: null, playing: false,
    startCtx: 0, startPos: 0, ptr: 0, flat: [], score: null, timing: null, tempo: 1,
    temp: store.get('temp', 'bach-lehman'), state: {}, hasCents: false, onend: null, key: null,
    buses: [], levels: {},
    // The instrument's room: the same graph live and in the offline (WAV export) context.
    graph(ctx) {
      const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 4;
      const master = ctx.createGain(); master.gain.value = 0.9;
      const dry = ctx.createGain(); dry.gain.value = 0.8; const wet = ctx.createGain(); wet.gain.value = 0.22;
      const rev = ctx.createConvolver(); const len = Math.floor(ctx.sampleRate * 2.2), ir = ctx.createBuffer(2, len, ctx.sampleRate);
      let seed = 0x2545f491;
      const rnd = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
      for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let k = 0; k < len; k++) d[k] = (rnd() * 2 - 1) * Math.pow(1 - k / len, 3.2); }
      rev.buffer = ir; master.connect(dry); master.connect(rev); rev.connect(wet); dry.connect(comp); wet.connect(comp); comp.connect(ctx.destination);
      const n = 12, re = new Float32Array(n), im = new Float32Array(n);
      [0, 1, .42, .26, .18, .1, .07, .045, .03, .02, .012, .008].forEach((a, k) => { im[k] = a; });
      return { master, wave: ctx.createPeriodicWave(re, im) };
    },
    ensure() {
      if (this.ctx) return;
      const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      const G = this.graph(ctx); this.master = G.master; this.wave = G.wave; this.buses = [];
    },
    // Per-voice level (the mixer's slider, 0..1.5), kept per movement on this device.
    level(i) { const x = this.levels[i]; return typeof x === 'number' && isFinite(x) ? clamp(x, 0, 1.5) : 1; },
    bus(i) {
      let b = this.buses[i];
      if (!b) { b = this.buses[i] = this.ctx.createGain(); b.gain.value = this.level(i); b.connect(this.master); }
      return b;
    },
    setLevel(i, x) {
      this.levels[i] = clamp(x, 0, 1.5);
      const keep = {}; Object.keys(this.levels).forEach(k => { if (Math.abs(this.levels[k] - 1) > 1e-3) keep[k] = this.levels[k]; });
      if (Object.keys(keep).length) store.set('lvl:' + this.key, keep); else store.del('lvl:' + this.key);
      const b = this.buses[i]; if (b) b.gain.setTargetAtTime(this.level(i), this.ctx.currentTime, 0.03);
    },
    // Notes: [onset, performed length (quarters, = max(1/32, d * gate) as in render_music.py),
    // pitch, velocity, voice, cents or null].  score.perf (tools/build_app.py) carries the exact
    // gates and per-note cents; without it, a 0.97 gate and the compact score's cents are used.
    load(score, timing, key) {
      if (this.key === key) return;
      this.stop(); this.key = key; this.score = score; this.timing = timing; this.state = {}; this.startPos = 0;
      this.buses.forEach(b => { try { b.disconnect(); } catch (e) { /* already gone */ } }); this.buses = [];
      const lv = store.get('lvl:' + key, {}); this.levels = lv && typeof lv === 'object' ? lv : {};
      const flat = [];
      if (score.perf) score.perf.v.forEach((evs, i) => evs.forEach(e => flat.push([e[0], e[1], e[2], e[3], i, e.length > 4 ? e[4] : null])));
      else score.voices.forEach((v, i) => v.e.forEach(e => flat.push([e[0], Math.max(1 / 32, e[1] * 0.97), e[2], e[3], i, e.length > 4 ? e[4] : null])));
      flat.sort((a, b) => a[0] - b[0]); this.flat = flat;
      this.tagged = flat.filter(n => n[5] !== null).length;
      this.hasCents = this.tagged > 0;
    },
    // Per note: an untagged note follows the selected temperament; a note with its own cents
    // sounds at equal temperament + cents.  That is render_music.py's rule for scores with
    // cents_reference "equal" (Fugue XXI's natural harmonics), and for Prelude IX, whose cents
    // are measured from the equal temperament it is rendered in.  An explicit 0 is a tagged note.
    hz(p, c) { const dev = CAT.temps[this.temp] || CAT.temps['equal']; return 440 * Math.pow(2, (p - 69 + (c !== null && c !== undefined ? c : dev[((p % 12) + 12) % 12]) / 100) / 12); },
    note(when, dur, p, v, cents, elapsed, i) {
      const o = sound(this.ctx, this.wave, this.bus(i), when, dur, this.hz(p, cents), p, v, elapsed);
      this.live.add(o); o.onended = () => this.live.delete(o);
    },
    // A WAV of quarters qa..qb as the synth would play it now (temperament, tempo, solo/mute, voice
    // levels), plus `tail` seconds of decay.  Rendered offline in 20-second pieces, each with a
    // 3-second run-in (the room's tail, notes already sounding) and crossfaded into the next over
    // 2048 samples, as Ink & Air's Export Live WAV does; 44.1 kHz, 16-bit stereo.
    async renderWav(qa, qb, tail, progress) {
      const Ctx = window.OfflineAudioContext || window.webkitOfflineAudioContext;
      if (!Ctx) throw new Error('this browser cannot render audio offline');
      const T = this.timing, tempo = this.tempo, rate = 44100, s0 = T.secOf(qa), s1 = T.secOf(qb);
      const n = Math.round(((s1 - s0) / tempo + tail) * rate);
      const notes = [];
      for (const x of this.flat) {
        if (x[0] >= qb - 1e-9) break;
        if (!this.audible(x[4])) continue;
        const on = (T.secOf(x[0]) - s0) / tempo, off = (T.secOf(x[0] + x[1]) - s0) / tempo;
        if (off > 0) notes.push([on, off, x]);
      }
      if (!notes.length || n <= 0) throw new Error('nothing sounds here (are all the voices muted?)');
      const step = 20 * rate, overlap = 2048, run = 3 * rate, parts = [wavHeader(n, rate)];
      let last = null, peak = 0, ticks = performance.now();
      for (let j = 0; j < n; j += step) {
        const size = Math.min(step, n - j), len = Math.min(step + overlap, n - j), pre = Math.min(j, run);
        const ctx = new Ctx(2, pre + len, rate), G = this.graph(ctx), buses = [];
        const bus = i => buses[i] || (buses[i] = (() => { const b = ctx.createGain(); b.gain.value = this.level(i); b.connect(G.master); return b; })());
        const t0 = (j - pre) / rate, t1 = (j + len) / rate;
        for (const [on, off, x] of notes) {
          if (on >= t1) break;
          if (off <= t0) continue;
          const [, , p, v, i, c] = x, hz = this.hz(p, c);
          if (on >= t0) sound(ctx, G.wave, bus(i), on - t0, off - on, hz, p, v, 0);
          else sound(ctx, G.wave, bus(i), 0, off - t0, hz, p, v, t0 - on);
        }
        const buf = await ctx.startRendering();
        const L = buf.getChannelData(0).subarray(pre), R = buf.getChannelData(1).subarray(pre);
        const out = new DataView(new ArrayBuffer(4 * size));
        for (let k = 0; k < size; k++) {
          let a = L[k], b = R[k];
          if (last && k < last[0].length) { const w = k / last[0].length; a = last[0][k] + (a - last[0][k]) * w; b = last[1][k] + (b - last[1][k]) * w; }
          const fade = Math.min(1, (j + k) / 256, (n - 1 - j - k) / 1024);
          a *= fade; b *= fade; peak = Math.max(peak, Math.abs(a), Math.abs(b));
          out.setInt16(4 * k, Math.round(32767 * clamp(a, -1, 1)), true);
          out.setInt16(4 * k + 2, Math.round(32767 * clamp(b, -1, 1)), true);
        }
        last = [L.slice(size, len), R.slice(size, len)];
        parts.push(out.buffer);
        if (progress) progress((j + size) / n);
        if (performance.now() - ticks > 50) { await new Promise(r => setTimeout(r, 0)); ticks = performance.now(); }
      }
      if (!(peak > 1e-5)) throw new Error('nothing sounds here (are all the voices muted?)');
      return new Blob(parts, { type: 'audio/wav' });
    },
    audible(i) {
      const st = this.state; const solos = Object.keys(st).filter(k => st[k] === 'solo');
      if (st[i] === 'muted') return false; return !solos.length || st[i] === 'solo';
    },
    cycleVoice(i) {
      const st = this.state[i] || 'on'; const solos = Object.values(this.state).filter(x => x === 'solo').length;
      this.state[i] = st === 'on' ? 'solo' : st === 'solo' ? 'muted' : 'on';
      if (st === 'on' && solos) this.state[i] = 'solo';
    },
    pos() { return this.playing ? this.timing.qOf(this.timing.secOf(this.startPos) + (this.ctx.currentTime - this.startCtx) * this.tempo) : this.startPos; },
    play() {
      this.ensure(); if (this.ctx.state === 'suspended') this.ctx.resume();
      if (this.startPos >= this.timing.end - 0.01) this.startPos = 0;
      this.playing = true; this.startCtx = this.ctx.currentTime + 0.08;
      this.ptr = this.flat.findIndex(n => n[0] >= this.startPos - 1e-6); if (this.ptr < 0) this.ptr = this.flat.length;
      // Chase: after a seek, resume, tempo, tuning or voice change, notes already sounding
      // (onset < position < performed end) start at once with their remaining duration.
      const T = this.timing, s0 = T.secOf(this.startPos);
      for (let k = 0; k < this.ptr; k++) {
        const [t, len, p, v, i, c] = this.flat[k];
        if (t + len > this.startPos + 1e-6 && this.audible(i)) this.note(this.startCtx, (T.secOf(t + len) - s0) / this.tempo, p, v, c, (s0 - T.secOf(t)) / this.tempo, i);
      }
      clearInterval(this.timer); this.timer = setInterval(() => this.sched(), 30); this.sched();
    },
    sched() {
      if (!this.playing) return;
      const T = this.timing, ahead = this.ctx.currentTime + 0.25, s0 = T.secOf(this.startPos);
      while (this.ptr < this.flat.length) {
        const [t, len, p, v, i, c] = this.flat[this.ptr]; const st = T.secOf(t), when = this.startCtx + (st - s0) / this.tempo;
        if (when > ahead) break;
        if (this.audible(i) && when >= this.ctx.currentTime - 0.02) this.note(when, (T.secOf(t + len) - st) / this.tempo, p, v, c, 0, i);
        this.ptr++;
      }
      if (this.pos() >= T.end + 0.5) { this.stop(); this.startPos = 0; if (this.onend) this.onend(); }
    },
    stop() {
      if (this.playing && this.ctx) this.startPos = this.pos();
      this.playing = false; clearInterval(this.timer);
      this.live.forEach(o => { try { o.stop(); } catch (e) { /* already stopped */ } }); this.live.clear();
    },
    seek(q) { const w = this.playing; this.stop(); this.startPos = clamp(q, 0, this.timing ? this.timing.end : 0); if (w) this.play(); },
    restart() { if (this.playing) { this.stop(); this.play(); } },
  };

  // ------------------------------------------------------------------------------------------
  // Player: one piece at a time, from a rendered MP3 or the live synth, with a queue
  // ------------------------------------------------------------------------------------------
  const audio = document.getElementById('audio');
  const family = k => (k.startsWith('binaural') || k === 'walk') ? 'binaural' : k.startsWith('excerpt') ? 'excerpt' : k;
  const savedPos = (p, version) => store.get(`pos:${p.id}:${version}`, 0);
  function sourcesOf(p, version) {
    const d = dataOf(p, version);
    return [...d.audio.map(e => ({ type: 'audio', key: e.kind, label: e.label, entry: e })), { type: 'synth', key: 'synth', label: 'Live synth' }];
  }
  function chooseSource(srcs, want) {
    want = want || store.get('source', 'piano');
    const full = srcs.filter(s => s.type === 'audio' && s.entry.start_q == null);
    return srcs.find(s => s.key === want)
      || full.find(s => family(s.key) === family(want))
      || full.find(s => s.key === 'walk') || full.find(s => s.key === 'piano')
      || full[0] || srcs.find(s => s.type === 'synth');
  }

  const Player = {
    piece: null, version: 'current', score: null, timing: null, source: null, playing: false,
    pendingSeek: null, token: 0, lastSave: 0, lastPosState: 0, error: null,
    clock: null,       // the rubato clock of the playing MP3, if it has one (else the tempo map maps it)
    loop: null,        // {a, b} in score quarters: playback crossing b returns to a
    lastQ: null, srcToken: 0,
    get queue() { return store.get('queue', 'pair'); },
    set queue(v) { store.set('queue', v); },
    isActive(p, version) { return !!this.piece && this.piece.id === p.id && this.version === version; },
    offset() { const e = this.source && this.source.entry; return e && e.start_q != null ? this.timing.secOf(e.start_q) : 0; },
    // Positions are kept as "score seconds" (the tempo map's time, as the synth plays at 100 %); an MP3
    // maps its own seconds to them through its rubato clock if it has one, else by its start offset.
    a2s(a) { return this.clock ? this.timing.secOf(this.clock.qOf(a)) : a + this.offset(); },
    s2a(s) { return this.clock ? this.clock.secOf(this.timing.qOf(s)) : s - this.offset(); },
    audioNow() { return this.pendingSeek != null ? this.pendingSeek : (audio.currentTime || 0); },
    scoreSec() {
      if (!this.source) return 0;
      if (this.source.type === 'synth') return this.timing.secOf(Synth.pos());
      return this.a2s(this.audioNow());
    },
    q() {
      if (!this.timing) return 0;
      if (this.source && this.source.type === 'synth') return Synth.pos();
      if (this.clock && this.source) return this.clock.qOf(this.audioNow());
      return this.timing.qOf(this.scoreSec());
    },
    // Seconds of score quarter q on the source's own time line (the clock and slider's seconds), and
    // on its performance time line (the Theatre's: an MP3's own seconds, else score seconds).
    tlOf(q) {
      if (!this.source || this.source.type === 'synth') return this.timing.secOf(q) / Synth.tempo;
      return this.clock ? this.clock.secOf(q) : this.timing.secOf(q) - this.offset();
    },
    perf() {
      const ck = this.source && this.source.type === 'audio' ? this.clock : null;
      return ck ? { id: 'clock:' + this.source.entry.clock, secOf: ck.secOf } : { id: 'tempo', secOf: this.timing.secOf };
    },
    timeline() {   // what the clock and the slider show, in the source's own seconds
      if (!this.source) return { cur: 0, dur: 0 };
      if (this.source.type === 'synth') return { cur: this.timing.secOf(Synth.pos()) / Synth.tempo, dur: this.timing.total / Synth.tempo };
      const dur = isFinite(audio.duration) && audio.duration > 0 ? audio.duration : Math.max(1, this.s2a(this.timing.total) + 3);
      return { cur: this.audioNow(), dur };
    },
    clockOf(src) { return src && src.type === 'audio' && src.entry.clock ? loadClock(src.entry.clock) : Promise.resolve(null); },
    setLoop(a, b) {
      if (a == null || !this.timing) { this.loop = null; emit(); return; }
      a = clamp(a, 0, this.timing.end); b = clamp(b, 0, this.timing.end);
      this.loop = b - a > 0.05 ? { a: Math.min(a, b), b: Math.max(a, b) } : null;
      this.lastQ = null; emit(); kick();
    },
    checkLoop() {   // playback crossing the loop's end returns to its start
      if (!this.loop || !this.playing) { this.lastQ = null; return; }
      const q = this.q();
      if (this.lastQ != null && this.lastQ < this.loop.b && q >= this.loop.b) { this.lastQ = this.loop.a; this.seekQ(this.loop.a); return; }
      this.lastQ = q;
    },
    load(p, version = 'current', opts = {}) {
      const promise = this.doLoad(p, version, opts);
      this.pending = { id: p.id, version, promise };
      promise.finally(() => { if (this.pending && this.pending.promise === promise) this.pending = null; });
      return promise;
    },
    async doLoad(p, version, opts) {
      const token = ++this.token;
      this.stopAll(true);
      const d = dataOf(p, version);
      let score;
      try { score = await loadJSON(d.score); } catch (e) { this.error = 'Could not load the score.'; emit(); return; }
      if (token !== this.token) return;
      const srcs = sourcesOf(p, version), source = chooseSource(srcs, opts.sourceKey);
      const clock = await this.clockOf(source);
      if (token !== this.token) return;
      this.piece = p; this.version = version; this.score = score; this.timing = makeTiming(score); this.error = null;
      this.touched = !!opts.autoplay;
      this.source = source; this.clock = clock; this.srcToken++;
      this.lastQ = null;
      const lp = opts.loop, end = this.timing.end;
      this.loop = lp && isFinite(lp.a) && isFinite(lp.b) && lp.b - lp.a > 0.05 ? { a: clamp(lp.a, 0, end), b: clamp(lp.b, 0, end) } : null;
      if (opts.posQ != null) opts.posSec = this.timing.secOf(opts.posQ);
      let pos = opts.posSec != null ? opts.posSec : savedPos(p, version);
      if (pos > this.timing.total - 2) pos = 0;
      this.resumedAt = opts.posSec == null && pos > 3 ? pos : 0;
      this.setup(pos, !!opts.autoplay);
      setMediaMetadata();
      emit();
    },
    pendingFor(p, version) { return this.pending && this.pending.id === p.id && this.pending.version === version ? this.pending.promise : null; },
    setup(scoreSecPos, autoplay) {
      const s = this.source;
      if (s.type === 'synth') {
        if (!audio.paused) audio.pause();
        Synth.load(this.score, this.timing, this.piece.id + ':' + this.version);
        Synth.onend = () => this.ended();
        Synth.startPos = this.timing.qOf(scoreSecPos);
        if (autoplay) this.play();
        return;
      }
      const e = s.entry;
      let target = this.s2a(scoreSecPos);
      if (e.start_q != null && (target < 0 || scoreSecPos > this.timing.secOf(e.end_q))) target = 0;
      target = Math.max(0, target);
      const url = new URL(e.src, location.href).href;
      const cur = audio.getAttribute('src') || '';
      const same = audio.src === url || (blobs.has(e.src) && cur === blobs.get(e.src));
      if (!same) { audio.src = blobs.get(e.src) || e.src; this.pendingSeek = target; }
      else if (audio.readyState >= 1) { audio.currentTime = target; this.pendingSeek = null; }
      else this.pendingSeek = target;
      if (autoplay) this.play();
    },
    play() {
      if (!this.source) return;
      this.touched = true;
      pauseVideos();
      if (this.source.type === 'synth') { Synth.play(); this.playing = true; this.afterStateChange(); return; }
      const pr = audio.play();
      if (pr && pr.catch) pr.catch(err => { if (err && err.name !== 'AbortError') { this.error = 'Playback was blocked or failed: ' + err.message; } this.playing = false; emit(); });
    },
    pause() {
      if (!this.source) return;
      if (this.source.type === 'synth') { Synth.stop(); this.playing = false; this.save(true); this.afterStateChange(); return; }
      audio.pause();
    },
    toggle() { if (this.playing) this.pause(); else this.play(); },
    stopAll(save) {
      if (save && this.piece) this.save(true);
      if (Synth.playing) Synth.stop();
      if (!audio.paused) audio.pause();
      this.playing = false;
    },
    seekScoreSec(sec) {
      if (!this.source) return;
      sec = Math.max(0, sec);
      if (this.source.type === 'synth') { Synth.seek(this.timing.qOf(sec)); }
      else {
        const t = Math.max(0, this.s2a(sec));
        if (audio.readyState >= 1 && isSeekable()) { audio.currentTime = Math.min(t, (audio.duration || t + 1) - 0.05); this.pendingSeek = null; }
        else this.pendingSeek = t;      // applied on loadedmetadata (or after the Blob swap)
      }
      this.save(true); kick();
    },
    seekQ(q) { this.seekScoreSec(this.timing.secOf(q)); },
    seekBy(ds) {   // ds in source seconds
      if (!this.source) return;
      if (this.source.type === 'synth') this.seekScoreSec(this.scoreSec() + ds * Synth.tempo);
      else this.seekScoreSec(this.a2s(this.audioNow() + ds));
    },
    seekTimeline(cur) {
      if (!this.source) return;
      if (this.source.type === 'synth') this.seekScoreSec(cur * Synth.tempo);
      else this.seekScoreSec(this.a2s(cur));
    },
    async setSource(key) {
      const srcs = sourcesOf(this.piece, this.version);
      const s = srcs.find(x => x.key === key); if (!s) return;
      const tok = ++this.srcToken, piece = this.piece;
      const clock = await this.clockOf(s);       // a rubato clock is fetched once, then cached
      if (tok !== this.srcToken || piece !== this.piece) return;
      const pos = this.scoreSec(), was = this.playing;
      this.stopAll(false);
      this.source = s; this.clock = clock; store.set('source', key);
      this.setup(pos, was);
      setMediaMetadata();
      emit();
    },
    save(force) {
      if (!this.piece || !this.timing) return;
      const now = Date.now(); if (!force && now - this.lastSave < 3000) return;
      this.lastSave = now;
      const sec = this.scoreSec();
      if (sec > 2 && sec < this.timing.total - 2) store.set(`pos:${this.piece.id}:${this.version}`, Math.round(sec * 10) / 10);
      else store.del(`pos:${this.piece.id}:${this.version}`);
    },
    afterStateChange() {
      if ('mediaSession' in navigator) { try { navigator.mediaSession.playbackState = this.playing ? 'playing' : 'paused'; } catch (e) { /* unsupported */ } }
      emit(); kick();
    },
    tick() {
      if (!this.playing) return;
      this.checkLoop();
      this.save(false);
      const now = Date.now();
      if (now - this.lastPosState > 1000 && this.source && this.source.type === 'audio' && 'mediaSession' in navigator && navigator.mediaSession.setPositionState && isFinite(audio.duration) && audio.duration > 0) {
        this.lastPosState = now;
        try { navigator.mediaSession.setPositionState({ duration: audio.duration, playbackRate: audio.playbackRate || 1, position: Math.min(audio.currentTime, audio.duration) }); } catch (e) { /* ignore */ }
      }
    },
    neighbour(dir, mode) {
      if (!this.piece) return null;
      if (mode === 'off') return null;
      if (mode === 'pair') {
        const g = groupOf(this.piece); const list = g.play.includes(this.piece.id) ? g.play : g.pieces;
        const i = list.indexOf(this.piece.id); return list[i + dir] ? P(list[i + dir]) : null;
      }
      const list = CAT.cycle; const i = list.indexOf(this.piece.id);
      if (i >= 0) return list[i + dir] ? P(list[i + dir]) : null;
      const j = ORDER.indexOf(this.piece.id); return ORDER[j + dir] ? P(ORDER[j + dir]) : null;
    },
    async skip(dir, autoplay) {
      const nx = this.neighbour(dir, 'cycle');
      if (!nx) return;
      const follow = View.pieceId === this.piece.id;
      const want = this.source ? this.source.key : undefined;
      await this.load(nx, 'current', { sourceKey: want, autoplay: autoplay == null ? this.playing : autoplay, posSec: 0 });
      if (follow) navigate(hrefOf(nx), true);
    },
    async ended() {
      if (this.loop && this.loop.b >= this.timing.end - 0.05) { this.seekQ(this.loop.a); this.lastQ = this.loop.a; this.play(); return; }
      this.playing = false;
      if (this.piece) store.del(`pos:${this.piece.id}:${this.version}`);
      const nx = this.version === 'current' ? this.neighbour(1, this.queue) : null;
      if (!nx) { this.afterStateChange(); return; }
      const follow = View.pieceId === this.piece.id;
      await this.load(nx, 'current', { sourceKey: this.source ? this.source.key : undefined, autoplay: true, posSec: 0 });
      if (follow) navigate(hrefOf(nx), true);
    },
  };

  // A static server without HTTP Range support (python3 -m http.server) makes MP3s unseekable:
  // then fetch the whole file once and play it from a Blob, which is always seekable.
  const blobs = new Map();
  const isSeekable = () => {
    const sk = audio.seekable;
    return (audio.getAttribute('src') || '').startsWith('blob:') || (sk.length > 0 && sk.end(sk.length - 1) >= Math.min(5, (audio.duration || 10) - 1));
  };
  async function makeSeekable() {
    const src = audio.getAttribute('src') || '';
    if (!src || isSeekable()) return;
    const token = Player.token, entry = Player.source && Player.source.entry;
    try {
      if (!blobs.has(src)) {
        const r = await fetch(src); if (!r.ok) return;
        blobs.set(src, URL.createObjectURL(await r.blob()));
        if (blobs.size > 6) { const [k, u] = blobs.entries().next().value; URL.revokeObjectURL(u); blobs.delete(k); }
      }
      if (token !== Player.token || !Player.source || Player.source.entry !== entry) return;
      const was = !audio.paused, at = Player.pendingSeek != null ? Player.pendingSeek : audio.currentTime;
      Player.pendingSeek = at; Player.swapping = true;
      audio.src = blobs.get(src);
      if (was) Player.play();
    } catch (e) { /* keep the unseekable stream */ }
  }
  audio.addEventListener('loadedmetadata', () => {
    Player.swapping = false;
    const want = Player.pendingSeek, seekable = isSeekable();
    if (want != null) { try { audio.currentTime = Math.min(want, Math.max(0, audio.duration - 0.05)); } catch (e) { /* ignore */ } }
    Player.pendingSeek = seekable ? null : want;     // kept for the Blob below
    if (!seekable) makeSeekable();
    emit(); kick();
  });
  audio.addEventListener('play', () => { Player.playing = true; Player.error = null; Player.afterStateChange(); });
  audio.addEventListener('pause', () => { if (Player.source && Player.source.type === 'audio' && !Player.swapping) { Player.playing = false; Player.save(true); Player.afterStateChange(); } });
  audio.addEventListener('ended', () => Player.ended());
  audio.addEventListener('seeked', () => kick());
  audio.addEventListener('timeupdate', () => { if (!Player.playing) kick(); });
  audio.addEventListener('error', () => { if (audio.getAttribute('src')) { Player.error = 'This recording could not be loaded.'; Player.playing = false; emit(); } });
  window.addEventListener('pagehide', () => Player.save(true));
  // Animation frames stop in a hidden tab, but a loop must still come round.
  setInterval(() => { if (document.hidden) Player.checkLoop(); }, 100);

  function pauseVideos() { $$('video').forEach(v => { if (!v.paused) v.pause(); }); }

  // Media Session: lock-screen title and controls on phones.
  function setMediaMetadata() {
    if (!('mediaSession' in navigator) || !Player.piece) return;
    const p = Player.piece, g = groupOf(p);
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: pieceLabel(p) + (Player.version === 'earlier' ? ' (earlier version)' : ''),
        artist: 'The Well-Tempered clAIvier',
        album: groupLabel(g) + (Player.source ? ' · ' + Player.source.label : ''),
      });
    } catch (e) { /* unsupported */ }
  }
  if ('mediaSession' in navigator) {
    const set = (a, f) => { try { navigator.mediaSession.setActionHandler(a, f); } catch (e) { /* unsupported action */ } };
    set('play', () => Player.play());
    set('pause', () => Player.pause());
    set('stop', () => Player.pause());
    set('previoustrack', () => Player.skip(-1));
    set('nexttrack', () => Player.skip(1));
    set('seekbackward', d => Player.seekBy(-((d && d.seekOffset) || 10)));
    set('seekforward', d => Player.seekBy((d && d.seekOffset) || 10));
    set('seekto', d => { if (d && d.seekTime != null) Player.seekTimeline(d.seekTime); });
  }

  // State fan-out and the animation loop.
  const listeners = new Set();
  const emit = () => listeners.forEach(f => { try { f(); } catch (e) { console.warn(e); } });
  let rafOn = false;
  const kick = () => { if (!rafOn) { rafOn = true; requestAnimationFrame(loop); } };
  function loop() {
    rafOn = false;
    if (View.frame) View.frame();
    Mini.frame();
    Player.tick();
    if (Player.playing) kick();
  }

  // ------------------------------------------------------------------------------------------
  // Score view: the engraved strip (tiles + time_to_x), the piano roll, or the Theatre
  // ------------------------------------------------------------------------------------------
  // Theatre (app/theatre.js, from the Ink & Air edition by OpenAI Codex): which of its scenes each
  // movement gets.  Pairs are their number; the appendix and the Moebius extra are 25-28.
  const STAGE_NO = { 'table-canon': 25, 'tempo-canon': 26, 'contrapunctus-permutationum': 27, 'mobius': 28 };
  const STAGE_ROMAN = { 25: 'A', 26: 'B', 27: 'C', 28: '∞' };
  function stageOf(p) {
    const g = groupOf(p), no = g.kind === 'pair' ? g.num : STAGE_NO[p.id];
    if (!no) return null;
    return { no, pre: p.slug.startsWith('prelude'), roman: STAGE_ROMAN[no] || g.roman, key: g.kind === 'pair' ? g.key : (p.key || ''), title: p.sub || p.short };
  }
  // The Theatre's view of a movement: every note as [on, off, pitch, velocity, voice, quarter,
  // duration, subject, cents], with seconds from `secOf` (the tempo map, or an MP3's rubato clock).
  function theatrePart(score, timing, stage, secOf) {
    const subjQ = score.subj ? score.subj.reduce((a, x) => a + x[1], 0) : 8;
    const ents = score.voices.map((_, i) => score.entries.filter(en => en[0] === i).map(en => en[1]));
    const gates = new Map((score.gt || []).map(([d, g]) => [d, g]));
    const e = [];
    score.voices.forEach((v, i) => v.e.forEach(x => {
      const [t, d, p, vel] = x, gate = x.length > 4 && x[4] != null ? x[4] : (gates.get(d) || 0.97);
      const sub = ents[i].some(t0 => t >= t0 - 1e-6 && t < t0 + subjQ) ? 1 : 0;
      e.push([secOf(t), secOf(t + Math.max(1 / 32, d * gate)), p, vel, i, t, d, sub, x.length > 5 ? x[5] : 0]);
    }));
    e.sort((a, b) => a[0] - b[0] || a[4] - b[4]);
    const b = [];
    for (let k = 0; k <= Math.ceil(timing.end * 2) + 4; k++) b.push(secOf(k / 2));
    return Object.assign({ ed: 'ink', bar: timing.barQ, end: timing.end, duration: secOf(timing.end), b, e,
      voices: score.voices.map(v => v.n || v.a || '') }, stage);
  }

  class ScoreView {
    constructor(host, { score, timing, strip, stage, onSeek, onTap, perf, solo }) {
      this.host = host; this.score = score; this.timing = timing; this.strip = strip; this.onSeek = onSeek;
      this.stage = stage; this.onTap = onTap; this.perf = perf; this.solo = solo || (() => -1);
      this.mode = store.get('scoremode', strip ? 'strip' : 'roll');
      if (this.mode === 'strip' && !strip) this.mode = 'roll';
      if (this.mode === 'theatre' && !stage) this.mode = strip ? 'strip' : 'roll';
      this.zoomK = store.get('zoom', 1);
      this.q = 0; this.tx = 0; this.drag = null; this.tiles = new Map(); this.loop = null;
      host.innerHTML = `
        <div class="score-tools">
          <div class="seg" role="group" aria-label="Score display">
            <button type="button" data-mode="strip" ${strip ? '' : 'disabled title="No engraved strip for this piece"'}>Score</button>
            <button type="button" data-mode="roll">Piano roll</button>
            ${stage ? '<button type="button" data-mode="theatre" title="Moving pictures drawn by the voices (from the Ink &amp; Air edition by OpenAI Codex)">Theatre</button>' : ''}
          </div>
          <span class="score-hint">Drag or tap to move</span>
          <div class="seg zoom" role="group" aria-label="Zoom">
            <button type="button" data-zoom="-1" aria-label="Zoom out">−</button>
            <button type="button" data-zoom="1" aria-label="Zoom in">+</button>
          </div>
        </div>
        <div class="score-frame">
          <div class="score-scroll" tabindex="0" role="img" aria-label="Score following the music. Drag sideways or tap to move through the piece.">
            <div class="strip-track"></div>
            <canvas class="roll"></canvas>
            <div class="loop-band" hidden></div>
          </div>
          <canvas class="theatre" hidden role="img" aria-label="Theatre: a moving picture drawn by the voices. Tap to play or pause."></canvas>
          <div class="playhead" aria-hidden="true"></div>
        </div>
        <p class="theatre-credit small muted" hidden>Theatre: musical pictures from the Ink &amp; Air edition by OpenAI Codex, drawn live from the notes.</p>`;
      this.frame = $('.score-frame', host); this.scroll = $('.score-scroll', host);
      this.track = $('.strip-track', host); this.canvas = $('.roll', host); this.band = $('.loop-band', host);
      this.tcanvas = $('canvas.theatre', host);
      $$('[data-mode]', host).forEach(b => b.addEventListener('click', () => this.setMode(b.dataset.mode)));
      $$('[data-zoom]', host).forEach(b => b.addEventListener('click', () => this.zoom(+b.dataset.zoom)));
      this.bindPointer();
      this.onResize = () => this.layout();
      window.addEventListener('resize', this.onResize);
      this.layout();
    }
    destroy() { window.removeEventListener('resize', this.onResize); this.dead = true; }
    setMode(m) {
      if (m === 'theatre' && !this.stage) return;
      if (m === 'strip' && !this.strip) return;
      this.mode = m; store.set('scoremode', m); this.layout();
    }
    cycleMode() {
      const modes = ['strip', 'roll', 'theatre'].filter(m => (m !== 'strip' || this.strip) && (m !== 'theatre' || this.stage));
      this.setMode(modes[(modes.indexOf(this.mode) + 1) % modes.length]);
    }
    zoom(dir) { if (this.mode === 'theatre') return; this.zoomK = clamp(this.zoomK * (dir > 0 ? 1.25 : 0.8), 0.2, 4); store.set('zoom', this.zoomK); this.layout(); }
    layout() {
      const theatre = this.mode === 'theatre';
      const strip = this.mode === 'strip' && this.strip;
      $$('[data-mode]', this.host).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === this.mode)));
      $$('[data-zoom]', this.host).forEach(b => { b.disabled = theatre; });
      $('.score-hint', this.host).textContent = theatre ? 'Tap the picture to play or pause' : 'Drag or tap to move';
      $('.theatre-credit', this.host).hidden = !theatre;
      this.scroll.hidden = theatre; this.tcanvas.hidden = !theatre;
      this.head = $('.playhead', this.host); this.head.hidden = theatre;
      this.frame.classList.toggle('stage', theatre);
      this.track.hidden = !strip; this.canvas.hidden = !!strip;
      const W = this.frame.clientWidth || this.host.clientWidth || 320;
      this.W = W; this.playX = Math.round(Math.min(W * 0.3, 260));
      if (theatre) {   // 16:9, at most about 60 % of the window's height
        const d = Math.min(window.devicePixelRatio || 1, 2), Wt = Math.min(W, Math.round(Math.max(320, window.innerHeight * 0.6) * 16 / 9)), H = Math.round(Wt * 9 / 16);
        this.tcanvas.width = Math.round(Wt * d); this.tcanvas.height = Math.round(H * d);
        this.tcanvas.style.width = Wt + 'px'; this.tcanvas.style.height = H + 'px';
        this.lastDraw = null;
        if (typeof Theatre === 'undefined') {
          if (!this.loadingStage) {
            this.loadingStage = true;
            loadScript('theatre.js').then(() => { this.loadingStage = false; if (!this.dead) { this.lastDraw = null; this.render(); } })
              .catch(() => { this.loadingStage = false; if (!this.dead) this.setMode(this.strip ? 'strip' : 'roll'); });
          }
          const g = this.tcanvas.getContext('2d'); g.fillStyle = '#080f1f'; g.fillRect(0, 0, this.tcanvas.width, this.tcanvas.height);
        }
        this.render(); return;
      }
      const maxH = clamp(Math.round(window.innerHeight * 0.48), 200, 560);
      if (strip) {
        const S = this.strip;
        const fit = maxH / S.h;
        this.s = clamp(Math.min(0.9, Math.max(fit, 0.5)) * this.zoomK, Math.min(fit, 0.5) * 0.6, 1.6);
        this.scroll.style.height = Math.min(Math.ceil(S.h * this.s), maxH) + 'px';
        this.track.style.width = (S.w * this.s) + 'px'; this.track.style.height = (S.h * this.s) + 'px';
        this.tiles.forEach(img => img.remove()); this.tiles.clear();
        $$('.entry-label', this.track).forEach(el => el.remove());
        if (this.s >= 0.3) {
          const frag = document.createDocumentFragment();
          for (const [v, t, label, x, y] of S.entries) {
            const el = document.createElement('span'); el.className = 'entry-label'; el.textContent = label;
            el.style.left = (x * this.s) + 'px'; el.style.top = Math.max(0, y * this.s - 15) + 'px';
            frag.appendChild(el);
          }
          this.track.appendChild(frag);
        }
        const t2x = S.t2x; this.xs = t2x.map(p => p[1]); this.ts = t2x.map(p => p[0]);
        this.trackW = S.w * this.s;
        // Keep the playhead where the first note is, so the clefs show at the start.
        this.playX = Math.round(clamp(this.xs[0] * this.s + 4, W * 0.25, Math.max(W * 0.25, Math.min(W * 0.6, 320))));
      } else {
        this.rollH = clamp(Math.round(maxH * 0.6), 200, 320);
        this.scroll.style.height = this.rollH + 'px';
        const span = Math.max(this.timing.barQ * 4, Math.min(this.timing.barQ * 8, 24)) / this.zoomK;
        this.pxq = W / span;
        const all = this.score.voices.flatMap(v => v.e.map(e => e[2]));
        this.lo = Math.min(...all) - 2; this.hi = Math.max(...all) + 2;
        this.trackW = (this.timing.end + 2) * this.pxq;
      }
      this.lastTx = null; this.lastHx = null; this.render();
    }
    // score quarters <-> track x (CSS px)
    qToX(q) {
      if (this.mode !== 'strip' || !this.strip) return q * this.pxq;
      const ts = this.ts, xs = this.xs;
      if (q <= ts[0]) return xs[0] * this.s;
      if (q >= ts[ts.length - 1]) return xs[xs.length - 1] * this.s;
      let lo = 0, hi = ts.length - 1;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ts[m] <= q) lo = m; else hi = m; }
      return (xs[lo] + (xs[hi] - xs[lo]) * (q - ts[lo]) / (ts[hi] - ts[lo])) * this.s;
    }
    xToQ(x) {
      if (this.mode !== 'strip' || !this.strip) return clamp(x / this.pxq, 0, this.timing.end);
      const ts = this.ts, xs = this.xs; x /= this.s;
      if (x <= xs[0]) return ts[0];
      if (x >= xs[xs.length - 1]) return ts[ts.length - 1];
      let lo = 0, hi = xs.length - 1;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (xs[m] <= x) lo = m; else hi = m; }
      return ts[lo] + (ts[hi] - ts[lo]) * (x - xs[lo]) / (xs[hi] - xs[lo]);
    }
    update(q, playing, loop) {
      const lk = loop ? loop.a + ':' + loop.b : '';
      if (lk !== this.loopKey) { this.loopKey = lk; this.loop = loop; this.lastTx = null; }
      this.q = q; this.playing = playing; if (!this.drag || !this.drag.moved) this.render();
      this.frame.dataset.q = q.toFixed(3);   // the quarter shown (read by the tests)
    }
    minTx() { return Math.min(0, this.W - this.trackW); }
    render() {
      if (this.mode === 'theatre') { this.drawTheatre(); return; }
      const dragging = this.drag && this.drag.moved;
      const X = this.qToX(this.q);
      const tx = dragging ? this.drag.tx : clamp(this.playX - X, this.minTx(), 0);
      const hx = dragging ? this.drag.hx : X + tx;
      if (hx !== this.lastHx) { this.head.style.transform = `translateX(${hx.toFixed(1)}px)`; this.lastHx = hx; }
      if (this.mode === 'strip' && this.strip) {
        if (this.lastTx !== null && Math.abs(tx - this.lastTx) < 0.2) return;
        this.lastTx = tx; this.tx = tx;
        this.track.style.transform = `translate3d(${tx.toFixed(1)}px,0,0)`;
        this.ensureTiles(tx);
      } else { this.tx = tx; this.drawRoll(tx); }
      this.placeBand(tx);
    }
    placeBand(tx) {   // the loop, shaded over the strip or the roll
      const L = this.loop;
      if (!L) { this.band.hidden = true; return; }
      const xa = this.qToX(L.a) + tx, xb = this.qToX(L.b) + tx;
      this.band.hidden = xb < 0 || xa > this.W;
      this.band.style.transform = `translateX(${xa.toFixed(1)}px)`; this.band.style.width = Math.max(2, xb - xa).toFixed(1) + 'px';
    }
    drawTheatre() {
      if (typeof Theatre === 'undefined' || !this.stage) return;
      const P = this.perf();
      if (!this.part || this.partId !== P.id) { this.part = theatrePart(this.score, this.timing, this.stage, P.secOf); this.partId = P.id; this.lastDraw = null; }
      const t = P.secOf(this.q), solo = this.solo(), now = performance.now();
      const key = t.toFixed(3) + '|' + solo + '|' + this.tcanvas.width;
      if (key === this.lastDraw) return;
      if (this.playing && this.drawnAt && now - this.drawnAt < 30) { kick(); return; }   // about 30 pictures a second
      this.lastDraw = key; this.drawnAt = now;
      Theatre.draw(this.tcanvas.getContext('2d'), this.tcanvas.width, this.tcanvas.height, this.part, t, 'Theatre', solo, 1);
      this.tcanvas.dataset.t = t.toFixed(3);   // the performance second drawn (read by the tests)
    }
    ensureTiles(tx) {
      const S = this.strip, s = this.s, a = -tx - this.W, b = -tx + 2 * this.W;
      const keep = new Set();
      for (const [x, w, src] of S.tiles) {
        if ((x + w) * s < a || x * s > b) continue;
        keep.add(src);
        if (!this.tiles.has(src)) {
          const img = new Image(); img.decoding = 'async'; img.alt = ''; img.draggable = false; img.className = 'tile';
          img.style.left = (x * s) + 'px'; img.style.width = (w * s) + 'px'; img.style.height = (S.h * s) + 'px';
          img.src = src; this.track.appendChild(img); this.tiles.set(src, img);
        }
      }
      this.tiles.forEach((img, src) => { if (!keep.has(src)) { img.remove(); this.tiles.delete(src); } });
    }
    drawRoll(tx) {
      const c = this.canvas, d = window.devicePixelRatio || 1, W = this.W, H = this.rollH;
      if (c.width !== Math.round(W * d) || c.height !== Math.round(H * d)) { c.width = Math.round(W * d); c.height = Math.round(H * d); c.style.width = W + 'px'; c.style.height = H + 'px'; }
      const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
      const T = this.timing, t0 = Math.max(0, -tx / this.pxq), t1 = (-tx + W) / this.pxq;
      const x = t => t * this.pxq + tx, lo = this.lo, hi = this.hi;
      const y = p => H - 8 - (p - lo) / (hi - lo) * (H - 16), nh = Math.max(2.5, (H - 16) / (hi - lo) * 0.9);
      g.font = '10px ' + css('--f-mono'); g.fillStyle = css('--muted'); g.strokeStyle = css('--rule'); g.lineWidth = 1;
      for (let b = Math.floor(t0 / T.barQ); b * T.barQ <= t1; b++) { const bx = x(b * T.barQ); g.beginPath(); g.moveTo(bx, 0); g.lineTo(bx, H); g.stroke(); if (bx > 2) g.fillText(String(b + 1), bx + 3, 11); }
      const synth = Player.source && Player.source.type === 'synth' && Synth.score === this.score;
      const now = this.q;
      this.score.voices.forEach((v, i) => {
        const on = !synth || Synth.audible(i);
        g.fillStyle = css('--v' + (1 + i % 9));
        for (const e of v.e) {
          if (e[0] > t1) break; if (e[0] + e[1] < t0) continue;
          const xa = x(e[0]), xb = x(e[0] + e[1]); const lit = this.playing && e[0] <= now && now < e[0] + e[1];
          g.globalAlpha = on ? (lit ? 1 : 0.72) : 0.15;
          g.fillRect(xa, y(e[2]) - nh / 2, Math.max(1.5, xb - xa - 1), lit ? nh + 1.5 : nh);
        }
        g.globalAlpha = 1;
      });
      g.fillStyle = css('--entry'); g.strokeStyle = css('--entry');
      for (const en of this.score.entries) {
        if (en[1] < t0 - 4 || en[1] > t1) continue;
        const ex = x(en[1]); g.globalAlpha = 0.9; g.beginPath(); g.moveTo(ex, 14); g.lineTo(ex, H); g.setLineDash([2, 3]); g.stroke(); g.setLineDash([]);
        const v = this.score.voices[en[0]]; g.fillText((v ? v.a + ' ' : '') + en[2], ex + 3, 24); g.globalAlpha = 1;
      }
    }
    bindPointer() {
      const f = this.frame;
      f.addEventListener('pointerdown', e => {
        if (e.button !== 0 || e.target.closest('button')) return;
        if (this.mode === 'theatre') { this.tap = { x: e.clientX, y: e.clientY, id: e.pointerId }; return; }
        this.drag = { x0: e.clientX, y0: e.clientY, tx0: this.tx, hx: this.lastHx || 0, moved: false, id: e.pointerId };
      });
      f.addEventListener('pointermove', e => {
        const d = this.drag; if (!d || d.id !== e.pointerId) return;
        const dx = e.clientX - d.x0;
        if (!d.moved && Math.abs(dx) > 6 && Math.abs(dx) > Math.abs(e.clientY - d.y0)) { d.moved = true; try { f.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ } f.classList.add('dragging'); }
        if (d.moved) { d.tx = clamp(d.tx0 + dx, this.minTx(), 0); this.lastTx = null; this.render(); }
      });
      const finish = (e, cancel) => {
        const tp = this.tap; this.tap = null;
        if (tp && tp.id === e.pointerId && !cancel && Math.hypot(e.clientX - tp.x, e.clientY - tp.y) < 10 && this.onTap) { this.onTap(); return; }
        const d = this.drag; if (!d || d.id !== e.pointerId) return;
        this.drag = null; f.classList.remove('dragging');
        if (cancel) { this.lastTx = null; this.render(); return; }
        let q;
        if (d.moved) q = this.xToQ(d.hx - d.tx);
        else { const r = this.scroll.getBoundingClientRect(); q = this.xToQ(e.clientX - r.left - this.tx); }
        this.lastTx = null;
        this.onSeek(clamp(q, 0, this.timing.end));
      };
      f.addEventListener('pointerup', e => finish(e, false));
      f.addEventListener('pointercancel', e => finish(e, true));
    }
  }

  // ------------------------------------------------------------------------------------------
  // Markdown (enough for the notes and the guide: headings, lists, tables, code, emphasis, links)
  // ------------------------------------------------------------------------------------------
  function resolveLink(u, baseDir) {
    if (/^(https?:|mailto:)/.test(u)) return u;
    if (u.startsWith('#')) return null;
    const parts = (baseDir ? baseDir + '/' + u : u).split('/'); const out = [];
    for (const p of parts) { if (p === '..') out.pop(); else if (p && p !== '.') out.push(p); }
    return CAT.repo + '/blob/main/' + out.join('/');
  }
  function mdInline(s, baseDir) {
    const codes = [];
    let x = esc(s).replace(/`([^`]+)`/g, (m, c) => { codes.push(c); return `\u0000${codes.length - 1}\u0000`; });
    x = x.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => {
      const href = resolveLink(u.replace(/&amp;/g, '&'), baseDir);
      return href ? `<a href="${esc(href)}" target="_blank" rel="noopener">${t}</a>` : t;
    });
    x = x.replace(/\*\*([^*]+?)\*\*/g, '<strong>$1</strong>');
    x = x.replace(/(^|[^\w*])\*(?!\s)([^*]+?)\*(?!\w)/g, '$1<em>$2</em>');
    x = x.replace(/(^|[^\w])_(?!\s)([^_]+?)_(?!\w)/g, '$1<em>$2</em>');
    return x.replace(/\u0000(\d+)\u0000/g, (m, k) => `<code>${codes[+k]}</code>`);
  }
  function md(text, baseDir) {
    const L = text.replace(/\r/g, '').split('\n'); const out = []; let i = 0;
    const isTableSep = s => /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(s);
    const cells = s => s.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());
    while (i < L.length) {
      const line = L[i];
      if (!line.trim()) { i++; continue; }
      let m;
      if (/^```/.test(line)) { const buf = []; i++; while (i < L.length && !/^```/.test(L[i])) buf.push(L[i++]); i++; out.push(`<pre><code>${esc(buf.join('\n'))}</code></pre>`); continue; }
      if ((m = line.match(/^(#{1,6})\s+(.*)$/))) { const n = Math.min(6, m[1].length + 1); const id = m[2].toLowerCase().replace(/[^\w]+/g, '-').replace(/^-|-$/g, ''); out.push(`<h${n} id="md-${id}">${mdInline(m[2], baseDir)}</h${n}>`); i++; continue; }
      if (/^\s*(---|\*\*\*)\s*$/.test(line)) { out.push('<hr>'); i++; continue; }
      if (/^\s*\|/.test(line) && i + 1 < L.length && isTableSep(L[i + 1])) {
        const head = cells(line); i += 2; const rows = [];
        while (i < L.length && /^\s*\|/.test(L[i])) rows.push(cells(L[i++]));
        out.push('<div class="table-wrap"><table><thead><tr>' + head.map(c => `<th>${mdInline(c, baseDir)}</th>`).join('') + '</tr></thead><tbody>' +
          rows.map(r => '<tr>' + r.map(c => `<td>${mdInline(c, baseDir)}</td>`).join('') + '</tr>').join('') + '</tbody></table></div>');
        continue;
      }
      if (/^\s*>/.test(line)) { const buf = []; while (i < L.length && /^\s*>/.test(L[i])) buf.push(L[i++].replace(/^\s*>\s?/, '')); out.push(`<blockquote>${md(buf.join('\n'), baseDir)}</blockquote>`); continue; }
      if (/^\s*([-*+]|\d+\.)\s+/.test(line)) {
        // a list, possibly nested by indentation
        const items = [];
        while (i < L.length && (L[i].trim() === '' ? (i + 1 < L.length && /^\s*([-*+]|\d+\.)\s+/.test(L[i + 1])) : true)) {
          const l = L[i];
          if (!l.trim()) { i++; continue; }
          const mm = l.match(/^(\s*)([-*+]|\d+\.)\s+(.*)$/);
          if (mm) items.push({ ind: mm[1].length, ord: /\d/.test(mm[2]), text: mm[3] });
          else if (/^\s+\S/.test(l) && items.length) items[items.length - 1].text += ' ' + l.trim();
          else break;
          i++;
        }
        let html = ''; const stack = [];
        for (const it of items) {
          while (stack.length && it.ind < stack[stack.length - 1].ind) { html += `</li></${stack.pop().tag}>`; }
          if (!stack.length || it.ind > stack[stack.length - 1].ind) { const tag = it.ord ? 'ol' : 'ul'; stack.push({ ind: it.ind, tag }); html += `<${tag}><li>`; }
          else html += '</li><li>';
          html += mdInline(it.text, baseDir);
        }
        while (stack.length) html += `</li></${stack.pop().tag}>`;
        out.push(html); continue;
      }
      const buf = [];
      while (i < L.length && L[i].trim() && !/^(#{1,6}\s|```|\s*\||\s*>|\s*([-*+]|\d+\.)\s+)/.test(L[i])) buf.push(L[i++].trim());
      if (!buf.length) { buf.push(L[i++].trim()); }
      out.push(`<p>${mdInline(buf.join(' '), baseDir)}</p>`);
    }
    return out.join('\n');
  }
  const dirOf = mediaPath => mediaPath.replace(/^media\//, '').split('/').slice(0, -1).join('/');

  // ------------------------------------------------------------------------------------------
  // Views
  // ------------------------------------------------------------------------------------------
  const main = document.getElementById('main');
  const View = { name: null, pieceId: null, frame: null, destroy: null };
  function setView(name, html) {
    if (View.destroy) View.destroy();
    View.name = name; View.pieceId = null; View.frame = null; View.destroy = null;
    View.cycleMode = null; View.loopBars = null; View.loopEdge = null;
    main.innerHTML = html;
  }

  function navigate(hash, replace) {
    if (location.hash === hash) return;
    if (replace) { history.replaceState(null, '', hash); route(); } else location.hash = hash;
  }

  function parseHash() {
    const raw = location.hash.replace(/^#\/?/, '');
    const [path, qs] = raw.split('?');
    const params = new URLSearchParams(qs || '');
    return { path: path.replace(/\/$/, ''), params };
  }

  let lastPath = null, routed = 0;
  function route() {
    const { path, params } = parseHash();
    const scroll = lastPath !== path; lastPath = path; routed++;
    if (!path) renderHome();
    else if (path === 'guide' || path.startsWith('guide/')) renderGuide(path.split('/')[1]);
    else if (ROUTES[path]) renderPiece(P(ROUTES[path]), params.get('v') === 'earlier' ? 'earlier' : 'current', params);
    else renderNotFound(path);
    Mini.update();
    if (scroll) { window.scrollTo(0, 0); const h1 = $('h1', main); if (h1 && routed > 1) h1.focus({ preventScroll: true }); }
  }

  // ---------- home ----------
  function pairCard(g) {
    const ids = g.play; const pre = ids.map(P).find(p => p.slug === 'prelude'); const fug = ids.map(P).find(p => p.slug === 'fugue');
    return `<article class="card pair-card${g.recomposed ? ' recomposed' : ''}">
      <h3><a class="card-link" href="#/${g.route}"><span class="roman">${g.roman}</span> <span class="key">${esc(g.key)}</span></a></h3>
      <button type="button" class="icon-btn card-play" data-play-group="${g.id}" aria-label="Play Pair ${g.roman}, ${esc(g.key)}: prelude then fugue">${ICON.play}</button>
      <p class="meta"><span>Fugue à ${g.voices}</span><span>${fmt(g.duration)}</span>${g.recomposed ? '<span class="badge" title="Recomposed in October 2026; the earlier version is on the fugue’s page">recomposed</span>' : ''}</p>
      <p class="concept">${mdInline(g.concept || (fug ? fug.sub : ''), '')}</p>
      <div class="card-actions">
        ${pre ? `<a href="${hrefOf(pre)}">${esc(pre.sub || 'Prelude')}</a>` : ''}${fug ? `<a href="${hrefOf(fug)}">${esc(fug.sub || 'Fugue')}</a>` : ''}
      </div>
    </article>`;
  }
  function pieceCard(p) {
    return `<article class="card piece-card">
      <h3><a class="card-link" href="${hrefOf(p)}">${esc(p.short)}</a></h3>
      <p class="meta"><span>${p.voices} voices</span><span>${fmt(p.duration)}</span></p>
      <button type="button" class="icon-btn card-play" data-play-piece="${p.id}" aria-label="Play ${esc(p.short)}">${ICON.play}</button>
      <p class="concept">${esc(p.sub || p.concept || '')}${p.sub && p.concept ? ': ' + esc(p.concept) : ''}</p>
    </article>`;
  }
  function renderHome() {
    document.title = 'The Well-Tempered clAIvier';
    const pairs = CAT.groups.filter(g => g.kind === 'pair');
    const others = CAT.groups.filter(g => g.kind !== 'pair');
    const total = CAT.cycle.reduce((s, id) => s + P(id).duration, 0);
    setView('home', `
      <section class="hero">
        <p class="eyebrow">24 preludes and fugues · the key order of Bach’s Book I</p>
        <h1 tabindex="-1">The Well-Tempered <em>clAIvier</em></h1>
        <p class="lede">An AI-composed cycle of 24 preludes and fugues in Bach’s key order, C major to B minor, that tries to push his ethos further rather than away: learned counterpoint, allusion and the key cycle, with computation used to search, verify, tune and render. Every note is written by hand in its source file. Each movement here has piano renders in a historical temperament and in equal temperament, many fugues have binaural renders for headphones, and a live synth plays any movement in any tuning, while the engraved score scrolls along with whatever you hear.</p>
        <p class="lede small">Nobody involved in writing it could listen to it. Your ears are the first real test.</p>
        <div class="hero-actions">
          <button type="button" class="btn primary" data-play-cycle>${ICON.play}<span>Play the whole cycle</span></button>
          <a class="btn" href="#/guide">Listening guide</a>
          <span class="muted">${CAT.cycle.length} movements · about ${Math.round(total / 60)} min</span>
        </div>
      </section>
      ${CAT.picks.length ? `<section class="picks" aria-labelledby="picks-h">
        <h2 id="picks-h">If you have half an hour</h2>
        <ol>${CAT.picks.map((k, i) => { const id = ROUTES[k.route]; return `<li>
          <button type="button" class="icon-btn small" data-pick="${i}" aria-label="Play ${esc(k.label)}">${ICON.play}</button>
          <div><a href="#/${k.route}"><strong>${esc(k.label)}</strong></a> ${mdInline(k.text, '')}</div></li>`; }).join('')}</ol>
        <p class="muted small">From the <a href="#/guide/half-hour">listening guide</a>: the pieces whose idea should be audible on a first hearing.</p>
      </section>` : ''}
      <section aria-labelledby="pairs-h">
        <div class="section-head"><h2 id="pairs-h">The 24 pairs</h2><span class="muted small">prelude and fugue in each key</span></div>
        <div class="cards">${pairs.map(pairCard).join('')}</div>
      </section>
      ${others.map(g => `<section aria-labelledby="g-${g.id}">
        <div class="section-head"><h2 id="g-${g.id}">${esc(g.title)}</h2><span class="muted small">${esc(g.sub || '')}</span></div>
        <div class="cards">${g.pieces.map(id => pieceCard(P(id))).join('')}</div>
      </section>`).join('')}
      <footer class="site-foot">
        <p>Renders are synthesised from the written scores (piano: FluidR3 GM soundfont; binaural: voices placed around the listener). Scores, MIDI and MusicXML can be downloaded on each piece’s page. Source: <a href="${esc(CAT.repo)}" target="_blank" rel="noopener">${esc(CAT.repo.replace('https://', ''))}</a>.</p>
        <p>The Möbius strip on the Möbius extra’s page, the Theatre pictures beside the score and piano roll, and the listening tools (Listen for, loops with saved passages, Find a tune, voice levels and WAV export from the live synth) come from the Ink &amp; Air edition by OpenAI Codex, adapted for this app.</p>
        <p class="small">Keys: <kbd>Space</kbd> play/pause · <kbd>←</kbd>/<kbd>→</kbd> 5 s · <kbd>J</kbd>/<kbd>L</kbd> 10 s · <kbd>N</kbd>/<kbd>P</kbd> next/previous piece · <kbd>V</kbd> score, piano roll or Theatre · <kbd>R</kbd> loop four bars · <kbd>[</kbd>/<kbd>]</kbd> loop start/end. Built ${esc(CAT.built)}.</p>
      </footer>`);
    main.querySelector('[data-play-cycle]').addEventListener('click', () => { Player.queue = 'cycle'; startPiece(P(CAT.cycle[0]), { posSec: 0 }); });
    $$('[data-play-group]', main).forEach(b => b.addEventListener('click', () => {
      const g = CAT.groups.find(x => x.id === b.dataset.playGroup); if (Player.queue === 'off') Player.queue = 'pair';
      startPiece(P(g.play[0]), { posSec: 0 });
    }));
    $$('[data-play-piece]', main).forEach(b => b.addEventListener('click', () => startPiece(P(b.dataset.playPiece), {})));
    $$('[data-pick]', main).forEach(b => b.addEventListener('click', () => {
      const k = CAT.picks[+b.dataset.pick]; const p = P(ROUTES[k.route]);
      if (k.queue === 'pair' && Player.queue === 'off') Player.queue = 'pair';
      startPiece(p, { posSec: k.queue === 'pair' ? 0 : undefined });
    }));
  }
  function startPiece(p, opts) {
    Player.load(p, 'current', Object.assign({ autoplay: true }, opts)).then(() => kick());
    navigate(hrefOf(p));
  }

  // ---------- guide ----------
  function renderGuide(section) {
    document.title = 'Listening guide · The Well-Tempered clAIvier';
    setView('guide', `<nav class="crumbs"><a href="#/">All pieces</a></nav><article class="md guide"><p class="muted">Loading the listening guide…</p></article>`);
    loadText(CAT.guide).then(text => {
      if (View.name !== 'guide') return;
      const art = $('.guide', main);
      art.innerHTML = md(text, dirOf(CAT.guide));
      const h1 = $('h2', art); if (h1) { const n = document.createElement('h1'); n.innerHTML = h1.innerHTML; n.tabIndex = -1; h1.replaceWith(n); }
      $$('h3', art).forEach(x => { if (/half an hour/i.test(x.textContent)) x.id = 'half-hour'; });
      // Link the pieces the guide names to their pages.
      $$('strong', art).forEach(s => { const m = s.textContent.match(/^(Pair|Fugue|Prelude) ([IVXL]+)$/); if (m) { const r = linkFor(m[1], m[2]); if (r) s.innerHTML = `<a href="#/${r}">${esc(s.textContent)}</a>`; } });
      $$('tbody tr', art).forEach(tr => { const td = tr.cells[0]; const m = td && td.textContent.match(/^([IVXL]+)\s/); if (m) { const r = linkFor('Pair', m[1]); if (r) td.innerHTML = `<a href="#/${r}">${td.innerHTML}</a>`; } });
      if (section === 'half-hour') { const el = $('#half-hour'); if (el) el.scrollIntoView(); }
    }).catch(() => { if (View.name === 'guide') $('.guide', main).innerHTML = '<p class="error">Could not load the listening guide.</p>'; });
  }
  function linkFor(kind, roman) {
    const g = CAT.groups.find(x => x.kind === 'pair' && x.roman === roman); if (!g) return null;
    if (kind === 'Pair') return g.route;
    const p = g.pieces.map(P).find(x => x.slug === kind.toLowerCase()); return p ? p.route : g.route;
  }

  function renderNotFound(path) {
    document.title = 'Not found · The Well-Tempered clAIvier';
    setView('404', `<section class="hero"><h1 tabindex="-1">Not found</h1><p class="lede">There is no page at <code>#/${esc(path)}</code>.</p><p><a class="btn" href="#/">All pieces</a></p></section>`);
  }

  // ---------- piece ----------
  const ICON = {
    play: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>',
    pause: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/></svg>',
    back: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12.5 7.5 7 12l5.5 4.5zM18 7.5 12.5 12l5.5 4.5z" fill="currentColor"/></svg>',
    fwd: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M11.5 7.5 17 12l-5.5 4.5zM6 7.5 11.5 12 6 16.5z" fill="currentColor"/></svg>',
    prev: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 5h2v14H6zM19 5.5v13L9 12z" fill="currentColor"/></svg>',
    next: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M16 5h2v14h-2zM5 5.5v13L15 12z" fill="currentColor"/></svg>',
    phones: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 14v-2a8 8 0 0 1 16 0v2" fill="none" stroke="currentColor" stroke-width="2"/><rect x="3" y="13" width="5" height="7" rx="1.5" fill="currentColor"/><rect x="16" y="13" width="5" height="7" rx="1.5" fill="currentColor"/></svg>',
  };

  function renderPiece(p, version, params) {
    if (version === 'earlier' && !p.earlier) version = 'current';
    const d = dataOf(p, version), g = groupOf(p);
    const earlier = version === 'earlier';
    document.title = `${pieceLabel(p)}${earlier ? ' (earlier version)' : ''} · The Well-Tempered clAIvier`;
    const siblings = g.pieces.map(P);
    const idx = ORDER.indexOf(p.id), prevP = ORDER[idx - 1] ? P(ORDER[idx - 1]) : null, nextP = ORDER[idx + 1] ? P(ORDER[idx + 1]) : null;
    const facts = [d.key, d.meter ? d.meter.join('/') : '', d.bpm ? '♩ = ' + Math.round(d.bpm) : '', d.voices + ' voices', d.bars ? d.bars + ' bars' : '', fmt(d.duration)].filter(Boolean);
    const downloads = d.downloads.concat(d.audio, p.video && !earlier ? p.video : []);
    const stage = stageOf(p), ribbonOn = !!p.ribbon && !earlier;
    setView('piece', `
      <nav class="crumbs" aria-label="Breadcrumb"><a href="#/">All pieces</a> <span aria-hidden="true">›</span> <span>${esc(groupLabel(g))}</span></nav>
      ${siblings.length > 1 ? `<nav class="tabs" aria-label="Movements">${siblings.map(s => `<a href="${hrefOf(s)}"${s.id === p.id ? ' aria-current="page"' : ''}>${esc(s.slug === 'prelude-tempered' ? 'Prelude, well-tempered' : s.group === 'pair' ? s.slug.replace(/^./, c => c.toUpperCase()) : s.short.replace(/\s*\(.*\)$/, ''))}</a>`).join('')}</nav>` : ''}
      <header class="piece-head">
        <h1 tabindex="-1">${esc(p.short)}${p.sub ? `<span class="sub">${esc(p.sub)}</span>` : ''}</h1>
        <p class="facts">${facts.map(f => `<span>${esc(f)}</span>`).join('')}${earlier ? '<span class="badge">earlier version</span>' : ''}</p>
      </header>
      ${p.earlier ? `<div class="version seg" role="group" aria-label="Version">
        <button type="button" data-version="current" aria-pressed="${!earlier}">Current · ${p.voices} voices</button>
        <button type="button" data-version="earlier" aria-pressed="${earlier}">Earlier version · ${p.earlier.voices} voices</button>
      </div>` : ''}
      <section class="player-panel" aria-label="Player">
        ${ribbonOn ? `<figure class="ribbon-host">
          <canvas class="ribbon" role="img" aria-label="The quartet engraved on a Möbius strip, turning with the music; the sounding notes light up. Drag sideways to turn it, double-tap to look closer."></canvas>
          <figcaption class="small muted"><span>The score on a Möbius strip, from the Ink &amp; Air edition by OpenAI Codex. It follows whatever plays here: the walk, the strings, the live synth or the video below. Drag to turn it, double-tap to look closer.</span> <button type="button" class="linkish" data-ribbon-reset>Reset the view</button></figcaption>
        </figure>` : ''}
        <div class="score-host"></div>
        <div class="transport">
          <button type="button" class="play-btn" aria-label="Play">${ICON.play}</button>
          <button type="button" class="icon-btn" data-skip="-1" aria-label="Previous piece">${ICON.prev}</button>
          <button type="button" class="icon-btn" data-seek="-10" aria-label="Back 10 seconds">${ICON.back}</button>
          <button type="button" class="icon-btn" data-seek="10" aria-label="Forward 10 seconds">${ICON.fwd}</button>
          <button type="button" class="icon-btn" data-skip="1" aria-label="Next piece">${ICON.next}</button>
          <div class="seekwrap"><input type="range" class="seek" min="0" max="1000" step="1" value="0" aria-label="Position in the recording"><span class="clock" aria-live="off">bar 1 · 0:00 / 0:00</span></div>
        </div>
        <div class="sources-row">
          <span class="muted small" id="src-l">Recording</span>
          <div class="sources" role="radiogroup" aria-labelledby="src-l"></div>
        </div>
        <p class="hint" hidden></p>
        <div class="queue-row">
          <span class="muted small" id="queue-l">When it ends</span>
          <div class="seg queue" role="group" aria-labelledby="queue-l">
            <button type="button" data-queue="off">Stop</button>
            <button type="button" data-queue="pair">${g.kind === 'pair' ? 'Play the pair' : 'Play the group'}</button>
            <button type="button" data-queue="cycle">Continue the cycle</button>
          </div>
        </div>
        <p class="status" role="status"></p>
        <div class="synth-panel" hidden>
          <div class="synth-row"><h3>Tuning</h3><div class="seg temps" role="group" aria-label="Temperament"></div></div>
          <p class="tnote small muted"></p>
          <div class="synth-row"><label class="tempo">Tempo <input type="range" min="50" max="140" step="5" value="100" aria-label="Synth tempo"><span class="tempoval">100%</span></label></div>
          <div class="synth-row"><h3>Voices</h3><p class="small muted">Tap a voice to solo it, again to mute it, again to restore. Its slider sets its level.</p></div>
          <div class="voices"></div>
          <div class="synth-row export-row"><h3>Export WAV</h3>
            <button type="button" class="chip" data-export="loop">The loop</button>
            <button type="button" class="chip" data-export="all">The whole movement</button>
            <a class="export-link" hidden></a>
          </div>
          <p class="small muted export-note">44.1 kHz stereo, rendered in your browser as the synth plays now: tuning, tempo, solo, mute and levels.</p>
        </div>
      </section>
      <section class="tools" aria-label="Listening tools">
        <div class="tooltabs" role="tablist" aria-label="Listening tools">
          <button type="button" role="tab" id="tab-cues" aria-controls="pane-cues" data-tool="cues">Listen for</button>
          <button type="button" role="tab" id="tab-loop" aria-controls="pane-loop" data-tool="loop">Loop</button>
          <button type="button" role="tab" id="tab-find" aria-controls="pane-find" data-tool="find">Find a tune</button>
        </div>
        <div class="pane" role="tabpanel" id="pane-cues" aria-labelledby="tab-cues" data-pane="cues">
          <div class="pane-head"><p class="small muted cue-intro">Moments marked in the score and every subject entry. Tap one to hear it.</p>
            <div class="seg cue-filter" role="group" aria-label="Show"><button type="button" data-cf="all">All</button><button type="button" data-cf="mark">Moments</button><button type="button" data-cf="entry">Entries</button></div></div>
          <ol class="cues"></ol>
        </div>
        <div class="pane" role="tabpanel" id="pane-loop" aria-labelledby="tab-loop" data-pane="loop" hidden>
          <p class="loop-state"></p>
          <div class="btn-row">
            <button type="button" class="chip" data-loop="bars">Loop 4 bars from here <kbd>R</kbd></button>
            <button type="button" class="chip" data-loop="a">Start here <kbd>[</kbd></button>
            <button type="button" class="chip" data-loop="b">End here <kbd>]</kbd></button>
            <button type="button" class="chip" data-loop="clear">Clear</button>
          </div>
          <div class="pane-head bm-head"><h3>Saved passages</h3>
            <div class="btn-row"><button type="button" class="chip" data-bm="save">Save this passage</button><button type="button" class="chip" data-bm="export">Export</button><button type="button" class="chip" data-bm="import">Import</button><input type="file" class="bm-file" accept="application/json,.json" hidden></div></div>
          <p class="small muted bm-note" role="status"></p>
          <ul class="bookmarks"></ul>
        </div>
        <div class="pane" role="tabpanel" id="pane-find" aria-labelledby="tab-find" data-pane="find" hidden>
          <p class="small muted">Tap or type 3–12 notes. The search finds the same intervals in any key, one voice at a time; rhythm is ignored, so a match can be a coincidence.</p>
          <div class="keys" role="group" aria-label="Keyboard: tap notes to add them"></div>
          <div class="find-row">
            <input type="text" class="find-text" autocomplete="off" spellcheck="false" placeholder="e.g. C5 E♭5 G5 A♭5 B4" aria-label="Notes to find">
            <button type="button" class="chip" data-find="back" aria-label="Remove the last note">⌫</button>
            <button type="button" class="chip" data-find="clear">Clear</button>
          </div>
          <div class="find-row">
            <select class="find-preset" aria-label="Examples"></select>
            <label><input type="checkbox" class="find-inv" checked> Inverted</label>
            <label><input type="checkbox" class="find-rev"> Backwards</label>
            <label><input type="checkbox" class="find-cycle"> Whole cycle</label>
          </div>
          <p class="find-status small" role="status"></p>
          <ol class="find-results"></ol>
        </div>
      </section>
      <section class="about" aria-labelledby="about-h">
        <h2 id="about-h">${earlier ? 'About the earlier version' : 'About this piece'}</h2>
        <div class="notes">${earlier ? '<p class="muted">Loading…</p>' : esc(p.notes).split(/\n\n+/).map(t => `<p>${t}</p>`).join('')}</div>
      </section>
      ${!earlier && p.video.length ? `<section aria-labelledby="video-h"><h2 id="video-h">Video</h2>
        ${p.video.map(v => `<video class="video" controls playsinline preload="metadata" src="${esc(v.src)}" data-offset="${+v.offset || 0}" aria-label="${esc(v.label)}"></video>`).join('')}
        <p class="small muted">The score folding into a Möbius band as the walking render plays (it begins with an 8-second title)${ribbonOn ? '; the strip above follows it' : ''}.</p></section>` : ''}
      ${!earlier && p.images.length ? `<section aria-labelledby="img-h"><h2 id="img-h">${esc(p.images[0].label)}</h2>
        ${p.images.map(im => `<a href="${esc(im.src)}" target="_blank" rel="noopener"><img class="figure" src="${esc(im.src)}" alt="${esc(im.label)}: the listener’s path through the room" loading="lazy"></a>`).join('')}</section>` : ''}
      <section class="downloads" aria-labelledby="dl-h">
        <h2 id="dl-h">Score and downloads</h2>
        <ul>${downloads.map(e => `<li><span class="dl-label">${esc(e.label)}</span><span class="dl-file">${esc(e.file)} · ${fmtSize(e.bytes)}</span>
          <span class="dl-actions">${e.type === 'pdf' ? `<a href="${esc(e.src)}" target="_blank" rel="noopener">View</a>` : ''}<a href="${esc(e.src)}" download="${esc(downloadName(p, e))}">Download</a></span></li>`).join('')}</ul>
        <p class="small muted">Source score: <a href="${esc(CAT.repo)}/blob/main/${esc(d.source)}" target="_blank" rel="noopener">${esc(d.source)}</a></p>
      </section>
      ${(earlier ? d.notes_md : p.notes_md) ? `<details class="fullnotes notes-details"><summary>${earlier ? 'Notes on the earlier version' : 'Composer’s notes'} <span class="muted small">(${esc((earlier ? d.notes_md : p.notes_md).split('/').pop())})</span></summary><div class="md"><p class="muted">Loading…</p></div></details>` : ''}
      <nav class="prevnext" aria-label="Neighbouring pieces">
        ${prevP ? `<a href="${hrefOf(prevP)}" rel="prev"><span class="muted small">Previous</span>${esc(prevP.short)}</a>` : '<span></span>'}
        ${nextP ? `<a href="${hrefOf(nextP)}" rel="next"><span class="muted small">Next</span>${esc(nextP.short)}</a>` : '<span></span>'}
      </nav>`);
    View.pieceId = p.id;
    const root = main;
    const isActive = () => Player.isActive(p, version);
    let score = null, timing = null, strip = null, sv = null, viewQ = 0, viewSrcKey = null, destroyed = false;

    // Load the score (and strip), then attach the score view and the tools.
    const ready = Promise.all([loadJSON(d.score), !earlier && p.strip ? loadJSON(p.strip).catch(() => null) : Promise.resolve(null)]).then(([sc, st]) => {
      if (destroyed) return;
      score = sc; timing = makeTiming(sc); strip = st;
      const t = params.get('t');
      const pending = Player.pendingFor(p, version);
      if (pending) return pending;
      if (!isActive() && !Player.playing && !Player.pending) {
        return Player.load(p, version, { posSec: t != null ? +t : undefined, sourceKey: params.get('src') || undefined });
      }
      if (isActive() && t != null) Player.seekScoreSec(+t);
      viewQ = timing.qOf(savedPos(p, version));
    }).then(() => {
      if (destroyed || !score) return;
      sv = new ScoreView($('.score-host', root), {
        score, timing, strip, stage: earlier ? null : stage,
        onSeek: q => { follow = null; activate().then(() => Player.seekQ(q)); },
        onTap: () => { follow = null; if (isActive()) Player.toggle(); else activate(true); },
        perf: () => isActive() && Player.source ? Player.perf() : { id: 'tempo', secOf: timing.secOf },
        solo: () => {
          if (!(isActive() && Player.source && Player.source.type === 'synth')) return -1;
          const s = Object.keys(Synth.state).filter(k => Synth.state[k] === 'solo');
          return s.length === 1 ? +s[0] : -1;
        },
      });
      View.cycleMode = () => sv.cycleMode();
      renderCues(); initFind(); renderBookmarks(); sync(); kick();
    }).catch(err => { $('.status', root).textContent = 'Could not load this piece: ' + err.message; });

    function activate(autoplay) {
      if (isActive()) { if (autoplay) Player.play(); return Promise.resolve(); }
      const pending = Player.pendingFor(p, version);
      if (pending) return pending.then(() => { if (autoplay) Player.play(); });
      return Player.load(p, version, { sourceKey: viewSrcKey || undefined, autoplay: !!autoplay, posSec: timing ? timing.secOf(viewQ) : undefined });
    }
    const curQ = () => (isActive() ? Player.q() : viewQ);
    const barQ = () => (timing ? timing.barQ : 4);

    // Sources
    const srcBox = $('.sources', root);
    const srcs = sourcesOf(p, version);
    srcBox.innerHTML = srcs.map(s => `<button type="button" role="radio" aria-checked="false" data-src="${esc(s.key)}" class="chip${s.entry && s.entry.headphones ? ' phones' : ''}${s.type === 'synth' ? ' synth' : ''}">${s.entry && s.entry.headphones ? ICON.phones : ''}${esc(s.label)}</button>`).join('');
    $$('[data-src]', srcBox).forEach(b => b.addEventListener('click', () => {
      const key = b.dataset.src; store.set('source', key); follow = null;
      if (isActive()) Player.setSource(key);
      else { viewSrcKey = key; activate(true); }
    }));
    function renderSources() {
      const cur = isActive() && Player.source ? Player.source.key : (viewSrcKey || chooseSource(srcs).key);
      $$('[data-src]', srcBox).forEach(b => { const on = b.dataset.src === cur; b.setAttribute('aria-checked', String(on)); b.tabIndex = on ? 0 : -1; });
      const sel = srcs.find(s => s.key === cur);
      const hint = $('.hint', root);
      if (sel && sel.entry && sel.entry.headphones) {
        hint.hidden = false;
        hint.innerHTML = `${ICON.phones}<span>${sel.key === 'walk' ? 'Use headphones: you walk round the quartet, and halfway the room turns into its mirror image.' : 'Use headphones: each voice is placed around you, so the lines stay distinct.'}</span>`;
      } else if (sel && sel.entry && sel.entry.start_q != null) {
        hint.hidden = false; hint.textContent = 'A short excerpt (bars 66–72) for comparing the two tunings; the score follows it.';
      } else if (sel && sel.type === 'synth') {
        hint.hidden = false; hint.textContent = 'Live synth: a simple keyboard sound made in your browser from the score, in any temperament, with any voice soloed, muted or set to its own level.';
      } else if (sel && sel.entry && sel.entry.clock) {
        hint.hidden = false; hint.textContent = 'Played with rubato: the score follows the recording’s own timing.';
      } else hint.hidden = true;
    }
    srcBox.addEventListener('keydown', e => {   // arrow keys move within the radio group
      if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
      const bs = $$('[data-src]', srcBox); const i = bs.indexOf(document.activeElement); if (i < 0) return;
      e.preventDefault(); e.stopPropagation();
      const j = (i + (e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 1) + bs.length) % bs.length; bs[j].focus();
    });

    // Transport
    const playBtn = $('.play-btn', root), seek = $('.seek', root), clock = $('.clock', root);
    playBtn.addEventListener('click', () => { follow = null; if (isActive()) Player.toggle(); else activate(true); });
    $$('[data-seek]', root).forEach(b => b.addEventListener('click', () => activate().then(() => Player.seekBy(+b.dataset.seek))));
    $$('[data-skip]', root).forEach(b => b.addEventListener('click', () => activate().then(() => Player.skip(+b.dataset.skip))));
    let seeking = false;
    seek.addEventListener('input', () => { seeking = true; follow = null; activate().then(() => { const tl = Player.timeline(); Player.seekTimeline(seek.value / 1000 * tl.dur); seeking = false; }); });
    $$('[data-queue]', root).forEach(b => b.addEventListener('click', () => { Player.queue = b.dataset.queue; sync(); }));
    $$('[data-version]', root).forEach(b => b.addEventListener('click', () => {
      const v = b.dataset.version; if (v === version) return;
      navigate(hrefOf(p, v), true);
    }));

    // Synth panel
    const tempsBox = $('.temps', root);
    tempsBox.innerHTML = Object.keys(CAT.temps).map(k => `<button type="button" data-temp="${k}">${esc(TNAMES[k] || k)}</button>`).join('');
    $$('[data-temp]', tempsBox).forEach(b => b.addEventListener('click', () => { Synth.temp = b.dataset.temp; store.set('temp', Synth.temp); Synth.restart(); syncSynth(); }));
    const tempo = $('.tempo input', root);
    tempo.value = Math.round(Synth.tempo * 100); $('.tempoval', root).textContent = tempo.value + '%';
    tempo.addEventListener('input', () => { const w = Synth.playing; if (w) Synth.stop(); Synth.tempo = tempo.value / 100; $('.tempoval', root).textContent = tempo.value + '%'; if (w) Synth.play(); kick(); });
    function syncSynth() {
      const show = isActive() && Player.source && Player.source.type === 'synth';
      $('.synth-panel', root).hidden = !show;
      if (!show || !score) return;
      $$('[data-temp]', tempsBox).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.temp === Synth.temp)));
      $('.tnote', root).textContent = !Synth.hasCents ? (TBLURB[Synth.temp] || '')
        : Synth.tagged === Synth.flat.length ? 'Every note of this movement carries its own tuning (just intonation), so the temperament buttons do not change it.'
          : `${Synth.tagged} of ${Synth.flat.length} notes carry their own tuning (natural harmonics) and keep it; the temperament applies to the rest. ${TBLURB[Synth.temp] || ''}`;
      const vb = $('.voices', root);
      if (vb.dataset.for !== Synth.key) {
        vb.dataset.for = Synth.key;
        vb.innerHTML = score.voices.map((v, i) => `<div class="voice-cell"><button type="button" class="voice" data-voice="${i}" aria-label="${esc(v.n)}: playing"><span class="sw" style="background:var(--v${1 + i % 9})"></span><span class="nm">${esc(v.n)}</span><span class="st">on</span></button>`
          + `<input type="range" class="vlevel" data-level="${i}" min="0" max="150" step="5" value="${Math.round(Synth.level(i) * 100)}" aria-label="${esc(v.n)}: level" title="${Math.round(Synth.level(i) * 100)}%"></div>`).join('');
        $$('[data-voice]', vb).forEach(b => b.addEventListener('click', () => { Synth.cycleVoice(+b.dataset.voice); Synth.restart(); syncSynth(); kick(); }));
        $$('[data-level]', vb).forEach(r => r.addEventListener('input', () => { Synth.setLevel(+r.dataset.level, r.value / 100); r.title = r.value + '%'; r.setAttribute('aria-valuetext', r.value + '%'); }));
      }
      $$('[data-voice]', vb).forEach(b => {
        const i = +b.dataset.voice, st = Synth.state[i] || 'on', aud = Synth.audible(i);
        b.dataset.state = st; b.classList.toggle('silent', !aud);
        $('.st', b).textContent = st === 'on' ? (aud ? 'on' : 'off') : st;
        b.setAttribute('aria-label', `${score.voices[i].n}: ${st === 'solo' ? 'solo' : st === 'muted' ? 'muted' : aud ? 'playing' : 'silent'}`);
      });
      const lb = $('[data-export="loop"]', root); lb.disabled = !Player.loop || exporting;
      lb.title = Player.loop ? '' : 'Set a loop first (the Loop tab, or press R)';
    }

    // Export WAV (the live synth, offline): the loop or the whole movement.
    let exporting = false, exportUrl = null;
    $$('[data-export]', root).forEach(b => b.addEventListener('click', async () => {
      if (exporting || !isActive() || !Player.source || Player.source.type !== 'synth') return;
      const whole = b.dataset.export === 'all', L = Player.loop;
      if (!whole && !L) return;
      const qa = whole ? 0 : L.a, qb = whole ? timing.end : L.b, link = $('.export-link', root), note = $('.export-note', root);
      const name = downloadName(p, { src: '', file: `${p.slug}${earlier ? '-earlier' : ''}-synth-${Synth.temp}${whole ? '' : `-b${timing.barOf(qa)}-${timing.barOf(qb - 1e-3)}`}.wav` });
      exporting = true; syncSynth(); $$('[data-export]', root).forEach(x => { x.disabled = true; });
      const label = b.textContent; link.hidden = true;
      if (exportUrl) { URL.revokeObjectURL(exportUrl); exportUrl = null; }
      try {
        const blob = await Synth.renderWav(qa, qb, whole ? 2.5 : 0, f => { b.textContent = `Rendering ${Math.floor(f * 100)}%`; });
        if (destroyed) return;
        exportUrl = URL.createObjectURL(blob);
        link.href = exportUrl; link.download = name; link.textContent = `Download ${name} (${fmtSize(blob.size)})`; link.hidden = false;
        note.textContent = '44.1 kHz stereo, rendered in your browser as the synth plays now: tuning, tempo, solo, mute and levels.';
      } catch (err) { note.textContent = 'The export did not work: ' + err.message + '.'; }
      finally { exporting = false; b.textContent = label; $$('[data-export]', root).forEach(x => { x.disabled = false; }); syncSynth(); }
    }));

    // ---- Listening tools: Listen for, Loop (with saved passages), Find a tune ----
    const toolBtns = $$('[data-tool]', root);
    function showTool(name) {
      if (!toolBtns.some(b => b.dataset.tool === name)) name = 'cues';
      toolBtns.forEach(b => { const on = b.dataset.tool === name; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; });
      $$('[data-pane]', root).forEach(x => { x.hidden = x.dataset.pane !== name; });
      store.set('tool', name);
    }
    toolBtns.forEach(b => b.addEventListener('click', () => showTool(b.dataset.tool)));
    $('.tooltabs', root).addEventListener('keydown', e => {
      if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
      const i = toolBtns.indexOf(document.activeElement); if (i < 0) return;
      e.preventDefault(); e.stopPropagation();
      const b = toolBtns[(i + (e.key === 'ArrowLeft' ? -1 : 1) + toolBtns.length) % toolBtns.length]; b.focus(); showTool(b.dataset.tool);
    });
    showTool(store.get('tool', 'cues'));

    // Listen for: the score's markers and subject entries, time-stamped on the source playing.
    let cues = [], cueFilter = store.get('cuefilter', 'all'), cueNow = -1, stampKey = '';
    function renderCues() {
      cues = score.markers.map(([t, label]) => ({ t, label, kind: 'mark' }))
        .concat(score.entries.map(([v, t, label]) => ({ t, label, kind: 'entry', v })))
        .sort((a, b) => a.t - b.t || (a.kind === 'mark' ? -1 : 1));
      const both = score.markers.length && score.entries.length;
      $('.cue-filter', root).hidden = !both;
      if (!both) cueFilter = 'all';
      $('.cue-intro', root).textContent = !cues.length ? 'This score marks no moments and no subject entries. Try Loop or Find a tune.'
        : `${score.markers.length ? 'Moments marked in the score' : ''}${both ? ' and ' : ''}${score.entries.length ? (score.markers.length ? 'every subject entry' : 'Every subject entry') : ''}. Tap one to hear it.`;
      const ol = $('.cues', root);
      ol.innerHTML = cues.map((c, k) => {
        const v = c.kind === 'entry' ? score.voices[c.v] : null;
        return `<li data-kind="${c.kind}"><button type="button" class="cue ${c.kind}" data-cue="${k}" data-q="${c.t}"><span class="stamp"></span><span class="bar">b${timing.barOf(c.t)}</span>${v ? `<span class="sw" style="background:var(--v${1 + c.v % 9})"></span><span class="who">${esc(v.a)}</span>` : ''}<span class="lab">${esc(c.label)}</span></button></li>`;
      }).join('');
      $$('[data-cue]', ol).forEach(b => b.addEventListener('click', () => {
        const c = cues[+b.dataset.cue]; follow = null;
        activate().then(() => { Player.seekQ(c.t); if (!Player.playing) Player.play(); });
      }));
      setCueFilter(cueFilter); stampKey = '';
    }
    function setCueFilter(f) {
      cueFilter = f; store.set('cuefilter', f);
      $$('[data-cf]', root).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.cf === f)));
      $$('.cues li', root).forEach(li => { li.hidden = f !== 'all' && li.dataset.kind !== f; });
    }
    $$('[data-cf]', root).forEach(b => b.addEventListener('click', () => setCueFilter(b.dataset.cf)));
    function stampCues() {   // the times shown follow the source (an MP3's own clock, or the synth's tempo)
      const act = isActive() && Player.source;
      const key = act ? `${Player.source.key}|${Player.clock ? 1 : 0}|${Synth.tempo}` : 'view';
      if (key === stampKey || !cues.length) return;
      stampKey = key;
      const tl = q => (act ? Player.tlOf(q) : timing.secOf(q));
      $$('.cues .stamp', root).forEach((s, k) => { s.textContent = fmt(tl(cues[k].t)); });
    }
    function markCue(q) {
      let k = -1;
      for (let i = 0; i < cues.length && cues[i].t <= q + 1e-6; i++) k = i;
      if (k === cueNow) return;
      const bs = $$('.cues .cue', root);
      if (bs[cueNow]) { bs[cueNow].classList.remove('now'); bs[cueNow].removeAttribute('aria-current'); }
      if (bs[k]) { bs[k].classList.add('now'); bs[k].setAttribute('aria-current', 'true'); }
      cueNow = k;
    }

    // Loop: A-B in score quarters, so it holds whichever source plays.
    function loopBars() {
      activate().then(() => {
        if (Player.loop) { Player.setLoop(null); return; }
        const q = Player.q(), a = Math.max(0, Math.floor(q / barQ() + 1e-6) * barQ());
        Player.setLoop(a, Math.min(timing.end, a + 4 * barQ()));
        if (!Player.playing) Player.play();
      });
    }
    function loopEdge(which) {
      activate().then(() => {
        const q = Player.q(), L = Player.loop, note = $('.loop-state', root);
        if (which === 'a') {
          if (!L) Player.setLoop(q, Math.min(timing.end, q + 4 * barQ()));
          else if (q < L.b - 0.1) Player.setLoop(q, L.b);
          else { note.textContent = 'The start must come before the end of the loop.'; return; }
        } else {
          if (!L) Player.setLoop(Math.max(0, q - 4 * barQ()), q);
          else if (q > L.a + 0.1) Player.setLoop(L.a, q);
          else { note.textContent = 'The end must come after the start of the loop.'; return; }
          Player.seekQ(Player.loop.a);
        }
      });
    }
    $$('[data-loop]', root).forEach(b => b.addEventListener('click', () => {
      const k = b.dataset.loop;
      if (k === 'bars') loopBars(); else if (k === 'clear') { if (isActive()) Player.setLoop(null); } else loopEdge(k);
    }));
    View.loopBars = loopBars; View.loopEdge = loopEdge;
    function syncLoop() {
      const L = isActive() ? Player.loop : null, st = $('.loop-state', root);
      if (!timing) return;
      st.innerHTML = L ? `<strong>Looping bars ${timing.barOf(L.a)}–${timing.barOf(L.b - 1e-3)}</strong> <span class="muted">(${fmt(Player.tlOf(L.a))}–${fmt(Player.tlOf(L.b))})</span>. Playback returns to the start each time it reaches the end.`
        : 'No loop. <kbd>R</kbd> repeats four bars from where you are; <kbd>[</kbd> and <kbd>]</kbd> set its start and end.';
      $('[data-loop="clear"]', root).disabled = !L;
      if (L) { st.dataset.a = L.a; st.dataset.b = L.b; } else { delete st.dataset.a; delete st.dataset.b; }
    }

    // Saved passages: kept on this device (when the browser allows) and exportable as a file.
    const validBm = b => !!b && typeof b === 'object' && typeof b.id === 'string' && !!CAT.pieces[b.id]
      && (b.v === 'current' || (b.v === 'earlier' && !!CAT.pieces[b.id].earlier))
      && Number.isFinite(b.a) && Number.isFinite(b.b) && b.a >= 0 && b.b > b.a && b.b < 1e5
      && (b.src == null || typeof b.src === 'string') && (b.made == null || typeof b.made === 'string');
    const bmAll = () => { const v = store.get('bookmarks', []); return Array.isArray(v) ? v.filter(validBm).slice(0, 200) : []; };
    function bmPut(list, msg) {
      const okSaved = store.trySet('bookmarks', list.slice(0, 200));
      $('.bm-note', root).textContent = okSaved ? (msg || '') : 'This browser is not keeping data for this site, so passages last only until you leave. Use Export to keep them.';
      if (!okSaved) bmMemory = list;
      renderBookmarks();
    }
    let bmMemory = null;
    const bmList = () => bmMemory || bmAll();
    function bmLabel(b) {
      const q = P(b.id), m = (dataOf(q, b.v).meter || [4, 4]), bq = m[0] * 4 / m[1];
      const ba = 1 + Math.floor(b.a / bq + 1e-6), bb = 1 + Math.floor((b.b - 1e-3) / bq + 1e-6);
      return `${pieceLabel(q)}${b.v === 'earlier' ? ' (earlier version)' : ''} · ${ba === bb ? 'bar ' + ba : `bars ${ba}–${bb}`}`;
    }
    function renderBookmarks() {
      const list = bmList(), ul = $('.bookmarks', root);
      $('[data-bm="export"]', root).disabled = !list.length;
      ul.innerHTML = list.length ? list.map((b, i) => `<li><button type="button" class="bm-go" data-bm-go="${i}"><span>${esc(bmLabel(b))}</span>${b.src && b.src !== 'synth' ? '' : '<span class="muted small"> · live synth</span>'}</button><button type="button" class="linkish small" data-bm-del="${i}" aria-label="Remove ${esc(bmLabel(b))}">Remove</button></li>`).join('')
        : '<li class="muted small">Save a passage to come back to it: it keeps the piece, the loop and the recording.</li>';
      $$('[data-bm-go]', ul).forEach(x => x.addEventListener('click', () => openBookmark(list[+x.dataset.bmGo])));
      $$('[data-bm-del]', ul).forEach(x => x.addEventListener('click', () => { const l = bmList().slice(); l.splice(+x.dataset.bmDel, 1); bmPut(l, 'Removed.'); }));
    }
    function openBookmark(b) {
      const q = P(b.id), loop = { a: b.a, b: b.b };
      if (q.id === p.id && b.v === version) {
        activate().then(() => {
          const go = () => { Player.setLoop(loop.a, loop.b); Player.seekQ(loop.a); Player.play(); };
          if (b.src && Player.source.key !== b.src && sourcesOf(p, version).some(s => s.key === b.src)) Player.setSource(b.src).then(go); else go();
        });
        return;
      }
      Player.load(q, b.v, { sourceKey: b.src || undefined, autoplay: true, posQ: b.a, loop }).then(() => kick());
      navigate(hrefOf(q, b.v));
    }
    $('[data-bm="save"]', root).addEventListener('click', () => {
      activate().then(() => {
        const L = Player.loop, q = Player.q();
        const b = { id: p.id, v: version, a: L ? L.a : Math.max(0, Math.floor(q / barQ() + 1e-6) * barQ()), b: L ? L.b : 0, src: Player.source ? Player.source.key : null, made: new Date().toISOString().slice(0, 10) };
        if (!L) b.b = Math.min(timing.end, b.a + 4 * barQ());
        bmPut([b].concat(bmList()), `Saved: ${bmLabel(b)}.`);
      });
    });
    $('[data-bm="export"]', root).addEventListener('click', () => {
      const list = bmList(); if (!list.length) return;
      saveFile(new Blob([JSON.stringify({ app: 'The Well-Tempered clAIvier', kind: 'passages', version: 1, passages: list }, null, 1)], { type: 'application/json' }), 'clavier-passages.json');
    });
    const bmFile = $('.bm-file', root);
    $('[data-bm="import"]', root).addEventListener('click', () => bmFile.click());
    bmFile.addEventListener('change', async () => {
      const f = bmFile.files && bmFile.files[0]; bmFile.value = '';
      if (!f) return;
      try {
        if (f.size > 1e6) throw new Error('too large');
        const x = JSON.parse(await f.text()), arr = Array.isArray(x) ? x : x && x.passages;
        if (!Array.isArray(arr)) throw new Error('not a passages file');
        const good = arr.filter(validBm).map(b => ({ id: b.id, v: b.v, a: b.a, b: b.b, src: b.src || null, made: b.made || null }));
        const have = bmList(), key = b => `${b.id}|${b.v}|${b.a}|${b.b}`, seen = new Set(have.map(key));
        const add = good.filter(b => !seen.has(key(b)));
        bmPut(add.concat(have), `Imported ${add.length} passage${add.length === 1 ? '' : 's'}${good.length < arr.length ? ` (${arr.length - good.length} not recognised)` : ''}.`);
      } catch (err) { $('.bm-note', root).textContent = 'Choose a passages file exported from this app.'; }
    });

    // Find a tune: an interval pattern of 3-12 notes, in any key, inverted or backwards.
    const NOTE = ['C', 'C♯', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B'];
    const noteName = m => NOTE[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1);
    let query = [], findToken = 0;
    const presets = [];
    function initFind() {
      const keys = $('.keys', root); let white = 0, html = '';
      for (let m = 60; m < 84; m++) {
        const black = [1, 3, 6, 8, 10].includes(m % 12);
        html += `<button type="button" class="key${black ? ' black' : ''}" data-key="${m}" aria-label="${noteName(m)}" title="${noteName(m)}" style="left:${((white - (black ? 0.32 : 0)) * 100 / 14).toFixed(3)}%;width:${((black ? 0.64 : 1) * 100 / 14).toFixed(3)}%">${m % 12 === 0 ? `<span>C${m / 12 - 1}</span>` : ''}</button>`;
        if (!black) white++;
      }
      keys.innerHTML = html;
      $$('[data-key]', keys).forEach(b => b.addEventListener('click', () => {
        const m = +b.dataset.key; if (query.length >= 12) query = [];
        query.push(m); preview(m); $('.find-preset', root).value = ''; showQuery(); search();
      }));
      presets.length = 0;
      if (score.subj && score.subj.length >= 3) presets.push(['subject', 'This movement’s subject', score.subj.slice(0, 12).map(x => x[0])]);
      presets.push(['fugue-1', 'The subject of Fugue I', null], ['bach', 'B–A–C–H', [70, 69, 72, 71]], ['royal', 'The Royal Theme’s head (Musical Offering)', [72, 75, 79, 80, 71]]);
      $('.find-preset', root).innerHTML = '<option value="">Examples…</option>' + presets.map(([k, l]) => `<option value="${k}">${esc(l)}</option>`).join('');
      showQuery(); search();
    }
    function preview(m) {
      try {
        Synth.ensure(); if (Synth.ctx.state === 'suspended') Synth.ctx.resume();
        sound(Synth.ctx, Synth.wave, Synth.master, Synth.ctx.currentTime + 0.02, 0.3, Synth.hz(m, null), m, 76, 0);
      } catch (e) { /* no audio: the search still works */ }
    }
    function showQuery() { $('.find-text', root).value = query.map(noteName).join(' '); }
    function parseNotes(text) {   // "C5 Eb5 G5 Ab5 B4", "c es g as h": without an octave, the nearest
      const out = []; let prev = null;
      for (const tok of text.replace(/[,;]+/g, ' ').trim().split(/\s+/).filter(Boolean)) {
        const m = tok.match(/^([A-Ha-h])(♯|#|is|♭|b|es|s)?(\d)?$/);
        if (!m) return { bad: tok };
        let pc = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11, h: 11 }[m[1].toLowerCase()];
        if (m[2]) pc += /♯|#|is/.test(m[2]) ? 1 : -1;
        let x;
        if (m[3] != null) x = 12 * (+m[3] + 1) + pc;
        else if (prev == null) x = 60 + pc;
        else { x = prev + (((pc - prev) % 12) + 12) % 12; if (x - prev > 6) x -= 12; }
        out.push(x); prev = x;
      }
      return { notes: out };
    }
    $('.find-text', root).addEventListener('input', e => {
      const r = parseNotes(e.target.value); $('.find-preset', root).value = '';
      if (r.bad) { $('.find-status', root).textContent = `“${r.bad}” is not a note. Write letters with ♯/# or ♭/b and an optional octave, e.g. C5 E♭5 G5.`; $('.find-results', root).innerHTML = ''; return; }
      query = r.notes.slice(0, 12); search();
    });
    $('.find-text', root).addEventListener('change', showQuery);
    $('[data-find="back"]', root).addEventListener('click', () => { query.pop(); $('.find-preset', root).value = ''; showQuery(); search(); });
    $('[data-find="clear"]', root).addEventListener('click', () => { query = []; $('.find-preset', root).value = ''; showQuery(); search(); });
    $('.find-preset', root).addEventListener('change', async e => {
      const pr = presets.find(x => x[0] === e.target.value); if (!pr) return;
      if (pr[2]) query = pr[2].slice();
      else { const f1 = P('fugue-1'); const sc = f1 ? await loadJSON(f1.score).catch(() => null) : null; query = sc && sc.subj ? sc.subj.slice(0, 12).map(x => x[0]) : []; }
      showQuery(); search();
    });
    ['.find-inv', '.find-rev', '.find-cycle'].forEach(s => $(s, root).addEventListener('change', search));
    const linesOf = new WeakMap();
    function voiceLines(sc) {   // each voice's notes in onset order
      if (!linesOf.has(sc)) linesOf.set(sc, sc.voices.map(v => v.e.slice().sort((a, b) => a[0] - b[0] || b[2] - a[2])));
      return linesOf.get(sc);
    }
    function findIn(sc, steps) {
      const out = [], n = steps[0].steps.length;
      voiceLines(sc).forEach((line, vi) => {
        for (let k = 0; k + n <= line.length; k++) {
          for (const { steps: st, kind } of steps) {
            let hit = true;
            for (let i = 1; i < n; i++) if (line[k + i][2] - line[k][2] !== st[i]) { hit = false; break; }
            if (hit) { out.push({ v: vi, t: line[k][0], p: line[k][2], kind }); break; }
          }
        }
      });
      return out.sort((a, b) => a.t - b.t || a.v - b.v);
    }
    async function search() {
      const token = ++findToken, status = $('.find-status', root), ol = $('.find-results', root);
      const inv = $('.find-inv', root).checked, rev = $('.find-rev', root).checked, cycle = $('.find-cycle', root).checked;
      ol.innerHTML = '';
      if (query.length < 3) { status.textContent = query.length ? 'Add at least three notes.' : 'Try the examples, or the subject of this movement.'; return; }
      const vecs = [];
      for (const back of [false, true]) for (const ii of [false, true]) {
        if ((back && !rev) || (ii && !inv)) continue;
        const a = back ? query.slice().reverse() : query, steps = a.map(x => (x - a[0]) * (ii ? -1 : 1));
        if (!vecs.some(v => v.steps.every((s, i) => s === steps[i]))) vecs.push({ steps, kind: back ? (ii ? 'backwards, inverted' : 'backwards') : (ii ? 'inverted' : 'direct') });
      }
      let found = [];
      if (!cycle) found = findIn(score, vecs).map(r => Object.assign(r, { id: p.id, sc: score, tm: timing, here: true }));
      else {
        const ids = CAT.cycle.concat(CAT.groups.filter(x => x.kind === 'extras').flatMap(x => x.pieces));
        for (let i = 0; i < ids.length; i++) {
          if (token !== findToken || destroyed) return;
          status.textContent = `Searching the cycle… ${i + 1}/${ids.length}`;
          const q = P(ids[i]), here = q.id === p.id && version === 'current';
          const sc = here ? score : await loadJSON(q.score).catch(() => null);
          if (!sc) continue;
          const tm = here ? timing : makeTiming(sc);
          found = found.concat(findIn(sc, vecs).map(r => Object.assign(r, { id: q.id, sc, tm, here })));
        }
      }
      if (token !== findToken || destroyed) return;
      status.textContent = `${found.length} match${found.length === 1 ? '' : 'es'} ${cycle ? 'in the cycle' : 'in this movement'} for ${query.map(noteName).join(' ')}${found.length ? '. Tap one to hear it.' : '. Try fewer notes, or allow inversions.'}`;
      let shown = 0;
      const more = () => {
        const stop = Math.min(found.length, shown + 100);
        const html = [];
        for (; shown < stop; shown++) {
          const r = found[shown], v = r.sc.voices[r.v];
          html.push(`<li><button type="button" class="hit" data-hit="${shown}" data-q="${r.t}" data-piece="${r.id}">${cycle ? `<span class="pc">${esc(P(r.id).short)}</span>` : ''}<span class="bar">b${r.tm.barOf(r.t)}</span><span class="sw" style="background:var(--v${1 + r.v % 9})"></span><span class="who">${esc(v ? v.n : '')}</span><span class="muted">${r.kind} · ${NOTE[r.p % 12]}</span>${r.here ? `<span class="stamp">${fmt(isActive() && Player.source ? Player.tlOf(r.t) : timing.secOf(r.t))}</span>` : ''}</button></li>`);
        }
        const old = $('.find-more', ol); if (old) old.remove();
        ol.insertAdjacentHTML('beforeend', html.join('') + (shown < found.length ? `<li class="find-more"><button type="button" class="linkish">Show more (${found.length - shown})</button></li>` : ''));
        const mb = $('.find-more button', ol); if (mb) mb.addEventListener('click', more);
      };
      ol.onclick = e => {
        const b = e.target.closest('[data-hit]'); if (!b) return;
        const r = found[+b.dataset.hit]; $$('.hit', ol).forEach(x => x.classList.toggle('now', x === b));
        const at = Math.max(0, r.t - 0.5);
        if (r.here) { follow = null; activate().then(() => { Player.seekQ(at); if (!Player.playing) Player.play(); }); }
        else startPiece(P(r.id), { posQ: at });
      };
      more();
    }

    // Notes
    if (earlier) {
      Promise.all([d.readme_md ? loadText(d.readme_md) : Promise.resolve(''), Promise.resolve(p.notes)]).then(([readme]) => {
        if (destroyed) return;
        $('.about .notes', root).innerHTML = (readme ? md(readme.replace(/^#.*\n/, ''), dirOf(d.readme_md)) : '') +
          `<p class="small muted">The current version: ${esc(p.voices)} voices, ${fmt(p.duration)}. <a href="${hrefOf(p)}">Back to the current version</a>.</p>`;
      });
    }
    const det = $('.notes-details', root);
    if (det) det.addEventListener('toggle', () => {
      if (!det.open || det.dataset.loaded) return; det.dataset.loaded = '1';
      const path = earlier ? d.notes_md : p.notes_md;
      loadText(path).then(t => { if (!destroyed) $('.md', det).innerHTML = md(t, dirOf(path)); }).catch(() => { $('.md', det).innerHTML = '<p class="error">Could not load the notes.</p>'; });
    });

    // The video: it pauses the player, and while it is the last thing played the strip, the
    // Moebius ribbon and the Theatre follow it (its walk audio starts after the title, data-offset).
    let follow = null;
    const videoQ = v => timing ? timing.qOf(Math.max(0, v.currentTime - (+v.dataset.offset || 0))) : 0;
    const videoLoop = () => { if (destroyed || !follow || follow.paused) return; frame(); requestAnimationFrame(videoLoop); };
    $$('video', root).forEach(v => {
      v.addEventListener('play', () => { if (Player.playing) Player.pause(); follow = v; videoLoop(); });
      v.addEventListener('seeked', () => { follow = v; frame(); });
      v.addEventListener('pause', () => frame());
    });

    // The Moebius strip (app/ribbon.js, from the Ink & Air edition by OpenAI Codex).
    let ribbon = null, ribbonLast = '', ribbonAt = 0, ribbonCost = 30, ribbonSeen = true, ribbonObs = null;
    const rCanvas = $('canvas.ribbon', root);
    function sizeRibbon() {
      if (!rCanvas) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5), w = rCanvas.clientWidth, hh = rCanvas.clientHeight;
      if (!w || !hh) return;
      const W = Math.round(w * dpr), H = Math.round(hh * dpr);
      if (rCanvas.width !== W || rCanvas.height !== H) { rCanvas.width = W; rCanvas.height = H; ribbonLast = ''; }
    }
    function drawRibbon(q, playing, force) {
      if (!ribbon || !ribbonSeen || !timing) return;
      const now = performance.now();
      if (!force && playing && now - ribbonAt < Math.max(45, ribbonCost * 1.6)) { kick(); return; }
      const bar = 1 + q / timing.barQ, key = bar.toFixed(4) + '|' + rCanvas.width + 'x' + rCanvas.height;
      if (!force && key === ribbonLast) return;
      ribbonLast = key; ribbonAt = now;
      const t0 = performance.now();
      ribbon.draw(bar, timing.secOf(q), playing);
      ribbonCost = 0.8 * ribbonCost + 0.2 * (performance.now() - t0);
      rCanvas.dataset.bar = bar.toFixed(3);
    }
    const onRibbonResize = () => { sizeRibbon(); if (ribbon) drawRibbon(visualQ().q, false, true); };
    if (rCanvas) {
      Promise.all([loadScript('ribbon.js'), loadJSON(p.ribbon), ready]).then(([, rs]) => {
        if (destroyed || !timing) return;
        sizeRibbon();
        ribbon = window.Ribbon(rCanvas, rs, { touchAction: 'pan-y' });
        drawRibbon(visualQ().q, false, true);
        window.addEventListener('resize', onRibbonResize);
        if ('IntersectionObserver' in window) {
          ribbonObs = new IntersectionObserver(es => { ribbonSeen = es.some(e => e.isIntersecting); if (ribbonSeen) drawRibbon(visualQ().q, false, true); });
          ribbonObs.observe(rCanvas);
        }
      }).catch(() => { const host = rCanvas.closest('.ribbon-host'); if (host) host.hidden = true; });
      $('[data-ribbon-reset]', root).addEventListener('click', () => { if (ribbon) ribbon.reset(); });
    }

    // Keep the view in step with the player.
    function visualQ() {   // what the pictures show: the player, or the video while it leads
      const act = isActive();
      if (follow && !(act && Player.playing) && timing) return { q: videoQ(follow), playing: !follow.paused };
      return { q: act ? Player.q() : viewQ, playing: act && Player.playing };
    }
    function sync() {
      const act = isActive();
      if (act && Player.playing) follow = null;
      renderSources();
      const playing = act && Player.playing;
      playBtn.innerHTML = playing ? ICON.pause : ICON.play;
      playBtn.setAttribute('aria-label', playing ? 'Pause' : 'Play');
      playBtn.classList.toggle('playing', playing);
      $$('[data-queue]', root).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.queue === Player.queue)));
      const st = $('.status', root);
      if (act && Player.error) st.textContent = Player.error;
      else if (!act && Player.piece && Player.playing) st.innerHTML = `Now playing elsewhere: <a href="${hrefOf(Player.piece, Player.version)}">${esc(pieceLabel(Player.piece))}</a>. Press play to switch to this piece.`;
      else if (act && Player.resumedAt && !Player.playing) st.innerHTML = `Resuming at ${fmt(Player.tlOf(Player.timing.qOf(Player.resumedAt)))}. <button type="button" class="linkish" data-restart>Start from the beginning</button>`;
      else st.textContent = '';
      const rb = $('[data-restart]', st); if (rb) rb.addEventListener('click', () => { Player.resumedAt = 0; Player.seekScoreSec(0); sync(); });
      syncSynth(); syncLoop();
      frame();
    }
    function frame() {
      if (!timing) return;
      const act = isActive();
      const V = visualQ(), qp = act ? Player.q() : viewQ;
      if (sv) sv.update(V.q, V.playing, act ? Player.loop : null);
      drawRibbon(V.q, V.playing, false);
      stampCues(); markCue(qp);
      let cur, dur;
      if (act) ({ cur, dur } = Player.timeline());
      else { cur = timing.secOf(viewQ); dur = timing.total; }
      if (!seeking && document.activeElement !== seek) seek.value = String(dur ? Math.round(cur / dur * 1000) : 0);
      seek.setAttribute('aria-valuetext', `${fmt(cur)} of ${fmt(dur)}, bar ${timing.barOf(qp)}`);
      clock.textContent = `bar ${timing.barOf(qp)} · ${fmt(cur)} / ${fmt(dur)}`;
    }
    listeners.add(sync);
    View.frame = frame;
    View.destroy = () => {
      destroyed = true; listeners.delete(sync); if (sv) sv.destroy();
      window.removeEventListener('resize', onRibbonResize);
      if (ribbonObs) ribbonObs.disconnect();
      if (ribbon) ribbon.destroy();
      if (exportUrl) URL.revokeObjectURL(exportUrl);
    };
    renderSources(); sync();
    return ready;
  }
  function downloadName(p, e) {
    const g = groupOf(p);
    const prefix = g.kind === 'pair' ? `wtc-${String(g.num).padStart(2, '0')}` : `wtc-${g.kind}`;
    return `${prefix}-${e.src.includes('/archive-n-plus-1/') ? 'earlier-' : ''}${e.file}`;
  }

  // ------------------------------------------------------------------------------------------
  // Mini player (whenever the playing piece is not the page on screen)
  // ------------------------------------------------------------------------------------------
  const Mini = {
    el: document.getElementById('mini'),
    init() {
      this.el.innerHTML = `<div class="mini-progress"><span></span></div>
        <div class="mini-row">
          <button type="button" class="play-btn small" aria-label="Play">${ICON.play}</button>
          <a class="mini-title" href="#/"></a>
          <button type="button" class="icon-btn" data-mini-next aria-label="Next piece">${ICON.next}</button>
        </div>`;
      $('.play-btn', this.el).addEventListener('click', () => Player.toggle());
      $('[data-mini-next]', this.el).addEventListener('click', () => Player.skip(1));
      listeners.add(() => this.update());
    },
    update() {
      const show = !!Player.piece && Player.touched && View.pieceId !== Player.piece.id;
      this.el.hidden = !show; document.body.classList.toggle('has-mini', show);
      if (!show) return;
      const p = Player.piece;
      const a = $('.mini-title', this.el); a.href = hrefOf(p, Player.version);
      a.innerHTML = `<strong>${esc(pieceLabel(p))}</strong><span class="muted small">${esc(groupLabel(groupOf(p)))}${Player.source ? ' · ' + esc(Player.source.label) : ''}</span>`;
      const b = $('.play-btn', this.el); b.innerHTML = Player.playing ? ICON.pause : ICON.play; b.setAttribute('aria-label', Player.playing ? 'Pause' : 'Play');
      this.frame();
    },
    frame() {
      if (this.el.hidden || !Player.piece) return;
      const tl = Player.timeline(); $('.mini-progress span', this.el).style.width = (tl.dur ? clamp(tl.cur / tl.dur, 0, 1) * 100 : 0) + '%';
    },
  };

  // ------------------------------------------------------------------------------------------
  // Theme, keyboard, boot
  // ------------------------------------------------------------------------------------------
  function initTheme() {
    const btn = document.getElementById('theme');
    const names = { auto: 'Theme: follows the system', light: 'Theme: light', dark: 'Theme: dark' };
    const apply = t => {
      if (t === 'auto') delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t;
      btn.setAttribute('aria-label', names[t] + ' (change)'); btn.title = names[t]; btn.dataset.mode = t;
      kick();
    };
    let t = store.get('theme', 'auto'); apply(t);
    btn.addEventListener('click', () => { t = t === 'auto' ? 'light' : t === 'light' ? 'dark' : 'auto'; store.set('theme', t); apply(t); });
  }
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const t = e.target, tag = t && t.tagName;
    if (tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
    if (tag === 'INPUT' && t.type !== 'range') return;
    const k = e.key;
    const onControl = tag === 'BUTTON' || tag === 'A' || tag === 'SUMMARY' || tag === 'INPUT';
    const viewPlay = () => { const b = View.name === 'piece' ? $('.player-panel .play-btn', main) : null; if (b) b.click(); else if (Player.piece) Player.toggle(); };
    if ((k === ' ' && !onControl) || k === 'k' || k === 'K') { e.preventDefault(); viewPlay(); }
    else if ((k === 'ArrowLeft' || k === 'ArrowRight') && tag !== 'INPUT' && !t.closest('[role=radiogroup]') && Player.piece) { e.preventDefault(); Player.seekBy(k === 'ArrowLeft' ? -5 : 5); }
    else if ((k === 'j' || k === 'l') && Player.piece) { e.preventDefault(); Player.seekBy(k === 'j' ? -10 : 10); }
    else if ((k === 'n' || k === 'p') && Player.piece) { e.preventDefault(); Player.skip(k === 'n' ? 1 : -1); }
    else if ((k === 'v' || k === 'V') && View.cycleMode) { e.preventDefault(); View.cycleMode(); }
    else if ((k === 'r' || k === 'R') && View.loopBars) { e.preventDefault(); View.loopBars(); }
    else if ((k === '[' || k === ']') && View.loopEdge) { e.preventDefault(); View.loopEdge(k === '[' ? 'a' : 'b'); }
  });

  async function boot() {
    initTheme();
    try { CAT = await loadJSON('catalog.json'); }
    catch (e) { main.innerHTML = '<section class="hero"><h1>The Well-Tempered clAIvier</h1><p class="error">Could not load catalog.json. Build the site with <code>python3 tools/build_app.py --link</code> and serve the _site folder.</p></section>'; return; }
    ORDER = CAT.groups.flatMap(g => g.pieces);
    for (const id of ORDER) ROUTES[P(id).route] = id;
    for (const g of CAT.groups) if (g.route) ROUTES[g.route] = g.pieces[0];
    Mini.init();
    window.addEventListener('hashchange', route);
    route();
  }
  boot();
})();
