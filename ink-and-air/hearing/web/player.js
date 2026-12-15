'use strict';

// The recording runs continuously. Its position, including a seek from
// the lock screen, is the only clock used for both rows of bar numbers.
function listeningRoom(score) {
  const $ = id => document.getElementById(id);
  const audio = $('music');
  const names = {p:'Prelude',f:'Fugue',t:'Together'};
  const sayings = {
    p:'Two voices leave room between them. The whole fugue will fit there.',
    f:'When the pieces meet, three bars of the fugue will span two of the prelude.',
    t:'The prelude returns, with all three voices of the fugue inside it.'
  };
  const keys = ['p','f','t'];
  const duration = score.t.start + score.t.seconds;
  const format = t => Math.floor(t/60) + ':' + ('0'+Math.floor(t%60)).slice(-2);
  const voices = {p:6,f:4};
  const choices = [...$('choices').querySelectorAll('button')];
  const meters = {p:$('long'), f:$('short')};
  const slider = $('seek');
  const outlines = {p:[0,6], f:[0,4,8], t:[0,4,6,8]};
  const lines = {};
  for (const key of keys) {
    const bars = (score[key].clock.length-1)/24;
    if (!Number.isInteger(bars) || bars<1) throw new Error('Incomplete performance clock');
    lines[key] = Array.from({length:bars}, (_,i) => outlines[key].map(q => q+12*i)).flat();
  }

  // Return the index of the last instant at or before s. The clock has
  // one sample for every eighth note, including all written bar lines.
  function floorIndex(list,s) {
    let lo=0,hi=list.length;
    while (hi-lo>1) {
      const m=(lo+hi)>>1;
      if (list[m]<=s) lo=m;
      else hi=m;
    }
    return lo;
  }

  function locate(at) {
    // A start time rounded to an audio frame can fall just before its boundary.
    const visible = at + 0.0001;
    const key = visible>=score.t.start ? 't' : visible>=score.f.start ? 'f' : 'p';
    const {clock,start} = score[key];
    const s = visible-start;
    const n = Math.min(clock.length-2,floorIndex(clock,s));
    const d = (s-clock[n])/(clock[n+1]-clock[n]);
    // Keep the last written measure in view throughout the release.
    const q = (n+Math.max(0,Math.min(.999999,d)))/2;
    return {key,q,span:Math.floor(q/12)*12,bar:floorIndex(lines[key],q)};
  }
  function seconds(key,q) {
    return score[key].start + score[key].clock[2*q];
  }
  function where(at) {
    const {key,q} = locate(at);
    const p = 'bar '+(Math.floor(q/6)+1);
    const f = 'bar '+(Math.floor(q/4)+1);
    if (key==='t') return 'Together · Prelude '+p+' · Fugue '+f;
    return names[key]+' · '+(key==='p'?p:f);
  }

  // Set these locations in seconds, because a chapter may have its own tempo.
  slider.max=duration;
  $('total').textContent=format(Math.round(duration));
  for (let i=1;i<3;i++) {
    const ratio=score[keys[i]].start/duration;
    $('division'+i).style.left='calc('+(ratio*100)+'% + '+(7-14*ratio)+'px)';
  }
  choices.forEach(b => b.onclick = () => playFrom(score[b.dataset.key].start));
  for (const [meter,row] of Object.entries(meters)) {
    for (const [index,b] of [...row.children].entries()) {
      b.innerHTML='<span></span><svg viewBox="0 0 200 50" preserveAspectRatio="none" aria-hidden="true">'+
        '<path d="M0 0C6 27 31 42 100 42S194 27 200 0C194 29 169 44 100 44S6 29 0 0Z"/>'+
        '<path d="M86 45Q100 46 114 45L100 48Z"/></svg>';
      b.onclick = () => {
        const {key,span} = locate(position());
        playFrom(seconds(key==='t'?'t':meter,span+voices[meter]*index));
      };
    }
  }

  let chapter='', line='', displaySecond=-1, frame=0, queued=null, pointerTime=null;
  let recoveryTime=null, waitTimer=0;
  function position() {
    return pointerTime ?? queued ?? (audio.ended?duration:audio.currentTime);
  }
  function onChapter(key) {
    chapter=key;
    for (const button of choices)
      button.setAttribute('aria-current',String(button.dataset.key===key));
    $('inscription').textContent=sayings[key];
    try { history.replaceState(null,'','#'+key); } catch {}
    if ('mediaSession' in navigator && window.MediaMetadata) {
      navigator.mediaSession.metadata = new MediaMetadata({
        title:names[key]+' · The Third Hearing', artist:'The Well-Tempered clAIvier',
        album:'The Third Hearing'
      });
    }
  }
  function draw() {
    const t = Math.max(0,Math.min(position(),duration));
    const {key,q,bar,span} = locate(t);
    if (key!==chapter) onChapter(key);
    const shown = t>=duration ? Math.round(duration) : Math.floor(t);
    if (shown!==displaySecond || line!==key+bar) {
      slider.setAttribute('aria-valuetext',where(t)+', '+format(shown));
      $('now').textContent=format(shown);
      displaySecond=shown;
    }
    if (pointerTime===null) slider.value=t;
    const ratio=t/duration;
    slider.style.setProperty('--progress','calc('+(ratio*100)+'% + '+(7-14*ratio)+'px)');
    $('nib').style.left=(q-span)/12*100+'%';
    if (line!==key+bar) {
      line=key+bar;
      $('previous').disabled=key==='p' && bar===0;
      $('next').disabled=key==='t' && bar===lines.t.length-1;
      for (const [meter,row] of Object.entries(meters)) {
        const selected=key==='t'||meter===key;
        row.classList.toggle('dim',!selected);
        const size=voices[meter];
        for (const [j,b] of [...row.children].entries()) {
          const n=span/size+j+1;
          b.firstElementChild.textContent=n;
          b.setAttribute('aria-current',String(selected && Math.floor(q/size)+1===n));
          b.setAttribute('aria-label',(key==='t'?'Together, ':'')+names[meter]+' bar '+n);
        }
      }
    }
  }

  function explain(message) {
    $('problem').textContent=message;
    $('problem').hidden=!message;
    $('retry').hidden=!message;
  }
  function offerRetry(message) {
    if (recoveryTime===null) recoveryTime=audio.ended?Math.min(audio.currentTime,duration):position();
    audio.pause();
    explain(message);
  }
  function transport() {
    clearTimeout(waitTimer);
    const active=!audio.paused && !audio.ended;
    $('play').setAttribute('aria-label',active?'Pause':'Play');
    $('play').classList.toggle('playing',active);
    cancelAnimationFrame(frame);
    function step() {
      draw();
      if (!audio.paused && !audio.ended) frame=requestAnimationFrame(step);
    }
    step();
  }
  function cue(at) {
    recoveryTime=null;
    explain('');
    queued=Math.min(duration,Math.max(0,at));
    if (audio.readyState) {
      audio.currentTime=queued;
      queued=null;
    }
    draw();
  }
  function start() {
    explain('');
    audio.play().catch(err => {
      if (err.name!=='AbortError') offerRetry('Playback stopped.');
      transport();
    });
  }
  function playFrom(at) {
    if (audio.error) audio.load();
    cue(at);
    start();
  }
  function move(increment) {
    const {key,bar}=locate(position());
    const n=bar+increment;
    if (n<0 || n>=lines[key].length) {
      const other=keys[keys.indexOf(key)+increment];
      if (other) cue(increment>0?score[other].start:seconds(other,lines[other].at(-1)));
    } else cue(seconds(key,lines[key][n]));
  }
  function retry() {
    const at=recoveryTime??position();
    audio.load();
    playFrom(at);
  }
  $('retry').onclick=retry;
  $('play').onclick=()=>{
    if (!audio.paused) audio.pause();
    else if (recoveryTime!==null) retry();
    else if (audio.ended || position()>=duration) playFrom(0);
    else start();
  };
  $('previous').onclick=()=>move(-1);
  $('next').onclick=()=>move(1);
  // Preview without asking a network-backed decoder to seek on every pixel.
  slider.oninput=()=>{ pointerTime=Number(slider.value); draw(); };
  function commitSeek() {
    if (pointerTime===null) return;
    const t=pointerTime;
    pointerTime=null;
    cue(t);
  }
  slider.onchange=()=>{
    if (pointerTime===null) pointerTime=Number(slider.value);
    commitSeek();
  };
  // A thumb dragged back to its initial value may emit no change event.
  slider.onpointerup=()=>requestAnimationFrame(commitSeek);
  slider.onblur=commitSeek;
  slider.onpointercancel=()=>{ pointerTime=null; draw(); };
  audio.onloadedmetadata=()=>{ if (queued!==null) cue(queued); };
  audio.onplay=audio.onpause=audio.onplaying=transport;
  audio.ontimeupdate=audio.onseeked=draw;
  audio.onerror=()=>offerRetry('The recording could not load.');
  audio.onended=()=>{
    if (audio.currentTime<duration-1) offerRetry('The recording ended early.');
    transport();
  };
  audio.onwaiting=audio.onstalled=()=>{
    if (audio.paused) return;
    clearTimeout(waitTimer);
    const stalledAt=audio.currentTime;
    waitTimer=setTimeout(()=>{
      if (!audio.paused && !audio.ended && audio.currentTime===stalledAt)
        offerRetry('The recording has stalled.');
    },6500);
  };
  if ('mediaSession' in navigator) {
    for (const [name,increment] of [['previoustrack',-1],['nexttrack',1]]) {
      try {
        navigator.mediaSession.setActionHandler(name,()=>{
          const target=keys[keys.indexOf(locate(position()).key)+increment];
          if (target) playFrom(score[target].start);
        });
      } catch {}
    }
  }
  document.addEventListener('keydown',evt=>{
    if (evt.code!=='Space' || evt.repeat || document.querySelector('dialog[open]') ||
        evt.target.closest('input,textarea,a,button')) return;
    evt.preventDefault();
    $('play').click();
  });
  $('edition').onclick=()=>$('about').showModal();
  for (const b of document.querySelectorAll('.close')) b.onclick=()=>b.closest('dialog').close();

  // Notebook entries point into this recording. Only the listener's own
  // export leaves the browser. Never interpret a written note as markup.
  const keyName='clAIvier.thirdhearing.notes.v1';
  let notes=[],persistent=true,draft=null,exportURL='';
  const pad=$('notes');
  try {
    const data=JSON.parse(localStorage.getItem(keyName)||'[]');
    notes=data.filter(n=>typeof n.text==='string' && Number.isFinite(n.time) && n.time>=0 && n.time<=duration);
  } catch {persistent=false}
  function countNotes() {
    $('book').textContent='Notebook'+(notes.length?' · '+notes.length:'');
    if (!persistent) $('privacy').textContent='Local saving is unavailable. Copy your notes before leaving.';
  }
  function saveNotes() {
    try { localStorage.setItem(keyName,JSON.stringify(notes)); }
    catch {persistent=false}
    countNotes();
  }
  function panel(edit) {
    $('journal').hidden=edit;
    $('editor').hidden=!edit;
    $('notesTitle').textContent=edit?'In the margin':'Notebook';
    if (!pad.open) pad.showModal();
    pad.scrollTop=0;
  }
  function pencil(note) {
    audio.pause();
    draft=note;
    $('where').textContent=where(note.time);
    $('remark').value=note.text;
    $('discard').textContent=notes.includes(note)?'Delete note':'Cancel';
    panel(true);
    $('remark').focus();
  }
  $('mark').onclick=()=>pencil({time:Math.min(duration,position()),text:''});
  $('editor').onsubmit=event=>{
    event.preventDefault();
    draft.text=$('remark').value.trim()||'Listen again';
    if (!notes.includes(draft)) notes.push(draft);
    saveNotes();
    pad.close();
  };
  $('discard').onclick=()=>{
    if (!notes.includes(draft)) { pad.close(); return; }
    if ($('discard').textContent!=='Confirm deletion') { $('discard').textContent='Confirm deletion'; return; }
    notes=notes.filter(n=>n!==draft);
    saveNotes();
    notebook();
  };
  function append(parent,tag,text,onclick) {
    const node=document.createElement(tag);
    node.textContent=text;
    if (onclick) node.onclick=onclick;
    parent.append(node);
    return node;
  }
  function notebook() {
    const leaves=$('leaves');
    leaves.replaceChildren();
    let text='The Third Hearing · The Well-Tempered clAIvier\n';
    if (!notes.length) append(leaves,'p','Choose Mark bar to pause the piano and write a note.');
    for (const n of [...notes].sort((x,y)=>x.time-y.time)) {
      const item=append(leaves,'div','');
      append(item,'button','Edit',()=>pencil(n)).className='edit';
      append(item,'button',where(n.time),()=>{
        const {key,bar}=locate(n.time);
        pad.close();
        playFrom(seconds(key,lines[key][bar]));
      });
      append(item,'p',n.text);
      text+='\n'+where(n.time)+' · '+format(n.time)+'\n'+n.text+'\n';
    }
    $('copy').hidden=$('download').hidden=!notes.length;
    if (exportURL) URL.revokeObjectURL(exportURL);
    exportURL=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
    $('download').href=exportURL;
    $('copy').textContent='Copy notes';
    $('copy').onclick=async()=>{
      try { await navigator.clipboard.writeText(text); $('copy').textContent='Copied'; }
      catch { $('copy').textContent='Use Save text file'; }
    };
    panel(false);
  }
  $('book').onclick=notebook;
  countNotes();
  function followLink() {
    const key=location.hash.slice(1);
    if (keys.includes(key)) cue(score[key].start);
  }
  window.addEventListener('hashchange',followLink);
  followLink();
  transport();
  audio.controls=false;
  $('desk').hidden=false;
  if (audio.error) offerRetry('The recording could not load.');
}

if (window.score) listeningRoom(window.score);
