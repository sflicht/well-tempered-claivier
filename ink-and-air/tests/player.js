// Loaded in a test copy, after the player's own script. Assertions deliberately
// inspect the score and audio graph in addition to the visible controls.
(() => {
  'use strict';
  const launch = document.createElement('button');
  launch.id = 'checks';
  launch.style.cssText = 'position:fixed;top:8px;left:8px;z-index:9999;max-width:92vw;white-space:normal;background:#fcf1db;color:#142329;padding:12px;border:1px solid';
  launch.textContent = 'Run checks (plays sound)';
  document.body.append(launch);

  const errors = [], results = [];
  window.addEventListener('error', e => errors.push(e.message));
  window.addEventListener('unhandledrejection', e => errors.push(String(e.reason)));
  const report = (state, text) => {
    launch.dataset.status = state;
    launch.textContent = text;
    console.log(text);
  };
  const click = id => $(id).click();
  const hit = selector => document.querySelector(selector).click();
  function change(el, value, event = 'change') {
    el.value = value;
    el.dispatchEvent(new Event(event, {bubbles:true}));
  }
  function seek(fraction) {
    change($('seek'), fraction * 10000, 'input');
    $('seek').dispatchEvent(new Event('change'));
  }
  const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
  function check(name, ok) {
    if (errors.length) throw Error(errors[0]);
    if (!ok) throw Error(name);
    results.push(name);
    report('running', results.length + ' passed · ' + name);
  }
  async function until(name, predicate) {
    const deadline = performance.now() + 8000;
    while (!predicate()) {
      if (errors.length || performance.now() > deadline) check(name, false);
      await wait(35);
    }
    check(name, true);
  }
  function signal() {
    const samples = new Float32Array(band.analyser.fftSize);
    band.analyser.getFloatTimeDomainData(samples);
    return samples.every(Number.isFinite) && samples.some(x => Math.abs(x) > 0.0001);
  }
  const live = () => !studio && playing() && band.ac.state === 'running' && signal();
  const recorded = () => studio && playing() && record.readyState >= 2 && !record.seeking;
  const restoreFirst = () => hit('#annotations div:nth-child(2) button');

  async function transport() {
    check('Opening state', poster && !playing() && track.no === 1 && studio === hasRecords);
    band.context();  // Unlock Web Audio during the click, even on an album run.
    click('begin');
    await until('Playback advances', () => now() > .15 && (hasRecords ? recorded() : live()));
    click('play');
    seek(.8);
    check('Paused seek into the fugue', !playing() && shown === 1 && Math.abs(now()/track.seconds-.8) < .01);
    click('play');
    seek(.23);
    await until('Running seek into the prelude', () => shown === 0 && playing() && Math.abs(now()/track.seconds-.23) < .02);
    click('fug');
    click('mixer');
    if (hasRecords) {
      await until('Fugue recording', () => recorded() && record.currentTime > track.cut);
      change(document.querySelector('#desk select'), 2);
      await until('First edit switches to Live', () => live() && band.colour === 2 && document.querySelector('#desk select').value === '2');
      click('reset');
      change($('sound'), 'studio');
      await until('Studio takes over from Live', () => recorded() && band.paused && record.currentTime > track.cut);
    }
    click('Parts');
    hit('#desk0 .solo');
    await until('Solo emits live sound', () => live() && focus === 0 && band.factor(part,1) === 0);
    change($('speed'), .5);
    click('loop');
    check('Four-bar loop', loop && loop[0] >= track.cut && loop[1] > loop[0]);
    await until('Progress at half speed', () => band.speed === .5 && now() > loop[0]+.44);
    click('right');
    check('Trim the loop', loop[1]-loop[0] > .35 && loop[1]-loop[0] < 2);
    let prior = now();
    await until('Clock wraps at loop end', () => {
      const t = now(), wrapped = t < prior-.15 && t >= loop[0]-.01;
      prior = t;
      return wrapped;
    });
    click('save');
    check('Save passage', valid(bookmarks[0]) && bookmarks[0].seats[0].solo && bookmarks[0].loop);
    click('reset');
    change($('speed'), 1);
    click('Theatre');
    click('next');
    check('Next clears loop', track.no === 2 && !loop);
    restoreFirst();
    check('Restore mix, view, speed and loop', track.no === 1 && focus === 0 && band.seat(part,0).solo &&
      view === 'Parts' && band.speed === .5 && +$('speed').value === .5 && loop);
    click('resetLoop');
    click('reset');
    change($('speed'), 1);
    click('play');
    check('Pause', !playing());
  }

  function pictures() {
    const thumbnail = document.createElement('canvas');
    thumbnail.width = 64;
    thumbnail.height = 36;
    const ctx = thumbnail.getContext('2d'), frames = new Set();
    for (const [i,name] of ['Theatre','Atlas','Roll','Parts'].entries()) {
      click(name);
      ctx.drawImage($('canvas'), 0,0,64,36);
      frames.add(thumbnail.toDataURL());
      check(name + ' renders a distinct frame', view === name && frames.size === i+1);
    }
    const tap = (x,y) => {
      const r = $('canvas').getBoundingClientRect();
      $('canvas').dispatchEvent(new MouseEvent('click', {bubbles:true,
        clientX:r.left + x*r.width/1440, clientY:r.top + y*r.height/810}));
    };
    const n = part.voices.length, y = 404-(n-1)*.5*Math.min(96,554/n);
    tap(675,y);
    check('Tap the first voice', focus === 0 && tab === 'mixer');
    tap(675,y);
    click('Roll');
    const e = part.e.find(a => a[0] >= local() && a[0] < local()+5);
    tap(578+((e[0]+e[1])/2-local())*1190/18, 666-(e[2]-part.lo+2)/(part.hi-part.lo+4)*513);
    check('Tap a note', focus === e[4] && !playing());
    const beat = Theatre.at(local(), part.b);
    document.body.dispatchEvent(new KeyboardEvent('keydown', {key:'i',bubbles:true}));
    check('Keyboard switches edition at the same beat', ed === 'ink' && shown === 1 && Math.abs(Theatre.at(local(),part.b)-beat) < .1);
    click('air');
  }

  async function tune() {
    click('find');
    change($('preset'), 0);
    const i = found.findIndex(r => r.tr.no === 24 && r.j === 1);
    check('Fugue I returns in XXIV', i >= 0 && found.some(r => r.tr.no === 1 && r.j === 1));
    const voice = found[i].voice;
    $('results').querySelectorAll('button')[i].click();
    await until('Loop the matching voice', () => track.no === 24 && shown === 1 && view === 'Roll' && loop && focus === voice && live());
    click('save');
    click('ink');
    check('Ink search', found.length && found.every(r => r.m.ed === 'ink'));
    restoreFirst();
    check('Restore Air search', ed === 'air' && found.length && found.every(r => r.m.ed === ed) && $('matches').textContent.includes('air'));
    click('clear');
    for (const title of ['C4','D4','E4']) hit('#keys button[title="'+title+'"]');
    check('Piano search', query.join() === '60,62,64' && found.length > 75);
    $('results').lastChild.click();
    check('More matches', $('results').querySelectorAll('button').length > 75);
    click('reverse');
    click('inverse');
    check('Retrograde filter', found.some(r => r.kind.trim() === 'Backwards') && !found.some(r => r.kind.includes('Inverted')));
    click('clear');
  }

  async function programmes() {
    click('home');
    click('start');
    await until('Highlights', () => live() && mode === 'highlights' && queue.length === 13 && idx === 0);
    seek(.98);
    await until('Advance to the second highlight', () => idx === 1 && track.no === 11 && playing());
    click('entries');
    hit('#annotations button');
    check('Jump to an entry', mode === 'cycle' && view === 'Parts' && focus >= 0);
    change($('program'), 'lab');
    check('Listening experiments', mode === 'lab' && queue.length === 11 && !studio);
    for (let i = 0; i < queue.length; i++) {
      click('rec'+i);
      const q = queue[i];
      click('variant');
      await until('Experiment '+(i+1), () => idx === i && playing() && now() > cut()[0]+.06 &&
        labAlt && band.tuning === (q[9] || 'written') && part.voices.every((_,j) =>
          band.seat(part,j).solo === !!q[7]?.includes(j) && band.seat(part,j).mute === !!q[8]?.includes(j)));
      click('whole');
      await until('Full ensemble '+(i+1), () => playing() && now() > cut()[0]+.06 && !custom &&
        !labAlt && band.tuning === 'written' && part.voices.every((_,j) => !band.seat(part,j).mute && !band.seat(part,j).solo));
    }
  }

  async function garden() {
    click('garden');
    await until('Garden opening', () => track.no === 30 && track.path === '011' && $('ink').disabled && live());
    const origin = band.origin;
    click('path01');
    click('path10');
    click('path20');
    check('Future choices keep the audio clock', track.path === '100' && band.origin === origin && band.track === track && band.events.length === part.e.length);
    seek(.86);
    await until('Move beyond the forks', () => now() > 60 && live());
    for (const [id, route, beat] of [['path21','101',72],['path11','111',48],['path00','011',24]]) {
      click(id);
      check('Revisit fork at beat '+beat, track.path === route && playing() && Math.abs(now()-Theatre.when(beat,part.b)) < 1.5);
    }
    click('play');
    click('path10');
    check('Choose while paused', track.path === '001' && !playing() && band.track === track);
    click('play');
    if (hasRecords) {
      change($('sound'), 'studio');
      await until('Recorded route', () => recorded() && record.src.endsWith('garden/001.mp3'));
    }
    click('save');
    click('path20');
    click('prev');
    restoreFirst();
    await until('Restore the chosen route and source', () => track.path === '001' && part.forks.join('') === '001' && (hasRecords ? recorded() : live()));
  }

  async function fiveWindows() {
    click('mixer');
    check('Air and Ink catalogues', library.air.length === 31 && library.ink.length === 28 && !$('choirs'));
    click('next');
    check('Five Windows', track.no === 31 && part.voices.length === 25 &&
      Array.from(document.querySelectorAll('#choirs>button'), b => b.textContent).join() === 'Sun,Birds,Rain,Vines,Stars');
    if (hasRecords) {
      if (!studio) change($('sound'), 'studio');
      await until('Recorded choirs', () => recorded() && record.src.endsWith('air/31.mp3'));
    }
    const selected = (...groups) => part.voices.every((_,i) =>
      band.seat(part,i).solo === groups.includes(Math.floor(i/5)));
    click('choir0');
    click('choir3');
    check('Combine Sun and Vines', !studio && playing() && selected(0,3) && band.factor(part,8) === 0);
    click('play');
    hit('#desk4 .mute');
    check('Individual mute breaks a choir solo', $('choir0').getAttribute('aria-pressed') === 'mixed' && band.factor(part,4) === 0);
    click('choir0');
    click('choir3');
    check('Complete a partial choir and release another', selected(0) && !playing() && !band.seat(part,4).mute);
    click('choir1');
    click('choir2');
    click('choir4');
    hit('#desk16 .mute');
    click('save');
    hit('#choirs .link');
    check('Clear solos preserves mutes', selected() && band.seat(part,16).mute);
    restoreFirst();
    check('Restore four choirs from a bookmark', selected(0,1,2,4) &&
      document.querySelectorAll('#choirs>button[aria-pressed=true]').length === 4);
    click('reset');
    check('Return to all 25 voices', selected() && part.voices.every((_,i) => band.factor(part,i) === 1));
    click('prev');
    check('Leave Five Windows', track.no === 30 && !$('choirs'));
  }

  launch.onclick = async () => {
    launch.onclick = null;
    report('running', 'Running checks…');
    try {
      await transport();
      pictures();
      await tune();
      await programmes();
      await garden();
      await fiveWindows();
      check('No uncaught errors', !errors.length);
      report('passed', 'Passed all '+results.length+' checks · '+(hasRecords?'Album':'Live'));
    } catch (e) {
      report('failed', 'Failed after '+results.length+' checks · '+e.message);
      console.error(e);
    } finally {
      if (typeof halt === 'function') halt();
      try { localStorage.removeItem('inkandair.tests.passages'); } catch {}
    }
  };
})();
