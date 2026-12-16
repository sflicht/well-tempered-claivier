// Usage: python3 tools/build_app.py --link && python3 -m http.server -d _site 8000 &
//        node app/tests/test_app.js http://localhost:8000/ [screenshot dir]
// Playwright checks for the listening app.  Usage: node test_app.js <base url> <shots dir>
const { chromium } = require('playwright');
const BASE = process.argv[2] || 'http://localhost:8000/';
const SHOTS = process.argv[3] || '.';
const results = [];
const ok = (name, cond, detail) => { results.push({ name, ok: !!cond, detail }); console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail !== undefined ? '  ' + JSON.stringify(detail) : ''}`); };

(async () => {
  const browser = await chromium.launch();
  const consoleErrors = [];
  const failed = [];
  async function newPage(opts = {}) {
    const ctx = await browser.newContext(Object.assign({ viewport: { width: 390, height: 844 } }, opts));
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error') consoleErrors.push(`${page.url()} :: ${m.text()}`); });
    page.on('pageerror', e => consoleErrors.push(`${page.url()} :: pageerror ${e.message}`));
    page.on('requestfailed', r => { const f = r.failure(); if (!f || !/ERR_ABORTED/.test(f.errorText)) failed.push(`${r.url()} ${f && f.errorText}`); });
    page.on('response', r => { if (r.status() >= 400) failed.push(`${r.url()} HTTP ${r.status()}`); });
    return page;
  }
  const noHScroll = async (page) => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth && document.body.scrollWidth <= window.innerWidth);

  // ---------------- Home ----------------
  let page = await newPage();
  await page.goto(BASE + '#/');
  await page.waitForSelector('.pair-card');
  const home = await page.evaluate(() => {
    const secs = [...document.querySelectorAll('main section')];
    const byTitle = t => secs.find(s => (s.querySelector('h2') || {}).textContent === t);
    const pairs = [...document.querySelectorAll('.pair-card')];
    return {
      pairs: pairs.length,
      romans: pairs.map(c => c.querySelector('.roman').textContent).join(' '),
      appendix: byTitle('Appendix') ? byTitle('Appendix').querySelectorAll('.card').length : 0,
      extras: byTitle('Extras') ? byTitle('Extras').querySelectorAll('.card').length : 0,
      firstCard: pairs[0].innerText.replace(/\s+/g, ' '),
      picks: document.querySelectorAll('.picks li').length,
      guideLink: !!document.querySelector('a[href="#/guide/half-hour"]'),
    };
  });
  ok('home lists 24 pairs in WTC order', home.pairs === 24 && home.romans.startsWith('I II III IV V') && home.romans.endsWith('XXIII XXIV'), home.romans);
  ok('home lists the appendix (3 pieces)', home.appendix === 3, home.appendix);
  ok('home lists the extras (Möbius)', home.extras >= 1, home.extras);
  ok('pair card shows key, voices, duration, concept', /C major/.test(home.firstCard) && /Fugue à 2/.test(home.firstCard) && /\d:\d\d/.test(home.firstCard) && /endless rise/.test(home.firstCard), home.firstCard);
  ok('home has the half-hour picks and a link to the guide', home.picks === 5 && home.guideLink, home);
  ok('home: no horizontal scroll at 390x844', await noHScroll(page));
  await page.screenshot({ path: `${SHOTS}/t-home-390.png` });

  // Deep link + back/forward
  await page.click('.pair-card a.card-link >> nth=1');
  await page.waitForSelector('.piece-head h1');
  const h1a = await page.textContent('.piece-head h1');
  ok('card opens the pair page (#/pair/2)', page.url().endsWith('#/pair/2') && /Prelude II/.test(h1a), page.url());
  await page.click('.tabs a:has-text("Fugue")');
  await page.waitForFunction(() => location.hash === '#/pair/2/fugue' && /Fugue II/.test(document.querySelector('.piece-head h1').textContent));
  await page.goBack();
  await page.waitForFunction(() => location.hash === '#/pair/2' && /Prelude II/.test(document.querySelector('.piece-head h1').textContent));
  await page.goBack();
  await page.waitForSelector('.pair-card');
  ok('back/forward navigation works', page.url().endsWith('#/'), page.url());
  await page.goForward();
  await page.waitForFunction(() => location.hash === '#/pair/2');
  ok('forward goes to the pair again', true);

  // ---------------- Piece page: MP3 + strip + playhead ----------------
  await page.goto(BASE + '#/pair/15/fugue');
  await page.waitForSelector('.score-frame .tile');
  const a0 = await (await page.waitForFunction(() => { const a = document.getElementById('audio'); return a.duration > 0 && a.seekable.length && a.seekable.end(0) > 100 ? { dur: a.duration, src: a.currentSrc } : null; }, null, { timeout: 15000 })).jsonValue();
  ok('piece page loads its MP3 (audio has a duration)', a0.dur > 100, a0);
  await page.waitForFunction(() => [...document.querySelectorAll('.tile')].some(i => i.complete && i.naturalWidth > 0));
  const strip0 = await page.evaluate(() => ({ tr: document.querySelector('.strip-track').style.transform, n: document.querySelectorAll('.tile').length, labels: document.querySelectorAll('.entry-label').length, visible: getComputedStyle(document.querySelector('.strip-track')).display !== 'none' }));
  ok('engraved strip shows, with subject-entry labels', strip0.visible && strip0.n > 0 && strip0.labels > 10, strip0);
  // Wait until the media is seekable (on a server without Range support the app swaps in a Blob).
  await page.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
  // Where 60 s of this MP3 is in the score: through its rubato clock (renders/fugue.clock.json) if it
  // has one, else on the tempo map (bar 19, strip at tx -8700.6; also checked below with the clock removed).
  const clock60 = await page.evaluate(async () => {
    const cat = await (await fetch('catalog.json')).json(), e = cat.pieces['fugue-15'].audio.find(a => a.kind === 'piano');
    if (!e.clock) return null;
    const c = await (await fetch(e.clock)).json(), S = c.seconds;
    let k = 0; while (k + 2 < S.length && S[k + 1] <= 60) k++;
    return { q: (k + (60 - S[k]) / (S[k + 1] - S[k])) * c.step_quarters };
  });
  await page.evaluate(() => { document.getElementById('audio').currentTime = 60; });
  await page.waitForFunction(() => / · 1:00 \//.test(document.querySelector('.clock').textContent), null, { timeout: 10000 }).catch(() => {});
  await page.waitForTimeout(300);
  const strip1 = await page.evaluate(() => ({ tr: document.querySelector('.strip-track').style.transform, clock: document.querySelector('.clock').textContent, ct: document.getElementById('audio').currentTime, q: +document.querySelector('.score-frame').dataset.q }));
  const tx = parseFloat((strip1.tr.match(/translate3d\(([-\d.]+)px/) || [])[1]);
  if (clock60) ok(`playhead/strip moves when currentTime is set (through the render's clock: 60 s = quarter ${clock60.q.toFixed(2)}, bar ${1 + Math.floor(clock60.q / 4)})`, Math.abs(strip1.q - clock60.q) < 0.02 && new RegExp(`^bar ${1 + Math.floor(clock60.q / 4)} `).test(strip1.clock) && tx < -1000, { strip1, clock60 });
  else ok('playhead/strip moves when currentTime is set (expected tx -8700.6 at 60 s)', Math.abs(tx - (-8700.6)) < 1.5 && /bar 19/.test(strip1.clock), strip1);
  await page.waitForFunction(() => [...document.querySelectorAll('.tile')].every(i => i.complete && i.naturalWidth > 0));
  await page.screenshot({ path: `${SHOTS}/t-piece-390-60s.png` });
  ok('piece page: no horizontal scroll at 390x844', await noHScroll(page));

  // Media Session metadata
  const ms = await page.evaluate(() => navigator.mediaSession && navigator.mediaSession.metadata ? { title: navigator.mediaSession.metadata.title, album: navigator.mediaSession.metadata.album } : null);
  ok('Media Session metadata set', ms && /Fugue XV/.test(ms.title), ms);

  // Play / pause with keyboard; position remembered.
  await page.click('h1');
  await page.keyboard.press('Space');
  await page.waitForFunction(() => !document.getElementById('audio').paused, null, { timeout: 5000 }).catch(() => {});
  const playing = await page.evaluate(() => !document.getElementById('audio').paused);
  ok('Space starts playback', playing);
  await page.waitForTimeout(1200);
  await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(200);
  const ctAfter = await page.evaluate(() => document.getElementById('audio').currentTime);
  ok('ArrowRight seeks forward 5 s', ctAfter > 65.5 && ctAfter < 68.5, ctAfter);
  await page.keyboard.press('Space');
  await page.waitForTimeout(200);
  const paused = await page.evaluate(() => document.getElementById('audio').paused);
  ok('Space pauses', paused);
  // The position is kept as score time, so it holds on any render; with a rubato clock the MP3's own
  // seconds differ from it, so compare where the audio was paused with where it comes back.
  const pausedAt = await page.evaluate(() => ({ ct: document.getElementById('audio').currentTime, q: +document.querySelector('.score-frame').dataset.q }));
  const saved = await page.evaluate(() => localStorage.getItem('wtc:pos:fugue-15:current'));
  await page.reload();
  await page.waitForFunction(() => document.getElementById('audio').readyState >= 1);
  await page.waitForTimeout(500);
  const restored = await page.evaluate(() => ({ ct: document.getElementById('audio').currentTime, q: +document.querySelector('.score-frame').dataset.q, status: document.querySelector('.status').textContent }));
  const said = (restored.status.match(/Resuming at (\d+):(\d\d)/) || []).slice(1).map(Number);
  ok('position remembered per piece (localStorage): back where it was paused, and the message gives the recording’s time', saved && Math.abs(restored.ct - pausedAt.ct) < 0.15 && Math.abs(restored.q - pausedAt.q) < 0.1 && said.length === 2 && Math.abs(said[0] * 60 + said[1] - Math.floor(restored.ct)) <= 1, { saved, pausedAt, restored });

  // Source switch to binaural keeps the position.
  // (Each render has its own timing, so the kept position is the score's: compare the quarter shown.)
  await page.click('[data-src="binaural"]');
  await page.waitForFunction(() => /fugue-spatial\.mp3|^blob:/.test(document.getElementById('audio').src));
  await page.waitForTimeout(800);
  const sw = await page.evaluate(() => ({ ct: document.getElementById('audio').currentTime, q: +document.querySelector('.score-frame').dataset.q, hint: document.querySelector('.hint').textContent, paused: document.getElementById('audio').paused }));
  ok('switching to the binaural render keeps the position and shows the headphones hint', Math.abs(sw.q - restored.q) < 0.1 && /headphones/i.test(sw.hint), { sw, restored });
  // Switching while playing goes on playing, from the same place in the score.
  await page.click('.player-panel .play-btn');
  await page.waitForFunction(() => !document.getElementById('audio').paused, null, { timeout: 5000 }).catch(() => {});
  await page.waitForTimeout(700);
  const sw1 = await page.evaluate(() => +document.querySelector('.score-frame').dataset.q);
  await page.click('[data-src="piano"]');
  await page.waitForTimeout(1500);
  const sw2 = await page.evaluate(() => ({ q: +document.querySelector('.score-frame').dataset.q, paused: document.getElementById('audio').paused, src: document.getElementById('audio').src }));
  ok('switching renders while playing keeps playing from the same place', !sw2.paused && sw2.q > sw1 && sw2.q < sw1 + 4, { sw1, sw2 });
  await page.evaluate(() => document.getElementById('audio').pause());
  await page.click('[data-src="binaural"]');
  await page.waitForTimeout(300);

  // ---------------- Live synth ----------------
  const errsBefore = consoleErrors.length;
  await page.click('[data-src="synth"]');
  await page.waitForSelector('.synth-panel:not([hidden])');
  await page.click('.player-panel .play-btn');
  await page.waitForTimeout(400);
  const c1 = await page.textContent('.clock');
  await page.waitForTimeout(1500);
  const c2 = await page.textContent('.clock');
  const synth = await page.evaluate(() => ({ voices: document.querySelectorAll('.voice').length, temps: document.querySelectorAll('[data-temp]').length, label: document.querySelector('.play-btn').getAttribute('aria-label') }));
  ok('live synth starts and advances, voices and temperaments shown', c1 !== c2 && synth.voices === 4 && synth.temps === 6 && synth.label === 'Pause', { c1, c2, synth });
  await page.click('[data-voice="0"]');
  await page.click('[data-temp="meantone"]');
  await page.waitForTimeout(300);
  await page.screenshot({ path: `${SHOTS}/t-synth-390.png`, fullPage: true });
  await page.click('.player-panel .play-btn');
  ok('live synth: no console errors', consoleErrors.length === errsBefore, consoleErrors.slice(errsBefore));
  await page.click('[data-src="piano"]');

  // ---------------- Queue: prelude -> fugue ----------------
  await page.goto(BASE + '#/pair/4/prelude');
  await page.waitForFunction(() => document.getElementById('audio').readyState >= 1);
  await page.click('[data-queue="pair"]');
  await page.click('.player-panel .play-btn');
  await page.waitForFunction(() => !document.getElementById('audio').paused);
  // over a real network the length is not known the instant playback starts
  await page.waitForFunction(() => isFinite(document.getElementById('audio').duration), null, { timeout: 30000 });
  await page.evaluate(() => { const a = document.getElementById('audio'); a.currentTime = a.duration - 0.6; });
  const advanced = await page.waitForFunction(() => location.hash === '#/pair/4/fugue' && /fugue\.mp3|^blob:/.test(document.getElementById('audio').src) && !document.getElementById('audio').paused, null, { timeout: 15000 }).then(() => true).catch(() => false);
  ok('play-through: prelude continues into the fugue automatically', advanced, await page.evaluate(() => ({ hash: location.hash, src: document.getElementById('audio').src })));
  await page.evaluate(() => document.getElementById('audio').pause());

  // ---------------- Earlier version ----------------
  await page.goto(BASE + '#/pair/15/fugue?v=earlier');
  await page.waitForFunction(() => /archive-n-plus-1|^blob:/.test(document.getElementById('audio').src) && document.getElementById('audio').readyState >= 1, null, { timeout: 15000 }).catch(() => {});
  const early = await page.evaluate(() => ({ src: document.getElementById('audio').src, roll: !document.querySelector('canvas.roll').hidden, about: document.querySelector('.about h2').textContent, srcs: [...document.querySelectorAll('[data-src]')].map(b => b.textContent) }));
  ok('earlier version: its MP3s, piano roll and notes', early.roll && /earlier/.test(early.about) && early.srcs.length >= 3, early);
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${SHOTS}/t-earlier-390.png` });

  // ---------------- Möbius ----------------
  await page.goto(BASE + '#/extras/mobius');
  await page.waitForSelector('video');
  const vid = await page.evaluate(() => new Promise(res => {
    const v = document.querySelector('video');
    const done = () => res({ readyState: v.readyState, duration: v.duration, error: v.error && v.error.code, w: v.videoWidth, h: v.videoHeight });
    if (v.readyState >= 1) return done();
    v.addEventListener('loadedmetadata', done); v.addEventListener('error', done); setTimeout(done, 15000);
  }));
  ok('Möbius video element loads (metadata)', vid.readyState >= 1 && vid.duration > 100, vid);
  const mob = await page.evaluate(() => ({ src: document.getElementById('audio').src, chosen: (document.querySelector('[data-src][aria-checked="true"]') || {}).textContent, map: (() => { const i = document.querySelector('img.figure'); return i && i.complete && i.naturalWidth; })(), strip: document.querySelectorAll('.tile').length }));
  ok('Möbius: walking render is the default, walk map and strip shown', /Walking/.test(mob.chosen) && mob.strip > 0, mob);
  ok('Möbius: no horizontal scroll at 390x844', await noHScroll(page));
  await page.screenshot({ path: `${SHOTS}/t-mobius-390.png`, fullPage: true });

  // ---------------- The Möbius strip (from Ink & Air) follows whatever plays ----------------
  // (The strip is drawn only while it is on screen: keep it in view.)
  const ribbonBar = () => page.evaluate(() => { const c = document.querySelector('canvas.ribbon'); return c && c.dataset.bar ? +c.dataset.bar : null; });
  await page.evaluate(() => { window.scrollTo(0, 0); document.querySelector('canvas.ribbon').scrollIntoView({ block: 'start' }); });
  await page.waitForFunction(() => { const c = document.querySelector('canvas.ribbon'); return c && c.dataset.bar; }, null, { timeout: 20000 });
  const rib0 = await page.evaluate(() => {
    const c = document.querySelector('canvas.ribbon'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data;
    const seen = new Set(); for (let k = 0; k < d.length; k += 4 * 97) seen.add((d[k] >> 4) + ',' + (d[k + 1] >> 4) + ',' + (d[k + 2] >> 4));
    return { w: c.width, h: c.height, colours: seen.size, labs: document.querySelector('.ribbon-host figcaption').textContent };
  });
  ok('Möbius strip renders (an engraved, lit picture) with the Ink & Air credit', rib0.w > 200 && rib0.h > 100 && rib0.colours > 40 && /Ink & Air edition by OpenAI Codex/.test(rib0.labs), rib0);
  await page.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
  await page.evaluate(() => document.querySelector('canvas.ribbon').scrollIntoView({ block: 'start' }));
  await page.evaluate(() => { document.getElementById('audio').currentTime = 60; });   // the walk at 60 s = quarter 60 = bar 16
  await page.waitForFunction(() => Math.abs(+document.querySelector('canvas.ribbon').dataset.bar - 16) < 0.05, null, { timeout: 8000 }).catch(() => {});
  const ribWalk = await ribbonBar();
  ok('Möbius strip follows the walk MP3 (60 s → bar 16)', Math.abs(ribWalk - 16) < 0.05, ribWalk);
  // The video (a static server without Range requests cannot seek it): play it muted and fast past its
  // 8-second title, pause, and the strip must show the walk at the video's time.
  const vid1 = await page.evaluate(async () => {
    document.querySelector('canvas.ribbon').scrollIntoView({ block: 'start' });
    const v = document.querySelector('video'); v.muted = true; v.playbackRate = 8;
    try { await v.play(); } catch (e) { return { err: String(e) }; }
    const t0 = Date.now(); while (v.currentTime < 14 && Date.now() - t0 < 8000) await new Promise(r => setTimeout(r, 50));
    v.pause(); await new Promise(r => setTimeout(r, 300));
    return { ct: v.currentTime, bar: +document.querySelector('canvas.ribbon').dataset.bar, audioPaused: document.getElementById('audio').paused };
  });
  ok('Möbius strip follows the video (its walk starts after the 8-s title)', vid1.ct > 9 && Math.abs(vid1.bar - (1 + (vid1.ct - 8) / 4)) < 0.05 && vid1.audioPaused, vid1);
  await page.click('[data-src="synth"]');
  await page.waitForSelector('.synth-panel:not([hidden])');
  await page.evaluate(() => document.querySelector('canvas.ribbon').scrollIntoView({ block: 'start' }));
  await page.click('.player-panel .play-btn');
  await page.waitForTimeout(300);
  const ribS0 = await ribbonBar();
  await page.waitForTimeout(2000);
  const ribS1 = await ribbonBar();
  await page.click('.player-panel .play-btn');
  ok('Möbius strip follows the live synth as it plays', ribS1 > ribS0 + 0.2 && Math.abs(ribS0 - 16) < 0.5, { ribS0, ribS1 });
  await page.screenshot({ path: `${SHOTS}/t-mobius-ribbon-390.png` });
  await page.click('[data-src="walk"]');
  await page.evaluate(() => document.getElementById('audio').pause());

  // ---------------- Theatre (from Ink & Air): frames change with time ----------------
  await page.goto(BASE + '#/pair/7/fugue');
  await page.waitForSelector('[data-mode="theatre"]');
  await page.click('[data-mode="theatre"]');
  await page.waitForFunction(() => { const c = document.querySelector('canvas.theatre'); return c && !c.hidden && c.dataset.t; }, null, { timeout: 15000 });
  await page.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
  const frameSig = () => page.evaluate(() => { const c = document.querySelector('canvas.theatre'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let h = 0; for (let k = 0; k < d.length; k += 4 * 31) h = (h * 31 + d[k] + 7 * d[k + 1] + 13 * d[k + 2]) >>> 0; return { t: +c.dataset.t, h, w: c.width, hh: c.height }; });
  await page.evaluate(() => { document.getElementById('audio').currentTime = 30; });
  await page.waitForFunction(() => Math.abs(+document.querySelector('canvas.theatre').dataset.t - 30) < 0.1, null, { timeout: 8000 }).catch(() => {});
  const th1 = await frameSig();
  await page.evaluate(() => { document.getElementById('audio').currentTime = 75; });
  await page.waitForFunction(() => Math.abs(+document.querySelector('canvas.theatre').dataset.t - 75) < 0.1, null, { timeout: 8000 }).catch(() => {});
  const th2 = await frameSig();
  await page.evaluate(() => { document.getElementById('audio').currentTime = 30; });
  await page.waitForFunction(() => Math.abs(+document.querySelector('canvas.theatre').dataset.t - 30) < 0.1, null, { timeout: 8000 }).catch(() => {});
  const th3 = await frameSig();
  ok('Theatre draws a picture that changes with time, and is the same picture at the same time', Math.abs(th1.t - 30) < 0.1 && Math.abs(th2.t - 75) < 0.1 && th1.h !== th2.h && th1.h === th3.h && Math.abs(th1.w / th1.hh - 16 / 9) < 0.02, { th1, th2, th3 });
  await page.screenshot({ path: `${SHOTS}/t-theatre-390.png` });
  await page.keyboard.press('v');
  const afterV = await page.getAttribute('.score-tools [aria-pressed="true"]', 'data-mode');
  ok('V cycles the view (Theatre → Score)', afterV === 'strip', afterV);

  // ---------------- Listen for: cues seek ----------------
  await page.goto(BASE + '#/pair/15/fugue');
  await page.waitForSelector('.cues .cue');
  await page.click('[data-tool="cues"]');
  await page.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
  const cueInfo = await page.evaluate(() => { const b = document.querySelectorAll('.cues .cue')[6]; return { q: +b.dataset.q, stamp: b.querySelector('.stamp').textContent, n: document.querySelectorAll('.cues .cue').length, marks: document.querySelectorAll('.cues .cue.mark').length }; });
  await page.click('.cues li:nth-child(7) .cue');
  await page.waitForFunction(q => Math.abs(+document.querySelector('.score-frame').dataset.q - q) < 0.15, cueInfo.q, { timeout: 8000 }).catch(() => {});
  const cueAfter = await page.evaluate(() => ({ q: +document.querySelector('.score-frame').dataset.q, now: (document.querySelector('.cue.now') || {}).dataset, playing: !document.getElementById('audio').paused }));
  ok('Listen for: markers and subject entries listed with times; a cue seeks there and plays', cueInfo.n > 20 && cueInfo.marks > 3 && /^\d+:\d\d$/.test(cueInfo.stamp) && Math.abs(cueAfter.q - cueInfo.q) < 0.15 && cueAfter.playing, { cueInfo, cueAfter });

  // ---------------- Loop A–B and saved passages ----------------
  await page.click('[data-tool="loop"]');
  await page.click('h1');
  await page.keyboard.press('r');
  await page.waitForFunction(() => document.querySelector('.loop-state').dataset.a != null);
  const loop = await page.evaluate(() => ({ a: +document.querySelector('.loop-state').dataset.a, b: +document.querySelector('.loop-state').dataset.b, text: document.querySelector('.loop-state').textContent, band: !document.querySelector('.loop-band').hidden }));
  ok('R loops four bars from here (shown in the Loop tab and on the score)', loop.b - loop.a === 16 && /Looping bars/.test(loop.text) && loop.band, loop);
  // Jump (paused) to just before the loop's end, then play: playback must come round to its start.
  await page.evaluate(async ({ b }) => {
    const au = document.getElementById('audio'), f = document.querySelector('.score-frame');
    au.pause(); await new Promise(r => setTimeout(r, 100));
    let lo = 0, hi = au.duration;
    for (let k = 0; k < 24; k++) { const mid = (lo + hi) / 2; au.currentTime = mid; await new Promise(r => setTimeout(r, 50)); if (+f.dataset.q < b - 0.8) lo = mid; else hi = mid; }
    au.currentTime = lo; await new Promise(r => setTimeout(r, 100)); au.play();
  }, loop);
  await page.waitForTimeout(2500);
  const looped = await page.evaluate(() => ({ q: +document.querySelector('.score-frame').dataset.q, playing: !document.getElementById('audio').paused }));
  ok('a loop comes round: playback crossing its end returns to its start', looped.playing && looped.q >= loop.a - 0.1 && looped.q < loop.a + 4, { looped, loop });
  await page.click('[data-bm="save"]');
  const bms = await page.evaluate(() => JSON.parse(localStorage.getItem('wtc:bookmarks') || '[]'));
  ok('Save this passage keeps the loop (localStorage)', bms.length === 1 && bms[0].id === 'fugue-15' && bms[0].a === loop.a && bms[0].b === loop.b, bms);
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('[data-bm="export"]')]);
  const exported = JSON.parse(require('fs').readFileSync(await dl.path(), 'utf8'));
  ok('bookmarks export to a JSON file', dl.suggestedFilename() === 'clavier-passages.json' && exported.passages.length === 1, exported);
  await page.setInputFiles('.bm-file', { name: 'p.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify({ passages: [{ id: 'fugue-1', v: 'current', a: 8, b: 24 }, { id: 'nope', v: 'current', a: 0, b: 4 }, { id: 'fugue-15', v: 'current', a: loop.a, b: loop.b }] })) });
  await page.waitForFunction(() => /Imported/.test(document.querySelector('.bm-note').textContent));
  const imp = await page.evaluate(() => ({ note: document.querySelector('.bm-note').textContent, n: document.querySelectorAll('.bookmarks .bm-go').length }));
  ok('bookmarks import: new passages added, unknown and duplicate ones left out', imp.n === 2 && /Imported 1 passage \(1 not recognised\)/.test(imp.note), imp);
  await page.screenshot({ path: `${SHOTS}/t-loop-390.png` });
  await page.click('.bookmarks li:first-child .bm-go');   // the imported passage in Fugue I
  await page.waitForFunction(() => location.hash === '#/pair/1/fugue' && document.querySelector('.loop-state') && document.querySelector('.loop-state').dataset.a === '8', null, { timeout: 10000 }).catch(() => {});
  const restoredBm = await page.evaluate(() => ({ hash: location.hash, a: (document.querySelector('.loop-state') || { dataset: {} }).dataset.a, b: (document.querySelector('.loop-state') || { dataset: {} }).dataset.b }));
  ok('a saved passage opens its piece with its loop', restoredBm.hash === '#/pair/1/fugue' && restoredBm.a === '8' && restoredBm.b === '24', restoredBm);
  await page.click('h1');
  await page.keyboard.press('r');   // R again clears the loop
  await page.waitForFunction(() => document.querySelector('.loop-state').dataset.a == null);
  await page.evaluate(() => document.getElementById('audio').pause());

  // ---------------- Find a tune ----------------
  await page.goto(BASE + '#/pair/1/fugue');
  await page.waitForSelector('[data-tool="find"]');
  await page.click('[data-tool="find"]');
  await page.selectOption('.find-preset', 'subject');
  await page.waitForFunction(() => /match/.test(document.querySelector('.find-status').textContent));
  const f1 = await page.evaluate(() => ({ status: document.querySelector('.find-status').textContent, hits: [...document.querySelectorAll('.hit')].map(b => ({ q: +b.dataset.q, text: b.textContent })) }));
  const subjEntries = await page.evaluate(() => fetch('scores/fugue-1.json').then(r => r.json()).then(s => s.entries.map(e => e[1])));
  const hitQs = f1.hits.map(h => h.q);
  ok('Find a tune finds the subject of Fugue I (its own first entry, and more)', f1.hits.length >= 8 && hitQs.includes(subjEntries[0]) && f1.hits.filter(h => /direct/.test(h.text)).length >= 6, { status: f1.status, first: f1.hits.slice(0, 3), entry0: subjEntries[0] });
  await page.click('.hit >> nth=2');
  await page.waitForTimeout(800);
  const hitQ = await page.evaluate(() => +document.querySelector('.score-frame').dataset.q);
  ok('a match seeks there', Math.abs(hitQ - (hitQs[2] - 0.5)) < 0.3 || hitQ > hitQs[2] - 0.6, { hitQ, want: hitQs[2] - 0.5 });
  await page.evaluate(() => { const a = document.getElementById('audio'); a.pause(); });
  await page.fill('.find-text', 'C5 Eb5 G5 Ab5 B4');
  await page.check('.find-cycle');
  await page.waitForFunction(() => /in the cycle/.test(document.querySelector('.find-status').textContent), null, { timeout: 30000 });
  const roy = await page.evaluate(() => ({ status: document.querySelector('.find-status').textContent, pieces: [...new Set([...document.querySelectorAll('.hit')].map(b => b.dataset.piece))] }));
  ok('typed notes, whole cycle: the Royal Theme head turns up in the Möbius quartet', roy.pieces.includes('mobius'), roy);
  ok('Find a tune: no horizontal scroll at 390', await noHScroll(page));
  await page.screenshot({ path: `${SHOTS}/t-find-390.png` });

  // ---------------- Voice levels and Export WAV (live synth) ----------------
  await page.goto(BASE + '#/pair/12/prelude?src=synth');
  await page.waitForSelector('.synth-panel:not([hidden])');
  const nlev = await page.evaluate(() => document.querySelectorAll('.vlevel').length);
  await page.click('[data-tool="loop"]');
  await page.click('[data-loop="bars"]');
  await page.waitForFunction(() => document.querySelector('.loop-state').dataset.a != null);
  await page.click('.player-panel .play-btn');   // pause
  await page.click('[data-export="loop"]');
  await page.waitForSelector('.export-link:not([hidden])', { timeout: 60000 });
  const wav = await page.evaluate(async () => {
    const a = document.querySelector('.export-link'), buf = await (await fetch(a.href)).arrayBuffer(), v = new DataView(buf);
    const L = document.querySelector('.loop-state').dataset;
    let peak = 0; for (let k = 44; k < buf.byteLength; k += 2) peak = Math.max(peak, Math.abs(v.getInt16(k, true)));
    return { name: a.download, riff: String.fromCharCode(...new Uint8Array(buf, 0, 4)), ch: v.getUint16(22, true), rate: v.getUint32(24, true), bits: v.getUint16(34, true), frames: v.getUint32(40, true) / 4, bytes: buf.byteLength, peak, a: +L.a, b: +L.b };
  });
  const loopSec = await page.evaluate(({ a, b }) => fetch('scores/prelude-12.json').then(r => r.json()).then(s => { const bpm = (s.tmap[0] || [0, s.bpm])[1]; return (b - a) * 60 / bpm; }), wav);
  ok('Export WAV of the loop: 44.1 kHz 16-bit stereo, the loop’s length, not silent', wav.riff === 'RIFF' && wav.ch === 2 && wav.rate === 44100 && wav.bits === 16 && Math.abs(wav.frames / 44100 - loopSec) < 0.25 && wav.peak > 500 && /\.wav$/.test(wav.name), { wav, loopSec });
  for (let i = 0; i < nlev; i++) await page.evaluate(i => { const r = document.querySelector(`[data-level="${i}"]`); r.value = 0; r.dispatchEvent(new Event('input', { bubbles: true })); }, i);
  const lv = await page.evaluate(() => JSON.parse(localStorage.getItem('wtc:lvl:prelude-12:current') || 'null'));
  await page.click('[data-export="loop"]');
  await page.waitForFunction(() => /did not work/.test(document.querySelector('.export-note').textContent), null, { timeout: 60000 }).catch(() => {});
  const silentNote = await page.textContent('.export-note');
  ok('per-voice levels: kept for the movement, and they reach the export (all at 0: nothing to render)', nlev === 3 && lv && Object.keys(lv).length === 3 && /nothing sounds/.test(silentNote), { nlev, lv, silentNote });
  for (let i = 0; i < nlev; i++) await page.evaluate(i => { const r = document.querySelector(`[data-level="${i}"]`); r.value = 100; r.dispatchEvent(new Event('input', { bubbles: true })); }, i);
  await page.screenshot({ path: `${SHOTS}/t-synth-tools-390.png`, fullPage: true });
  await page.click('[data-src="piano"]');

  // ---------------- No clock: the tempo map (Fugue XV's renders with their clocks taken away) ----------------
  {
    const nctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    await nctx.route('**/catalog.json', async route => {
      const r = await route.fetch(); const cat = await r.json();
      cat.pieces['fugue-15'].audio.forEach(e => { delete e.clock; });
      await route.fulfill({ response: r, json: cat });
    });
    const np = await nctx.newPage();
    np.on('pageerror', e => consoleErrors.push(`${np.url()} :: pageerror ${e.message}`));
    await np.goto(BASE + '#/pair/15/fugue?src=piano');
    await np.waitForSelector('.score-frame .tile');
    await np.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
    await np.evaluate(() => { document.getElementById('audio').currentTime = 60; });
    await np.waitForFunction(() => /bar 19 · 1:00/.test(document.querySelector('.clock').textContent), null, { timeout: 10000 }).catch(() => {});
    await np.waitForTimeout(300);
    const s0 = await np.evaluate(() => ({ tr: document.querySelector('.strip-track').style.transform, clock: document.querySelector('.clock').textContent }));
    const tx0 = parseFloat((s0.tr.match(/translate3d\(([-\d.]+)px/) || [])[1]);
    ok('without a clock the tempo map maps the MP3 (tx -8700.6, bar 19 at 60 s)', Math.abs(tx0 - (-8700.6)) < 1.5 && /bar 19/.test(s0.clock), s0);
    await nctx.close();
  }

  // ---------------- Rubato clock (a synthetic clock on Fugue XV's piano render) ----------------
  {
    const S = []; for (let k = 0; k <= 440; k++) S.push(1 + 0.25 * k + 0.3 * Math.sin(k / 10));   // audio s at each half quarter
    const sOf = q => { const x = q * 2, k = Math.floor(x); return S[k] + (S[k + 1] - S[k]) * (x - k); };
    const cctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    await cctx.route('**/catalog.json', async route => {
      const r = await route.fetch(); const cat = await r.json();
      cat.pieces['fugue-15'].audio.forEach(e => { delete e.clock; });
      cat.pieces['fugue-15'].audio.find(e => e.kind === 'piano').clock = 'test/fugue-15.clock.json';
      await route.fulfill({ response: r, json: cat });
    });
    await cctx.route('**/test/fugue-15.clock.json', route => route.fulfill({ json: { step_quarters: 0.5, seconds: S } }));
    const cp = await cctx.newPage();
    cp.on('console', m => { if (m.type() === 'error') consoleErrors.push(`${cp.url()} :: ${m.text()}`); });
    cp.on('pageerror', e => consoleErrors.push(`${cp.url()} :: pageerror ${e.message}`));
    await cp.goto(BASE + '#/pair/15/fugue?src=piano');
    await cp.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
    const hint = await cp.textContent('.hint');
    await cp.evaluate(t => { document.getElementById('audio').currentTime = t; }, S[200]);
    await cp.waitForFunction(() => Math.abs(+document.querySelector('.score-frame').dataset.q - 100) < 0.05, null, { timeout: 8000 }).catch(() => {});
    const ck1 = await cp.evaluate(() => ({ q: +document.querySelector('.score-frame').dataset.q, clock: document.querySelector('.clock').textContent }));
    ok('rubato clock: audio time maps to score time through it (playhead, bar)', /rubato/.test(hint) && Math.abs(ck1.q - 100) < 0.05 && /^bar 26 /.test(ck1.clock), { hint, ck1 });
    const c7 = await cp.evaluate(() => { const b = document.querySelectorAll('.cues .cue')[6]; return { q: +b.dataset.q, stamp: b.querySelector('.stamp').textContent }; });
    await cp.click('.cues li:nth-child(7) .cue');
    await cp.waitForTimeout(600);
    const ck2 = await cp.evaluate(() => { const a = document.getElementById('audio'); a.pause(); return a.currentTime; });
    const fmtS = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
    ok('rubato clock: a cue seeks the MP3 to the clock’s time, and its time stamp is the clock’s', ck2 >= sOf(c7.q) - 0.05 && ck2 < sOf(c7.q) + 0.8 && c7.stamp === fmtS(sOf(c7.q)), { c7, ck2, want: sOf(c7.q) });
    await cp.evaluate(t => { document.getElementById('audio').currentTime = t; }, sOf(120));
    await cp.click('[data-mode="theatre"]');
    await cp.waitForFunction(() => { const c = document.querySelector('canvas.theatre'); return c && c.dataset.t; }, null, { timeout: 15000 });
    await cp.waitForFunction(t => Math.abs(+document.querySelector('canvas.theatre').dataset.t - t) < 0.05, sOf(120), { timeout: 8000 }).catch(() => {});
    const ck3 = await cp.evaluate(() => ({ t: +document.querySelector('canvas.theatre').dataset.t, q: +document.querySelector('.score-frame').dataset.q }));
    ok('rubato clock: the Theatre runs on the recording’s time', Math.abs(ck3.t - sOf(120)) < 0.05 && Math.abs(ck3.q - 120) < 0.05, { ck3, want: sOf(120) });
    await cp.click('[data-mode="strip"]');
    await cp.click('[data-src="equal"]');
    await cp.waitForTimeout(800);
    const ck4 = await cp.evaluate(() => ({ q: +document.querySelector('.score-frame').dataset.q, hint: document.querySelector('.hint').hidden }));
    ok('rubato clock: switching to a render without one keeps the score position (tempo map again)', Math.abs(ck4.q - 120) < 0.3, ck4);
    await cctx.close();
  }

  // ---------------- No horizontal scroll on every page ----------------
  const routes = ['#/', '#/guide', '#/appendix/contrapunctus-permutationum', '#/appendix/table-canon', '#/pair/24/fugue', '#/pair/1/prelude', '#/pair/9/prelude-tempered', '#/pair/23/fugue', '#/pair/20/fugue?v=earlier', '#/pair/7/fugue?v=earlier', '#/nope'];
  const wide = [];
  for (const r of routes) {
    await page.goto(BASE + r);
    await page.waitForTimeout(700);
    if (!(await noHScroll(page))) wide.push(r);
  }
  // Open every details element on a piece page (notes rendered from Markdown with tables).
  await page.goto(BASE + '#/pair/23/fugue');
  await page.waitForSelector('.fullnotes');
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  await page.waitForTimeout(800);
  if (!(await noHScroll(page))) wide.push('#/pair/23/fugue (notes open)');
  await page.goto(BASE + '#/guide');
  await page.waitForSelector('.guide table');
  if (!(await noHScroll(page))) wide.push('#/guide (loaded)');
  await page.screenshot({ path: `${SHOTS}/t-guide-390.png` });
  ok('no horizontal scroll at 390x844 on any page', wide.length === 0, wide);

  // Every pair page loads its strip (no missing strips).
  const missing = [];
  for (let n = 1; n <= 24; n++) for (const m of ['prelude', 'fugue']) {
    await page.goto(BASE + `#/pair/${n}/${m}`);
    const has = await page.waitForSelector('.score-frame .tile', { timeout: 8000 }).then(() => true).catch(() => false);
    if (!has) missing.push(`${n}/${m}`);
  }
  ok('every movement shows its engraved strip', missing.length === 0, missing);

  // ---------------- Desktop, dark ----------------
  const dpage = await newPage({ viewport: { width: 1280, height: 860 }, colorScheme: 'dark' });
  await dpage.goto(BASE + '#/pair/24/fugue');
  await dpage.waitForSelector('.score-frame .tile');
  await dpage.waitForFunction(() => { const a = document.getElementById('audio'); return a.seekable.length && a.seekable.end(0) > 100 && a.readyState >= 1; }, null, { timeout: 15000 });
  await dpage.evaluate(() => { document.getElementById('audio').currentTime = 150; });
  await dpage.waitForTimeout(1200);
  await dpage.screenshot({ path: `${SHOTS}/t-fugue24-desktop-dark.png` });
  await dpage.goto(BASE + '#/');
  await dpage.waitForSelector('.pair-card');
  await dpage.screenshot({ path: `${SHOTS}/t-home-desktop-dark.png`, fullPage: true });

  ok('no console errors anywhere', consoleErrors.length === 0, consoleErrors);
  ok('no failed requests', failed.length === 0, failed);
  await browser.close();
  const bad = results.filter(r => !r.ok);
  console.log(`\n${results.length - bad.length}/${results.length} checks passed`);
  process.exit(bad.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
