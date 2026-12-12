// Run with Node and a staged trials.js. No browser or audio driver required.
'use strict';
const assert=require('node:assert/strict');
global.window={};
require('./blind-audio.js');
require(require('node:path').resolve(process.argv[2]));
const {Comparison,inTime,inScore,whichBar}=window.BlindAudio;
const close=(x,y)=>assert.ok(Math.abs(x-y)<.000001,x+' and '+y+' differ');
const trials=window.Trials;
assert.equal(trials.length,55);
assert.equal(new Set(trials.map(t=>t.code)).size,trials.length);
const find=k=>trials.find(t=>t.code===k);
assert.equal(find('19f').first,53);
assert.equal(find('19f').bars.length,12);
assert.equal(find('eight').first,13);
for(const t of trials){
 const [a,b]=t.takes;
 assert.deepEqual(a.clock,b.clock);
 assert.equal(a.duration,b.duration);
 assert(t.previous&&t.hint&&a.src!==b.src);
 for(let i=0;i<=32*t.q;i++){
   const q=i/32;
   close(inScore(a,inTime(b,q)),q);
   close(inScore(b,inTime(a,q)),q)
 }
 t.bars.forEach((q,i)=>assert.equal(whichBar(t,q),i));
 assert.equal(whichBar(t,t.q),t.bars.length-1)
}
// Simulate a suspended request followed by a new selection, then flip
// letters on a downbeat. No stale callback can play into the new trial.
const dummy=()=>({connect(to){return to},stop(){},start(){},gain:{
  setValueAtTime(){},cancelScheduledValues(){},linearRampToValueAtTime(){}}});
async function compare(order){
 const heard=[];
 const m=new Comparison(()=>{},i=>heard.push(i));
 m.ctx={state:'running',currentTime:1,createBufferSource:dummy,createGain:dummy};
 m.select(find('19f'),order);
 const buf=m.p.takes.map(t=>({duration:t.duration}));
 m.buffers=Promise.resolve(buf);
 const stale=m.play(0,0);
 await m.play(1,0);await stale;
 assert.equal(m.sound.src.buffer,buf[order^1]);
 m.ctx.currentTime=m.sound.start+inTime(m.sound.take,16);
 assert.equal(m.bar,8);assert.deepEqual(heard,[1]);
 await m.play(0,m.position());
 assert.equal(m.sound.src.buffer,buf[order]);
 close(m.position(),16);
 m.mode='bar';await m.play(0,16);assert.equal(m.sound.limit,18);
 m.ctx.currentTime+=1;m.pause();assert.equal(m.busy,false);
 assert.deepEqual(heard,[1,0]);
 m.mode='off';await m.play(0,16,true);
 m.sound.src.onended();assert(m.between);
 m.select(find('eight'),1);
 assert(!m.busy&&!m.buffers&&!m.chain);
 assert.equal(m.bar,0)
}
Promise.all([compare(0),compare(1)]).then(()=>console.log('55 clocks, bars, blind order, loop, switch and cancellation passed.'));
