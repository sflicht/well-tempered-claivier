'use strict';
/* The performance clock is a Web Audio clock. There is no frame-count timing.
   Only the current reading and the neighbouring attack need stay in memory. */
window.Concert=function({reading,arrived,indicate,finished}){
 let ac,at=0,origin=0,epoch=0,live=false,loading=false,planned=null,run=[],lastRead=null;
 const files=new Map,studies=new Map;
 const bytes=base64=>{const raw=atob(base64),b=new Uint8Array(raw.length);for(let i=0;i<b.length;i++)b[i]=raw.charCodeAt(i);return b.buffer};
 const pending=new Map;
 window.recording=(id,data)=>{pending.get(id)?.(bytes(data));pending.delete(id)};
 function read(id){
   if(!window.Portable)return fetch('audio/'+id+'.mp3').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()});
   return new Promise((ok,no)=>{
     const s=document.createElement('script');s.src='audio/'+id+'.js';
     pending.set(id,b=>{s.remove();ok(b)});
     s.onerror=()=>{s.remove();pending.delete(id);no(Error('File missing'))};document.head.appendChild(s);
   })
 }
 function track(id){
   if(files.has(id))return files.get(id);
   if(files.size>1)files.delete(files.keys().next().value);
   const p=read(id).then(b=>ac.decodeAudioData(b)).catch(e=>{files.delete(id);throw e});
   files.set(id,p);return p
 }
 const root=n=>Math.max(27,Math.min(96,Math.round(n[2]/3)*3));
 async function isolate(p,i){
   await window.studyReady;
   const roots=new Set(p.notes.filter(n=>n[5]===i).map(root));
   await Promise.all(Array.from(roots,async k=>{
     if(!studies.has(k))studies.set(k,ac.decodeAudioData(bytes(Keys[k][1])));
     try{await studies.get(k)}catch(e){studies.delete(k);throw e}
   }));
   const ready={};for(const k of roots)ready[k]=await studies.get(k);
   return ready
 }
 async function prepare(r){
   return r.solo>=0?isolate(r.p,r.solo):track(r.p.code+'-'+r.m)
 }
 function arm(r,buf,time,pos){
   const group=ac.createGain();
   group.gain.setValueAtTime(pos?.001:1,time);group.gain.linearRampToValueAtTime(1,time+.012);
   group.connect(ac.destination);
   const all=[];
   if(r.solo<0){
     const s=ac.createBufferSource();s.buffer=buf;s.connect(group);s.start(time,Math.min(buf.duration-.002,pos));all.push(s)
   }else{
     for(const n of r.p.notes){
       const [on,off,note,v,ct,i]=n;
       if(i!==r.solo||off<=pos)continue;
       const k=root(n),s=ac.createBufferSource(),g=ac.createGain();
       const slot=time+Math.max(0,on-pos),stop=time+off-pos;
       // The short delay at the head of the mono MP3 is independent of
       // the original hammer lag. The reduction uses the same cent offsets.
       const rate=2**((note-k+(ct-Keys[k][0])/100)/12);
       const left=.047+Math.max(0,pos-on)*rate;
       if(left>=buf[k].duration)continue;
       s.buffer=buf[k];s.playbackRate.value=rate;s.connect(g);g.connect(group);
       g.gain.setValueAtTime(Math.min(.87,.67*Math.pow(v/63,1.13)),slot);
       g.gain.setTargetAtTime(.00001,stop,.052);
       s.start(slot,left);s.stop(stop+.34);all.push(s)
     }
   }
   run.push({group,all,time,end:time+r.p.seconds-pos+.45})
 }
 function position(){return live?Math.max(0,ac.currentTime-origin):at}
 function halt(){
   at=position();++epoch;live=loading=false;planned=null;lastRead=null;
   for(const {group,all} of run){
     group.gain.cancelScheduledValues(ac.currentTime);group.gain.setTargetAtTime(0,ac.currentTime,.006);
     for(const s of all){try{s.stop(ac.currentTime+.04)}catch{}}
   }
   run=[];indicate(false,false)
 }
 async function start(pos=position()){
   halt();
   const id=epoch,r=reading(false);
   at=pos>=r.p.span-.018?0:Math.max(pos,0);
   loading=true;indicate(true,true);
   try{
     if(!ac)ac=new (window.AudioContext||window.webkitAudioContext)({sampleRate:44100});
     await ac.resume();
     if(id!==epoch)return;
     const buffer=await prepare(r);
     if(id!==epoch)return;
     const when=ac.currentTime+.042;
     origin=when-at;arm(r,buffer,when,at);
     live=true;loading=false;indicate(true,false);tick()
   }catch(e){if(id===epoch){halt();indicate(false,false,'Could not start this reading. Tap play to try again.');console.error(e)}}
 }
 function tick(){
   if(!live)return;
   run=run.filter(s=>s.end>ac.currentTime);
   const r=reading(false),pos=position(),remaining=r.p.span-pos;
   if(remaining<23&&!lastRead&&!planned){
     const next=reading(true),id=epoch;
     lastRead=next||{};
     if(next)prepare(next).then(buf=>{
       if(epoch!==id||!live||remaining<=0)return;
       const when=origin+r.p.span;
       if(when<ac.currentTime)return;
       arm(next,buf,when,0);planned={next,when}
     }).catch(()=>{})
   }
   if(remaining>0)return;
   if(planned){
     const {next,when}=planned;
     planned=null;lastRead=null;origin=when;at=0;arrived(next);
   }else{
     const next=reading(true);
     halt();at=0;
     if(next){arrived(next);start(0)}else finished()
   }
 }
 setInterval(tick,95);
 function seek(t,on=live||loading){halt();at=Math.max(0,t);if(on)start(at)}
 return {position,start,halt,tick,seek,running:()=>live||loading,moving:()=>live}
};
