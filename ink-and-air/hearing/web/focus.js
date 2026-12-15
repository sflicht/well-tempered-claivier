'use strict';
// One AudioContext time for both parts. No alignment by polling media elements.
(() => {
  const el=id=>document.getElementById(id), toggle=el('toggle'), seek=el('position');
  const modes=[...el('layers').children],clock=window.score.t.clock;
  const zero=clock[192], duration=window.score.t.seconds-zero;
  let mode=1,ctx,stems,channels=[],sources=[],playing=false,base=0,offset=0,raf;
  seek.max=duration;
  function draw(t) {
    const idx=clock.findIndex(x=>x>t+zero+.00001);
    const q=idx<0?143.99:(idx-1)*.5;
    el('where').textContent='Prelude '+(Math.floor(q/6)+1)+' · Fugue '+(Math.floor(q/4)+1);
    seek.value=t;
  }
  function position() {
    return playing?Math.min(duration,Math.max(offset,ctx.currentTime-base)):offset;
  }
  function stop() {
    offset=position();playing=false;
    for (const node of sources) node.stop();
    sources=[];
    cancelAnimationFrame(raf);
    toggle.textContent='Play';
  }
  function step() {
    const t=position();
    if(t>=duration)stop();
    draw(t);
    if(playing)raf=requestAnimationFrame(step);
  }
  function mix(i) {
    mode=i;
    modes.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
    channels.forEach((c,j)=>{
      const gain=mode===2*(1-j)?0:1;
      if(playing)c.gain.setTargetAtTime(gain,ctx.currentTime,.025);
      else {c.gain.cancelScheduledValues(ctx.currentTime);c.gain.value=gain;}
    });
  }
  modes.forEach((b,i)=>b.onclick=()=>mix(i));
  function begin() {
    if(offset>=duration-.05)offset=0;
    const when=ctx.currentTime+.04;
    base=when-offset;
    sources=stems.map((buffer,j)=>{
      const s=ctx.createBufferSource();
      s.buffer=buffer;s.connect(channels[j]);
      s.start(when,offset);
      return s;
    });
    playing=true;toggle.textContent='Pause';step();
  }
  toggle.onclick=async()=>{
    if(playing){stop();return;}
    toggle.disabled=true;toggle.textContent='Loading…';
    try{
      if(!ctx){
        ctx=new (window.AudioContext||window.webkitAudioContext)();
        channels=[0,1].map(()=>{const c=ctx.createGain();c.connect(ctx.destination);return c;});
        mix(mode);
      }
      await ctx.resume();
      if(!stems)stems=await Promise.all(['outer','inner'].map(async name=>{
        const r=await fetch(name+'.mp3');
        if(!r.ok)throw Error(r.status);
        return ctx.decodeAudioData(await r.arrayBuffer());
      }));
      begin();
    }catch(e){
      toggle.textContent='Retry';
      el('where').textContent='Could not start the parts. The full recording is linked above.';
    }finally{toggle.disabled=false;}
  };
  let resume=false;
  function scrub(t){
    if(playing){stop();resume=true;}
    offset=t;draw(t);
  }
  seek.oninput=()=>scrub(Number(seek.value));
  seek.onchange=()=>{if(resume){resume=false;begin();}};
  el('return').onclick=()=>{scrub(clock[216]-zero);seek.onchange();};
  window.addEventListener('pagehide',stop);
})();
