// The context is the clock. Each travelling note has its own position, and each
// part has a persistent seat with independent volume, pan and a choice of stop.
// Re-sounding from the middle of a long note starts at the correct sample.
class Ensemble {
 constructor(){
   this.ac=null;this.origin=0;this.offset=0;this.playing=false;this.speed=1;
   this.space=1;this.tuning='written';this.colour=-1;this.roomMode='score';this.master=.85;
   this.mix=new Map();this.ir=new Map();this.channels=new Map();this.sources=new Set();
   this.finished=()=>{};this.analyser=null
 }
 get currentTime(){return this.playing?this.offset+Math.max(0,this.ac.currentTime-this.origin)*this.speed:this.offset}
 get paused(){return !this.playing}
 get ended(){return !!this.track&&this.currentTime>=this.track.seconds-.001}
 seat(m,i){
   if(!this.mix.has(m))this.mix.set(m,m.voices.map(()=>({gain:1,pan:0,patch:-1,solo:false,mute:false})));
   return this.mix.get(m)[i]
 }
 clear(m){if(m)this.mix.delete(m);else this.mix.clear();this.update()}
 factor(m,i){
   let s=this.seat(m,i),any=this.mix.get(m).some(x=>x.solo);
   return s.mute||any&&!s.solo?0:s.gain
 }
 load(track,t=0){
   this.pause();this.track=track;this.offset=t;this.events=[];
   track.m.forEach((m,j)=>{for(let e of m.e)this.events.push({m,e,start:e[0]+(j?track.cut:0)})});
   this.events.sort((a,b)=>a.start-b.start)
 }
 context(){
   if(!this.ac){
     let a=this.ac=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'playback'});
     this.graph(a)
   }
   if(this.ac.state!=='running')this.ac.resume().catch(()=>{});
   return this.ac
 }
 graph(a){
     this.ac=a;
     this.output=a.createGain();this.output.gain.value=this.master;
     let limit=a.createDynamicsCompressor();limit.threshold.value=-7;limit.knee.value=7;limit.ratio.value=8;limit.attack.value=.002;limit.release.value=.19;
     let hp=a.createBiquadFilter();hp.type='highpass';hp.frequency.value=26;hp.Q.value=.63;
     this.analyser=a.createAnalyser();this.analyser.fftSize=1024;
     hp.connect(limit);limit.connect(this.output);this.output.connect(this.analyser);this.analyser.connect(a.destination);this.input=hp
 }
 // The reflections form a sparse stereo fan before the diffuse field arrives.
 // Tail cutoff and low-frequency damping differ between the room sizes.
 impulse(mode,decay){
   const a=this.ac,s=a.sampleRate,size=mode==='hall'?4.85:mode==='studio'?.74:mode==='chapel'?2.54:Math.round(decay*4)/4;
   if(this.ir.has(size))return this.ir.get(size);
   let b=a.createBuffer(2,Math.ceil(size*s),s);
   for(let c=0;c<2;c++){
     let y=b.getChannelData(c),rnd=Instrument.rng(10241+c*1361),z=0,lc=0,p=.004*size+.0063;
     for(let i=Math.floor(s*p);i<y.length;i++){
       let t=i/s-p,k=t/size;
       z+=(.57-.36*k)*(rnd()-z);lc+=.12*(z-lc);
       y[i]=(.72*z+.31*lc)*Math.exp(-7.46*k)*Math.min(1,t/.038)
     }
     for(let i=0;i<15;i++){
       const j=Math.floor(s*(p*(.58+i*.44)+.00043*c*(i%2?1:-1)));
       y[j]+=(i%3===c?1:-1)*6.4/(1+i*.24)
     }
     // Match energy independent of sample rate or chamber size.
     let en=0;for(let j=0;j<y.length;j++)en+=y[j]**2;
     let k=1/Math.sqrt(en);for(let j=0;j<y.length;j++)y[j]*=k
   }
   this.ir.set(size,b);return b
 }
 channel(m,i){
   let a=this.ac;
   if(!this.channels.has(m)){
      let con=a.createConvolver();con.normalize=false;con.buffer=this.impulse(this.roomMode,m.room[1]);
      let level=a.createGain(),room=a.createGain(),tone=a.createBiquadFilter();
      tone.type='highshelf';tone.frequency.value=2700;tone.gain.value=m.room[2]*8;
      level.gain.value=m.gain;level.connect(tone);tone.connect(this.bus);tone.connect(con);con.connect(room);room.connect(this.bus);
      this.channels.set(m,{seats:new Map(),room,con,input:level})
   }
   const bank=this.channels.get(m);
   if(!bank.seats.has(i)){
     let p=a.createStereoPanner(),g=a.createGain();p.connect(g);g.connect(bank.input);bank.seats.set(i,{p,g});
     this.update(true,m,i)
   }
   return bank.seats.get(i).p
 }
 update(init=false,only=null,index=-1){
   if(!this.ac)return;
   const set=(par,value)=>{if(init)par.value=value;else par.setTargetAtTime(value,this.ac.currentTime,.017)};
   for(const [m,{room,seats}]of this.channels){
     if(only&&m!==only)continue;
     set(room.gain,this.space*m.room[0]*1.32);
     for(const [i,{p,g}]of seats){
       if(index>=0&&index!==i)continue;
       set(p.pan,this.seat(m,i).pan);set(g.gain,this.factor(m,i))
     }
   }
   this.output.gain.setTargetAtTime(this.master,this.ac.currentTime,.013)
 }
 patch(m,e){let k=this.seat(m,e[4]).patch;return k>=0?k:this.colour}
 make(m,e,start){
   const a=this.ac,seat=this.channel(m,e[4]),rate=Instrument.rate;
   // A partial of XXI can ring for a minute. Compute the envelope at
   // 125 Hz and let a phase-correct native sine carry it at device rate.
   const patch=this.patch(m,e);
   if(e[9]===8&&e[12]>1&&e[10]>0&&e[5]>=198&&m.no===21&&(patch===8||patch===-1)){
     return {partial:e,seat,at:(start-this.offset)/this.speed}
   }
   const arr=Instrument.note(e,this.speed,patch,this.tuning);
   let b=a.createBuffer(1,arr.length,rate);b.getChannelData(0).set(arr);
   const src=a.createBufferSource(),pan=a.createStereoPanner();src.buffer=b;src.connect(pan);pan.pan.value=e[11];pan.connect(seat);
   this.sources.add(src);src.onended=()=>{this.sources.delete(src);src.disconnect();pan.disconnect()};
   return {src,at:(start-this.offset)/this.speed}
 }
 partial(e,seat,time,offset){
   const a=this.ac,d=(e[1]-e[0])/this.speed,remaining=d+.72-offset;
   if(remaining<.002)return;
   const cents=Instrument.tunings[this.tuning]?.[e[2]%12]??e[8];
   const hz=440*2**((e[2]-69+cents/100)/12);
   const ease=x=>x<0?0:x>=1?1:x*x*(3-2*x);
   const curve=new Float32Array(Math.ceil(125*remaining)+2);
   for(let i=0;i<curve.length;i++){
     let x=offset+i*remaining/(curve.length-1),t=e[0]+x*this.speed;
     let env=ease(x/.085)*ease((d+.72-x)/.72);
     env*=(1+.34*Math.exp(-x/.9))*(1+.125*ease((t-209)/9))*(1-ease((t-221)/12)*(.49+.017*(21-e[4])))*(1-.97*ease((t-235)/13.1));
     curve[i]=.029*e[10]*env
   }
   let src=a.createOscillator(),gain=a.createGain(),pan=a.createStereoPanner();
   let phase=2*Math.PI*(offset*hz+.174*e[4]);
   src.setPeriodicWave(a.createPeriodicWave(new Float32Array([0,Math.sin(phase)]),new Float32Array([0,Math.cos(phase)]),{disableNormalization:true}));
   src.frequency.value=hz;gain.gain.setValueCurveAtTime(curve,time,remaining);
   src.connect(gain);gain.connect(pan);pan.pan.value=e[11];pan.connect(seat);src.start(time);src.stop(time+remaining);
   this.sources.add(src);src.onended=()=>{this.sources.delete(src);src.disconnect();gain.disconnect();pan.disconnect()}
 }
 startNote({src,at,partial,seat}){
   let time=this.origin+at,offset=Math.max(0,this.ac.currentTime-time,this.origin-time);
   if(partial){this.partial(partial,seat,time+offset,offset);return}
   if(offset>=src.buffer.duration){src.disconnect();this.sources.delete(src);return}
   src.start(time+offset,offset)
 }
 queue(first=false){
   let a=this.ac,now=this.currentTime,upTo=now+(document.hidden?5:1.42)*this.speed;
   let fresh=[];
   while(this.next<this.events.length&&this.events[this.next].start<=upTo){
     const {e,m,start}=this.events[this.next++];
     if(start+e[1]-e[0]+2.21*this.speed<now)continue;
     fresh.push(this.make(m,e,start))
   }
   if(first){this.origin=a.currentTime+.048;this.bus.gain.setValueAtTime(0,this.origin);this.bus.gain.linearRampToValueAtTime(1,this.origin+.017)}
   for(let task of fresh)this.startNote(task)
 }
 play(){
   if(this.playing)return;
   let a=this.context();
   this.bus=a.createGain();this.bus.connect(this.input);this.next=0;this.queue(true);this.playing=true;
   this.timer=setInterval(()=>{
     if(this.currentTime>=this.track.seconds){this.pause();this.offset=this.track.seconds;this.finished()}
     else this.queue()
   },125)
 }
 pause(){
   if(!this.playing)return;
   this.offset=this.currentTime;this.playing=false;clearInterval(this.timer);
   let time=this.ac.currentTime,old=this.bus,rooms=this.channels,oldSources=this.sources;
   this.sources=new Set();this.channels=new Map();
   old.gain.cancelScheduledValues(time);old.gain.setTargetAtTime(0,time,.008);
   for(let s of oldSources)try{s.stop(time+.048)}catch{}
   setTimeout(()=>{old.disconnect();for(let {con} of rooms.values())con.disconnect()},120)
 }
 seek(t){let running=this.playing;this.pause();this.offset=t;if(running)this.play()}
 change(settings){let running=this.playing;this.pause();Object.assign(this,settings);if(running)this.play()}
 preview(key){
   let a=this.context(),data=Instrument.note([0,.33,key,63,0,0,1,0,0,3,1,0,0]);
   let b=a.createBuffer(1,data.length,Instrument.rate);b.getChannelData(0).set(data);
   let s=a.createBufferSource(),gain=a.createGain();gain.gain.value=4;s.buffer=b;s.connect(gain);gain.connect(this.input);s.start()
 }
}
