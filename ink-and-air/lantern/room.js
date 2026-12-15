// All three keyboard parts run from one audio clock. A change of listener
// perspective is a gain ramp, even if a voice is in the middle of a note.
(() => {
  'use strict';
  const $=id=>document.getElementById(id);
  const canvas=$('painting'), c=canvas.getContext('2d'), rail=$('path').getContext('2d');
  const bank=JSON.parse($('assets').textContent), cache=new Map();
  $('assets').remove();
  const press=(id,on)=>$(id).setAttribute('aria-pressed',String(on));
  const label=(id,s)=>{if($(id).textContent!==s)$(id).textContent=s};
  const time=t=>Math.floor(t/60)+':'+('0'+Math.floor(t)%60).slice(-2);
  const normal=$('blurb').textContent;
  let ctx, nodes=[], movement=piece, mode='both', showVoices=false, looping=false;
  let t=0, running=false, start=0, offset=0, rate=1, loop=null, request=0, pending=false;
  let passages=[], selected=-1, frame=0, pic=0, wave;
  const bookmarks=new Map(), tone=new Map();
  const encore=()=>movement===hymn;
  const palette=()=>encore()?['The-Thirteenth-Hour','Chorale']:['quill','moth','clock'];
  function level(part){
    const piano=tone.get(movement);
    if(encore())return Number(piano?part==='Chorale':part==='The-Thirteenth-Hour');
    if(part==='moth')return Number(mode!=='clock');
    if(mode==='moth')return 0;
    return Number(piano?part==='clock':part==='quill')
  }
  let focus=null, near=null, ticket=0;
  const buttons=[...$('parts').children];
  function key(){
    const piano=tone.get(movement);
    return 'near-'+(encore()?(piano?'h':'v'):(focus<2||piano?'p':'q'))+focus
  }
  function drop(){
    ticket++;
    if(!near)return;
    const {s,g}=near, now=ctx.currentTime;
    g.gain.cancelScheduledValues(now);g.gain.setTargetAtTime(0,now,.016);
    s.stop(now+.15);near=null
  }
  function balance(){
    for(const {g,part} of nodes)g.gain.setTargetAtTime(level(part)*(near?.17:1),ctx.currentTime,.023)
  }
  async function approach(){
    const id=++ticket;
    if(!running||focus===null){drop();balance();return}
    const part=key();
    if(near?.part===part){balance();return}
    // These are close, mono rehearsal takes. Retain the last two in
    // decoded form, so repeated exchanges of hands are instantaneous.
    for(const k of [...cache.keys()].filter(k=>k.startsWith('near-')&&k!==part).slice(0,-1))cache.delete(k);
    try{
      const buf=await load(part);
      if(id!==ticket||!running)return;
      drop();
      const s=ctx.createBufferSource(),g=ctx.createGain();
      s.buffer=buf;s.playbackRate.value=rate;
      if(loop){s.loop=true;s.loopStart=loop[0];s.loopEnd=loop[1]}
      const at=Math.max(start,ctx.currentTime+.01);
      const pos=position(at);
      if(pos>=movement.seconds)return;
      g.gain.value=0;g.gain.setTargetAtTime(.88,at,.022);s.connect(g).connect(ctx.destination);
      near={s,g,part};s.start(at,pos);balance()
    }catch(e){
      if(id!==ticket)return;
      drop();balance();label('notice','Could not load this single part. The ensemble is still playing.')
    }
  }
  function listen(i){
    focus=i===focus?null:i;
    if(focus!==null)mode='both';
    mix()
  }
  for(const [i,button] of buttons.entries())button.onclick=()=>listen(i);
  $('resetVoice').onclick=()=>listen(null);
  function load(part){
    if(!cache.has(part)){
      const bin=atob(bank[part]), arr=new Uint8Array(bin.length);
      for(let i=0;i<bin.length;i++)arr[i]=bin.charCodeAt(i);
      cache.set(part,ctx.decodeAudioData(arr.buffer).catch(e=>{cache.delete(part);throw e}))
    }
    return cache.get(part)
  }
  function position(at=ctx?.currentTime){
    if(!running)return t;
    const x=offset+Math.max(0,at-start)*rate;
    return loop&&x>=loop[1]?loop[0]+(x-loop[0])%(loop[1]-loop[0]):Math.min(x,movement.seconds)
  }
  function control(){
    const pressed=running||pending, word=pressed?'Pause':'Play';
    $('symbol').setAttribute('d',pressed?'M6 4H10V20H6ZM14 4H18V20H14Z':'M6 4L20 12L6 20Z');
    $('play').setAttribute('aria-label',word);$('play').title=word+' · Space'
  }
  function stop(){
    t=position();request++;pending=false;running=false;drop();
    for(const {s,g} of nodes){
      const at=ctx.currentTime;
      g.gain.cancelScheduledValues(at);g.gain.setTargetAtTime(0,at,.005);s.stop(at+.04)
    }
    nodes=[];control();label('notice','');draw()
  }
  const which=v=>passages.reduce((k,a,i)=>v>=a.t?i:k,0);
  async function startAt(v){
    if(pending||running)stop();
    t=v>=movement.seconds-.005?0:v;
    if(!t&&(mode==='moth'||(focus!==null&&focus<2))&&!encore())t=movement.clock[24];
    const parts=palette(), id=++request;
    pending=true;control();draw();
    try{
      if(!ctx)ctx=new (window.AudioContext||window.webkitAudioContext)({sampleRate:44100});
      const awake=ctx.resume();
      if(parts.some(k=>!cache.has(k)))label('notice','Preparing the instruments…');
      const buffers=await Promise.all(parts.map(load));
      await awake;
      if(id!==request)return;
      label('notice','');pending=false;
      const i=which(t);
      loop=looping?[passages[i].t,passages[i+1]?.t??movement.seconds]:null;
      offset=t;start=ctx.currentTime+.024;
      parts.forEach((part,j)=>{
        const s=ctx.createBufferSource(), g=ctx.createGain();
        s.buffer=buffers[j];s.playbackRate.value=rate;
        if(loop){s.loopStart=loop[0];s.loopEnd=loop[1];s.loop=true}
        g.gain.value=0;g.gain.setTargetAtTime(level(part),start,.003);
        s.connect(g).connect(ctx.destination);
        nodes.push({s,g,part});s.start(start,offset)
      });
      running=true;control();approach();draw()
    }catch(e){
      if(id===request){stop();label('notice','The audio could not start. Open the downloaded HTML in a current browser.');console.error(e)}
    }
  }
  function toggle(){if(running||pending)stop();else startAt(t)}
  function jump(v,play=running||pending){
    v=Math.max(0,Math.min(v,movement.seconds));
    if(play&&v<movement.seconds)startAt(v);else{stop();t=v;draw()}
  }
  function mix(){
    const piano=!!tone.get(movement);
    press('piano',piano);press('quill',!piano);
    press('both',mode==='both');press('soloC',mode==='clock');press('soloM',mode==='moth');
    for(const [i,button] of buttons.entries()){
      button.setAttribute('aria-pressed',String(i===focus));
      button.setAttribute('aria-label',i===focus?'Return to the ensemble':'Follow '+movement.voices[i])
    }
    $('resetVoice').hidden=focus===null;
    label('action',focus===null?'Tap a line to bring it forward.':'Following '+movement.voices[focus]);
    approach();
    label('cast',encore()?'Arrangement':mode==='moth'?'When the clock returns':'Keyboards');
    label('quill',encore()?'Viols':mode==='both'?'Quill & grand':'Harpsichord');
    label('piano',encore()?'Grand':mode==='both'?'Two grands':'Grand');
    if(!encore()){
      label('screenTitle',{both:'Two inventions',clock:'The clock',moth:'The moth'}[mode]);
      label('blurb',{both:normal,clock:'Follow the six opening notes down to the bass. At bar 49 the clock falls silent for four bars.',moth:'Listen for the leap up a fifth and the semitone above it. In bars 49–52 it answers itself in a lower register.'}[mode])
    }
    draw()
  }
  function cut(){
    const f=encore();
    $('mix').hidden=f;document.querySelector('.right').classList.toggle('encore',f);
    label('subhead',f?'D major  ·  13 bars':'D minor  ·  80 bars');
    label('title',movement.title);label('coda',f?'↩︎':'XIII');label('secretText',f?'Back to the clock':'One more hour');
    $('coda').setAttribute('aria-label',f?'Back to the clock':'The thirteenth hour');
    label('end',time(movement.seconds));
    if(f){
      label('screenTitle','The thirteenth hour');
      label('blurb','The clock gives its six notes to the treble viol. Listen for the change of one note. Each bar lights another pane of the rose.')
    }
    const cues=f?[[0,'The six notes'],[9,'The answer'],[18,'The shadow'],[27,'From the depths'],[36,'The last light']]:piece.cues;
    $('scenes').replaceChildren();selected=-1;
    passages=cues.map(([q,text])=>{
      const t=movement.clock[q*2], button=document.createElement('button'), when=document.createElement('small');
      when.textContent=time(t);button.append(when,document.createTextNode(text));button.onclick=()=>jump(t,true);
      $('scenes').append(button);return {t,text,button}
    });
    const profile=document.createElement('canvas');profile.width=1600;profile.height=90;
    const d=profile.getContext('2d');wave=profile;
    d.fillStyle='#36505a';d.fillRect(0,44,1600,2);
    for(const n of movement.notes){
      const x=n[0]*1600/movement.seconds,w=Math.max(2,(n[1]-n[0])*1600/movement.seconds-.6);
      const h=Math.max(6,Math.min(39,.53*(n[3]-16)+n[2]%7));
      d.fillStyle=n[9]<2?'#97f5e487':'#f7c67c85';d.fillRect(x,n[9]<2?42-h:48,w,h)
    }
    for(let a of passages){
      d.fillStyle='#fae7b4';d.fillRect(a.t*1600/movement.seconds,4,2,82)
    }
    mix()
  }
  function other(){
    stop();focus=null;bookmarks.set(movement,t);movement=encore()?piece:hymn;t=bookmarks.get(movement)||0;
    looping=false;press('loop',false);cut();startAt(t)
  }
  function draw(){
    const v=position(), i=which(v);
    if(v>=movement.seconds&&running){stop();return}
    if(i!==selected){
      selected=i;
      passages.forEach((a,j)=>{a.button.classList.toggle('active',j===i);a.button.setAttribute('aria-current',String(j===i))})
    }
    label('repeat',looping?'Repeating  ·  '+passages[i].text:'');
    label('now',time(v));label('measure','Bar '+Math.min(movement.end/3,Math.floor(paint.bars(v,movement))+1));
    $('seek').value=Math.round(1e5*v/movement.seconds);
    $('seek').setAttribute('aria-valuetext',time(v)+' of '+time(movement.seconds));
    const x=v*1600/movement.seconds;
    rail.clearRect(0,0,1600,90);rail.drawImage(wave,0,0);
    rail.fillStyle='#08101a80';rail.fillRect(x,0,1600-x,90);
    rail.fillStyle='#fff4d6';rail.fillRect(x-2,0,5,90);
    const view=showVoices?'Four parts moving through the score':encore()?'A rose window with thirteen panes':'A luna moth and an astronomical clock';
    if(view!==pic){canvas.setAttribute('aria-label',view);pic=view}
    if(showVoices)voices(c,v,movement,mode,focus);
    else if(encore())rose(c,v,movement);
    else paint(c,v,movement,mode);
    if(running&&!frame)frame=requestAnimationFrame(tick)
  }
  function tick(){frame=0;if(running)draw()}
  function view(lines){
    showVoices=lines;press('film',!lines);press('lines',lines);$('parts').hidden=$('hint').hidden=!lines;if(!lines)listen(null);else draw()
  }
  function expand(){
    const on=document.body.classList.toggle('big');
    $('expand').setAttribute('aria-label',on?'Restore picture':'Expand picture');$('expand').title=(on?'Restore':'Expand')+' · F';
    $('expand').querySelector('path').setAttribute('d',on?'M9 4V9H4M20 9H15V4M4 15H9V20M15 20V15H20':'M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15')
  }
  $('play').onclick=canvas.onclick=toggle;
  $('back').onclick=()=>{const v=position(),i=which(v);jump(passages[v>passages[i].t+1?i:Math.max(0,i-1)].t)};
  $('next').onclick=()=>jump(passages[(which(position())+1)%passages.length].t);
  $('expand').onclick=expand;
  $('loop').onclick=()=>{looping=!looping;press('loop',looping);jump(position())};
  $('speed').onchange=()=>{const active=pending||running;stop();rate=Number($('speed').value);if(active)startAt(t)};
  $('film').onclick=()=>view(false);$('lines').onclick=()=>view(true);
  $('quill').onclick=()=>{tone.set(movement,false);mix()};
  $('piano').onclick=()=>{tone.set(movement,true);mix()};
  $('both').onclick=()=>{focus=null;mode='both';mix()};$('soloC').onclick=()=>{focus=null;mode='clock';mix()};
  $('soloM').onclick=()=>{focus=null;mode='moth';mix()};
  $('coda').onclick=$('secretText').onclick=other;
  $('about').onclick=()=>$('notes').showModal();$('close').onclick=()=>$('notes').close();
  let dragging=false, resume=false;
  $('seek').oninput=e=>{
    const v=Number(e.target.value)*movement.seconds/1e5;
    if(!dragging){resume=running||pending;dragging=true;stop()}
    t=v;draw()
  };
  $('seek').onchange=()=>{if(dragging&&resume&&t<movement.seconds)startAt(t);dragging=false};
  document.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||$('notes').open||e.target.tagName==='SELECT')return;
    const k=e.key.toLowerCase();
    if(k===' '&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible')&&e.target.id!=='play')return;
    if(k===' ')toggle();
    else if(k==='v')view(!showVoices);
    else if(k==='arrowleft'||k==='arrowright')jump(position()+(k==='arrowleft'?-5:5));
    else if(k==='f'||(k==='escape'&&document.body.classList.contains('big')))expand();
    else if(k==='l')$('loop').click();
    else if(['1','2','3'].includes(k)&&!encore())$(['both','soloC','soloM'][Number(k)-1]).click();
    else return;
    e.preventDefault()
  });
  cut();document.fonts.ready.then(draw)
})();
