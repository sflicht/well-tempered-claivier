// Render a snapshot. A seek, new Garden path, or mix change during export
// has no effect on the performance already being printed.
function performanceCopy(){
 const span=loop ? loop.slice() : queue[idx][3] ? cut() : [offset(),offset()+part.duration];
 const {speed,space,roomMode,tuning,colour}=band;
 const mix=new Map(track.m.map(m=>[m,m.voices.map((_,i)=>({...band.seat(m,i)}))]));
 // Listening volume belongs to the monitor. Retain mix levels and headroom.
 return {track,span,settings:{speed,space,roomMode,tuning,colour,mix},
   name:'Ink-and-Air-'+(track.path?'Garden-'+track.path:part.id)+'-'+Math.floor(span[0]*10)+'.wav'};
}
function riff(n,rate){
 const head=new ArrayBuffer(44),v=new DataView(head);
 function text(i,s){for(const c of s)v.setUint8(i++,c.charCodeAt(0))}
 text(0,'RIFF');v.setUint32(4,n*4+36,true);text(8,'WAVEfmt ');
 v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,2,true);
 v.setUint32(24,rate,true);v.setUint32(28,4*rate,true);v.setUint16(32,4,true);
 v.setUint16(34,16,true);text(36,'data');v.setUint32(40,4*n,true);return head
}
async function printMix({track,span:[start,end],settings},progress=()=>{}){
 const Context=window.OfflineAudioContext||window.webkitOfflineAudioContext;
 const rate=44100,step=24*rate,speed=settings.speed,n=Math.round(rate*(end-start)/speed);
 if(!Context||n<=0)throw Error('Offline rendering is unavailable.');
 const pieces=[riff(n,rate)],overlap=2048;
 let last=null,peak=0;
 // Split long movements to bound memory. Replay room history before
 // each join, then crossfade the two renders of the same 46 ms of music.
 for(let j=0;j<n;j+=step){
    const length=Math.min(step+overlap,n-j),before=Math.min(j,rate*5);
    const ctx=new Context(2,before+length,rate),b=new Ensemble();
    Object.assign(b,settings);b.load(track,start+(j-before)*speed/rate);b.graph(ctx);
    b.bus=ctx.createGain();b.bus.connect(b.input);
    let ticks=performance.now();
    for(const event of b.events){
       const {m,e,start:t}=event;
       if(t>=b.offset+(before+length)*speed/rate)break;
       if(t+e[1]-e[0]+2.21*speed<b.offset||!b.factor(m,e[4]))continue;
       b.startNote(b.make(m,e,t));
       if(performance.now()-ticks>40){
          progress(Math.max(j/n,(t-start)/(end-start)));
          await new Promise(done=>setTimeout(done,1));ticks=performance.now()
       }
    }
    const buf=await ctx.startRendering();
    const channels=[0,1].map(i=>buf.getChannelData(i).subarray(before));
    const size=Math.min(length,step),bytes=new DataView(new ArrayBuffer(4*size));
    for(let i=0;i<size;i++){
       const fade=Math.min(1,(j+i)/420,(n-1-j-i)/860);
       for(let k=0;k<2;k++){
          let x=channels[k][i];
          if(last&&i<overlap)x+=(last[k][i]-x)*(1-i/overlap);
          x*=fade;peak=Math.max(peak,Math.abs(x));
          bytes.setInt16(i*4+k*2,Math.round(32767*clamp(x,-1,1)),true)
       }
    }
    last=channels.map(c=>c.slice(size));pieces.push(bytes.buffer);progress((j+size)/n)
 }
 if(!(peak>1e-6))throw Error('No sound in this selection. Check the solo and mute buttons.');
 return new Blob(pieces,{type:'audio/wav'})
}
$('bounce').onclick=async()=>{
 const link=$('download'),button=$('bounce'),copy=performanceCopy();
 button.disabled=true;link.hidden=true;
 if(link.hasAttribute('href'))URL.revokeObjectURL(link.href);
 try{
    button.textContent='Rendering…';
    const blob=await printMix(copy,f=>button.textContent='Rendering '+Math.floor(f*100)+'%');
    link.download=copy.name;link.href=URL.createObjectURL(blob);
    link.textContent='Download '+copy.name;link.hidden=false;
 }catch(e){info('WAV export failed. '+e.message)}
 finally{button.disabled=false;button.textContent='Export Live WAV'}
};
