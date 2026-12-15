// Quarter notes are the common coordinate, even when the rubato differs.
// Only the two short decoded excerpts survive after the movement loads.
(function(){
'use strict';
function inTime(take,q){
 const v=take.clock, x=Math.min(v.length-1,Math.max(0,q*2)), i=Math.floor(x);
 return v[i]+(x-i)*((v[i+1]??v[i])-v[i])
}
function inScore(take,t){
 const c=take.clock;
 let i=0,j=c.length-1;
 while(i+1<j){const m=(i+j)>>1;if(c[m]<=t)i=m;else j=m}
 return (i+Math.max(0,Math.min(1,(t-c[i])/(c[j]-c[i]))))/2
}
function whichBar(p,q){
 return Math.max(0,p.bars.findLastIndex(b=>b<=q+1e-6))
}
async function excerpt(ctx,t,signal){
 let bytes;
 if(t.src.startsWith('data:')){
   const raw=atob(t.src.slice(t.src.indexOf(',')+1));
   const array=new Uint8Array(raw.length);
   for(let i=0;i<raw.length;i++)array[i]=raw.charCodeAt(i);
   bytes=array.buffer
 }else{
   const r=await fetch(t.src,{signal});
   if(!r.ok)throw Error('Recording unavailable');
   bytes=await r.arrayBuffer()
 }
 const all=await ctx.decodeAudioData(bytes);
 if(signal.aborted)return null;
 const sampleRate=all.sampleRate, first=Math.round(t.offset*sampleRate);
 const count=Math.round(t.duration*sampleRate);
 if(all.numberOfChannels!==2||first+count>all.length+.04*sampleRate)throw Error('Short recording');
 const cut=ctx.createBuffer(2,count,sampleRate);
 for(let j=0;j<2;j++){
   const channel=cut.getChannelData(j);
   channel.set(all.getChannelData(j).subarray(first,first+count));
   // The identical edges are baked into the buffer before any live switches.
   for(let n=0;n<t.fi*sampleRate;n++)channel[n]*=n/(t.fi*sampleRate);
   for(let n=0;n<t.fo*sampleRate;n++)channel[count-1-n]*=n/(t.fo*sampleRate)
 }
 return cut
}
class Comparison {
 constructor(notify,heard){
   this.notify=notify;this.heard=heard;this.token=0;this.mode='off';this.q=0
 }
 select(p,order){
   this.stop();
   if(p!==this.p){this.abort?.abort();this.buffers=null}
   this.p=p;this.order=order;this.side=0;this.q=0;this.error=false;this.mode='off'
 }
 get busy(){return !!(this.sound||this.waiting||this.between)}
 get bar(){return whichBar(this.p,this.position())}
 position(){
   const s=this.sound;
   if(!s)return this.q;
   const elapsed=Math.max(0,this.ctx.currentTime-s.start);
   if(elapsed>=.65&&!s.checked){s.checked=true;this.heard(s.side)}
   return Math.min(inScore(s.take,s.offset+elapsed),s.limit-1e-5)
 }
 stop(){
   this.token++;this.waiting=false;this.chain=false;
   clearTimeout(this.between);this.between=0;
   const s=this.sound;
   if(!s)return;
   this.q=this.position();
   this.sound=null;
   const now=this.ctx.currentTime;
   s.src.onended=null;
   s.fade.gain.cancelScheduledValues(now);
   s.fade.gain.setValueAtTime(Math.min(1,Math.max(0,(now-s.start)/.022)),now);
   s.fade.gain.linearRampToValueAtTime(0,now+.022);
   s.src.stop(now+.024)
 }
 pause(){this.stop();this.notify()}
 toggle(side=this.side){
   if(this.busy&&side===this.side){this.pause();return}
   this.play(side,this.position())
 }
 jump(q,run=this.busy){
   if(run)this.play(this.side,q);
   else{this.stop();this.q=q;this.notify()}
 }
 loop(mode){
   this.mode=mode;
   const q=this.position();
   if(this.busy)this.play(this.side,q);
   else this.notify()
 }
 async play(side,q=0,chain=false){
   this.stop();
   const token=this.token;
   if(q>=this.p.q-.001)q=0;
   this.q=q;this.side=side;this.error=false;
   this.waiting=true;this.chain=chain;this.notify();
   try{
     if(!this.ctx)this.ctx=new (window.AudioContext||window.webkitAudioContext)();
     const ctx=this.ctx;
     const resume=ctx.state==='running'?Promise.resolve():ctx.resume();
     if(!this.buffers){
       this.abort=new AbortController();
       this.buffers=Promise.all(this.p.takes.map(t=>excerpt(ctx,t,this.abort.signal)))
     }
     const [,buffers]=await Promise.all([resume,this.buffers]);
     if(this.token!==token)return;
     const idx=this.order^side,take=this.p.takes[idx],buf=buffers[idx];
     const bar=whichBar(this.p,q);
     const one=this.mode==='bar';
     const startQ=one?this.p.bars[bar]:0;
     const limit=one?this.p.bars[bar+1]??this.p.q:this.p.q;
     const end=limit===this.p.q?buf.duration:inTime(take,limit)-.016;
     let offset=q<=0?0:inTime(take,q);
     if(offset>end-.04)offset=startQ?inTime(take,startQ)-.022:0;
     const src=ctx.createBufferSource(),level=ctx.createGain(),fade=ctx.createGain();
     const now=ctx.currentTime+.006,duration=end-offset;
     src.buffer=buf;level.gain.value=take.gain;
     src.connect(level).connect(fade).connect(ctx.destination);
     fade.gain.setValueAtTime(0,now);
     fade.gain.linearRampToValueAtTime(1,now+Math.min(.022,duration*.35));
     if(end<buf.duration){
       fade.gain.setValueAtTime(1,now+duration-Math.min(.04,duration*.4));
       fade.gain.linearRampToValueAtTime(0,now+duration)
     }
     this.sound={src,fade,take,offset,limit,side,start:now};
     this.waiting=false;
     src.onended=()=>{
       if(this.token!==token)return;
       this.position();this.sound=null;
       if(chain){
         this.q=q;
         this.between=setTimeout(()=>{if(this.token===token)this.play(1,q)},480)
       }else if(this.mode!=='off'){
         this.play(side,startQ);return
       }else this.q=this.p.q;
       this.notify()
     };
     src.start(now,offset,duration);
     this.notify()
   }catch(e){
     if(this.token!==token)return;
     this.buffers=null;this.abort?.abort();this.waiting=false;this.chain=false;
     this.sound=null;this.error=true;this.notify()
   }
 }
}
window.BlindAudio={Comparison,inScore,inTime,whichBar}
})();
