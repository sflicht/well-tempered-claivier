'use strict';
const $=id=>document.getElementById(id),clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const parts=book.parts,list=$('list'),select=$('seek'),bar=$('bar'),art=$('art'),view=$('view');
const data=book.files;
function unpack(filename){
 const raw=atob(data[filename]),bytes=new Uint8Array(raw.length);
 for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
 return bytes.buffer
}
async function loadAudio(filename){
 if(data)return unpack(filename);
 const r=await fetch(filename);
 if(!r.ok)throw Error(r.status);
 return r.arrayBuffer()
}
$('score').href=data?URL.createObjectURL(new Blob([unpack('Vespers.pdf')],{type:'application/pdf'})):'Vespers.pdf';$('lic').textContent=book.license;
$('about').onclick=$('credits').onclick=()=>$('folio').showModal();
const fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s)%60).padStart(2,'0');
const position=(piece,b)=>piece.clock[Math.round((b-1)*piece.meter*2)];
function measure(p,t){
 const a=p.clock;
 let i=0,j=a.length-1;
 if(t>=a[j])return p.bars+1;
 while(i+1<j){const m=(i+j)>>1;if(a[m]>t)j=m;else i=m}
 return 1+(i+(t-a[i])/(a[j]-a[i]))/(p.meter*2)
}
let current=0,p=parts[0],instrument=0,line=-1,solo=false,stage;
let ac,playing=false,paused=0,origin=0,epoch=0,source=[],scheduled=null,waiting=false,seekWas=false,clockRAF=0;
const buffers=new Map();
const name=(piece,reading)=>'audio/'+piece.id+'-'+reading+'.mp3';
async function read(file){
 if(!buffers.has(file)){
   while(buffers.size>=3)buffers.delete(buffers.keys().next().value);
   const job=loadAudio(file).then(b=>ac.decodeAudioData(b));
   buffers.set(file,job);job.catch(()=>buffers.delete(file));
 }
 return buffers.get(file)
}
function now(){return playing?clamp(ac.currentTime-origin,0,p.span):paused}
function endSources(){
 if(ac)for(const src of source){
   const t=ac.currentTime;src.gain.gain.cancelScheduledValues(t);src.gain.gain.setTargetAtTime(0,t,.012);src.node.stop(t+.065)
 }
 source=[];scheduled=null;
}
function begin(buffer,time,offset,volume,group){
 const node=ac.createBufferSource(),gain=ac.createGain();
 node.buffer=buffer;node.connect(gain);gain.connect(ac.destination);
 gain.gain.setValueAtTime(0,time);gain.gain.linearRampToValueAtTime(volume,time+(offset<.035?.003:.042));
 node.start(time,offset);source.push({node,gain,group});
}
function glyph(){
 let yes=playing||waiting;
 $('play').setAttribute('aria-label',yes?'Pause':'Play');$('play').title=yes?'Pause':'Play';
 $('glyph').setAttribute('d',yes?'M5 4H10V20H5ZM14 4H19V20H14Z':'M6 3L21 12L6 21Z');
}
function stop(keep=true){
 ++epoch;if(keep)paused=now();playing=waiting=false;endSources();glyph();$('status').textContent='';
 paint()
}
function toggle(){
 if(playing||waiting)return stop();
 if(paused>=p.span-.03){if(current===3)choose(0,false);paused=0}
 run(paused)
}
function nextInstrument(){
 return current===1&&p.options[instrument][0]==='grand'?1:0;
}
async function run(pos,flow=false){
 const id=++epoch;
 const opening=p,which=current,selected=line,mode=instrument,alone=solo;
 if(!ac)ac=new (window.AudioContext||window.webkitAudioContext)();
 const resume=ac.resume();
 if(!flow||!playing){endSources();playing=false;paused=clamp(pos,0,p.span-.005)}
 waiting=true;glyph();paint();
 let slow=setTimeout(()=>{if(id===epoch)$('status').textContent='Opening recording…'},325);
 try{
   const files=[name(opening,opening.options[mode][0])];
   if(selected>=0)files.push(name(opening,selected));
   const [main,voice]=await Promise.all(files.map(read));await resume;
   if(id!==epoch)return;
   const t=ac.currentTime+.018,offset=flow&&playing?Math.min(p.span-.01,now()+.018):paused;
   endSources();origin=t-offset;playing=true;waiting=false;
   begin(main,t,offset,selected===-1?1:alone?0:.258,which);
   if(voice)begin(voice,t,offset,alone?1:.76,which);
   glyph();$('status').textContent='';request();
   if(which<3){
      const next=parts[which+1],n=nextInstrument();
      // Schedule both pieces on the same sample clock. The pipe speaks
      // through the change of scene, even when the screen is asleep.
      const start=origin+opening.span;
      const prefetched=await read(name(next,next.options[n][0]));
      if(epoch===id&&playing&&ac.currentTime<start){
        begin(prefetched,start,0,1,which+1);scheduled={start,n};
      }
   }
 }catch(e){
   if(id===epoch&&waiting){stop();$('status').textContent='Audio unavailable. Tap play to try again.'}
   console.warn(e)
 }finally{clearTimeout(slow)}
}
function request(){if(!clockRAF)clockRAF=requestAnimationFrame(tick)}
let stamp=-100;
function tick(ms){
 clockRAF=0;
 if(!playing)return;
 if(ac.currentTime>=origin+p.span){
   if(current===parts.length-1){stop();paused=p.span;paint();return}
   if(!scheduled){choose(current+1,true);return}
   let {start,n}=scheduled;
   scheduled=null;
   current++;p=parts[current];origin=start;instrument=n;line=-1;solo=false;paused=0;
   source=source.filter(s=>s.group>=current-1);
   show();
   if(current<3){
     const id=epoch,start2=origin+p.span,n2=nextInstrument(),nu=current+1;
     read(name(parts[nu],parts[nu].options[n2][0])).then(buffer=>{
       if(playing&&id===epoch&&current===nu-1&&ac.currentTime<start2){
         begin(buffer,start2,0,1,nu);scheduled={start:start2,n:n2}
       }
     }).catch(()=>{});
   }
 }
 if(ms-stamp>=30){paint();stamp=ms}
 request();
}
function jump(t,autoplay=playing||waiting){
 t=clamp(t,0,p.span-.002);
 if(autoplay)run(t);else{paused=t;paint()}
}
function choose(i,autoplay=playing||waiting,at=0){
 stop(false);
 current=clamp(i,0,3);p=parts[current];paused=at;instrument=0;line=-1;solo=false;show();
 if(autoplay)run(at);
}
function paint(){
 let t=now(),b=measure(p,t);
 if(!seekWas)select.value=t;
 select.style.setProperty('--pct',100*t/p.span+'%');$('time').textContent=fmt(t);
 const bd=Math.min(p.bars,Math.floor(b));bar.textContent='Bar '+bd+' / '+p.bars;
 stage?.draw(b,t,playing)
}
function resize(){
 let w=view.clientWidth,h=view.clientHeight;
 const k=Math.min(2,1400/w,840/h,devicePixelRatio);
 art.width=Math.floor(w*k);art.height=Math.floor(h*k);paint()
}
function button(parent,label,handler,active){
 const btn=document.createElement('button');btn.textContent=label;btn.onclick=handler;
 if(active!==undefined)btn.setAttribute('aria-pressed',String(active));
 parent.appendChild(btn);return btn;
}
function change(){
 controls();if(playing||waiting)run(now(),true);else paint()
}
function controls(){
 let opts=$('options'),lines=$('lines');
 opts.replaceChildren();lines.replaceChildren();
 art.dataset.fixed=String(p.options[instrument][0]==='fixed');
 for(let [i,[,label]]of p.options.entries()){
   button(opts,label,()=>{instrument=i;line=-1;solo=false;change()},i===instrument);
 }
 button(lines,'All',()=>{line=-1;solo=false;change()},line===-1);
 p.score.voices.forEach((v,i)=>{
   button(lines,v.name==='Drone'?'Bell':v.name,()=>{
     if(line===i){line=-1;solo=false}else{line=i;instrument=0}
     const a=v.events;const t=now();
     let late=t>p.clock[Math.ceil(2*(a.at(-1).t+a.at(-1).d))];
     if(line!==-1&&(!playing||late)&&(!t||late||t<p.clock[2*a[0].t]-.15)){
        const entry=late?a[0]:a.find(e=>e.t>=p.meter*(measure(p,t)-1))||a[0];
        controls();jump(Math.max(0,p.clock[Math.floor(entry.t*2)]-.33));return
     }
     change()
   },line===i)
 });
 if(line>=0)button(lines,'Solo',()=>{
   solo=!solo;
   if(solo){
     const t=now(),events=p.score.voices[line].events;
     const entry=events.find(e=>p.clock[Math.round((e.t+e.d)*2)]>t)||events[0];
     const start=p.clock[Math.round(entry.t*2)];
     if(start>t+2||p.clock[Math.round((entry.t+entry.d)*2)]<=t){
       controls();jump(Math.max(0,start-.33));return
     }
   }
   change()
 },solo);
 $('hint').textContent=line<0?'Choose a voice to bring it forward on the '+p.options[0][1].toLowerCase()+'.':
   (solo?'Solo is on. Choose Solo again to bring the others back.':'Choose Solo to hear the line on its own. Select All to return.');
 stage?.focus?.(line);
}
function show(){
 stage?.destroy();stage=null;
 view.classList.toggle('ribbon',current===0);
 $('title').textContent=p.title;$('total').textContent=fmt(p.span);
 $('listenTitle').textContent=p.head;$('note').textContent=p.note;
 $('prev').disabled=current===0;$('next').disabled=current===3;
 $('reset').hidden=current!==0;
 $('hand').textContent=current===0?'Drag to turn · Pinch or double-tap to enlarge':p.gesture;
 select.max=p.span;
 [...list.children].forEach((el,i)=>el.setAttribute('aria-current',String(i===current)));
 $('notes').replaceChildren();
 for(let [b,label]of p.places){
   let t=position(p,b);
   let v=button($('notes'),label,()=>jump(Math.max(0,t-.22),true));
   const stamp=document.createElement('span');stamp.textContent=fmt(t);v.prepend(stamp);
 }
 controls();resize();
 stage=(current===0?window.Ribbon:window.Bank)(art,p.score,p.id);paint();
}
parts.forEach((x,i)=>{
 let el=button(list,'',()=>choose(i,true));
 el.className='part';el.innerHTML='<span class="num">'+['I','II','III','IV'][i]+'</span><span><span class="f">'+x.title+'</span><span class="tag">'+x.tag+'</span></span><span class="len">'+fmt(x.span)+'</span>'
});
$('play').onclick=toggle;$('next').onclick=()=>choose(current+1);$('prev').onclick=()=>choose(current-1);
$('reset').onclick=()=>stage.reset();
function enlarge(){
 const on=document.body.classList.toggle('large');
 const title=on?'Restore':'Enlarge';
 $('theatre').title=title;$('theatre').setAttribute('aria-label',title);
 $('theatre').querySelector('path').setAttribute('d',on?'M4 9H9V4M15 4V9H20M20 15H15V20M9 20V15H4':'M4 9V4H9M15 4h5v5M20 15v5h-5M9 20H4v-5');
 resize()
}
$('theatre').onclick=enlarge;
select.oninput=()=>{
 if(playing||waiting){seekWas=true;stop()}
 paused=+select.value;paint();
};
select.onchange=()=>{if(seekWas){seekWas=false;run(paused)}};
addEventListener('keydown',e=>{
 if($('folio').open||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='Escape'&&document.body.classList.contains('large'))enlarge();
 if(e.code==='KeyF')enlarge();
 if(e.code==='Space'&&!e.target.matches('button,a,summary')){e.preventDefault();toggle()}
 if(e.code.startsWith('Arrow')&&!e.target.matches('input')){
   if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();jump(now()+(e.code==='ArrowRight'?5:-5))}
 }
});
new ResizeObserver(resize).observe(view);
show();const hash=location.hash.slice(1),index=parts.findIndex(x=>x.id===hash);if(index>0)choose(index,false);
