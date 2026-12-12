const $=id=>document.getElementById(id),audio=$('record');
const movements=JSON.parse($('music').textContent);
$('music').remove();
const set=(el,k,v)=>el.setAttribute(k,v);
const pressed=(el,v)=>set(el,'aria-pressed',String(!!v));
const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
function element(tag,text='',cls=''){const x=document.createElement(tag);x.className=cls;x.textContent=text;return x}
function button(name,action,cls=''){const x=element('button',name,cls);x.onclick=action;return x}
function lastIndex(sequence,t){
 let a=0,b=sequence.length;
 while(a<b){const mid=(a+b)>>1;if(Number(sequence[mid][0]??sequence[mid])<=t)a=mid+1;else b=mid}
 return a-1
}
// A browser may quantise a seek into the previous millisecond. Allow a
// 3 ms tolerance when choosing a cue or bar, especially at loop starts.
const section=(list,t)=>Math.max(0,lastIndex(list,t+.003));
function reveal(el,wrap){
 if(!el)return;
 const y=el.getBoundingClientRect(),h=wrap.getBoundingClientRect();
 if(y.bottom>h.bottom)wrap.scrollTop+=y.bottom-h.bottom+2;
 else if(y.top<h.top)wrap.scrollTop-=h.top-y.top+2
}
const state={index:0,recording:0,pending:null,play:false,grab:false,close:false,
             loop:false,phrase:0,art:null,voice:-1,source:'',stamp:0};
const chosen=movements.map(()=>0);
const editions=()=>movements[state.index].versions;
const work=()=>editions()[chosen[state.index]];
const comparing=movements.some(m=>m.versions.length>1);
$('compare-help').hidden=$('shortcuts').hidden=!comparing;
if(!movements.some(m=>m.versions.some(v=>v.label==='Pulse')))$('compare-help').textContent=$('compare-help').textContent.split(' In VIII')[0];
let instrument='Grand';
// Invert the old recording's clock and map the written position between
// two corresponding landmarks. Only then apply the new performance clock.
function correspondence(from,to,t){
 const a=from.clock,b=to.clock;
 if(t>=a.at(-1)){
   const tail=(t-a.at(-1))/Math.max(.0001,from.seconds-a.at(-1));
   return b.at(-1)+tail*(to.seconds-b.at(-1))
 }
 const j=Math.max(0,lastIndex(a,t));
 const q=.5*(j+(t-a[j])/(a[j+1]-a[j]));
 const x=from.anchors,y=to.anchors;
 const k=Math.max(0,Math.min(x.length-2,lastIndex(x,q)));
 const v=2*(y[k]+(q-x[k])*(y[k+1]-y[k])/(x[k+1]-x[k]));
 const i=Math.min(b.length-2,Math.max(0,Math.floor(v)));
 return b[i]+(v-i)*(b[i+1]-b[i])
}
const time=()=>state.pending??audio.currentTime??0;
const range=()=>state.loop?[work().cues[state.phrase][0],work().cues[state.phrase+1]?.[0]??work().seconds]:null;
function setTime(t){
 t=Math.min(Math.max(t,0),work().seconds);
 if(audio.readyState>0){
   try{audio.currentTime=t;state.pending=null;return}catch{}
 }
 state.pending=t
}
function caption(){
 const p=work();
 const label=document.body.classList.contains('expanded')?p.cues[Math.max(0,state.phrase)][1]:p.group;
 $('label').textContent=String(state.index+1).padStart(2,'0')+(label?'    /    '+label:'')
}
function selectPhrase(i){
 if(i===state.phrase)return;
 state.phrase=i;caption();
 for(const [j,row]of Array.from($('cues').children).entries())set(row,'aria-current',i===j);
 reveal($('cues').children[i],$('cues'))
}
function display(){
 const p=work(),t=time();
 if(!state.loop)selectPhrase(section(p.cues,t));
 if(!state.grab)$('seek').value=100000*t/p.seconds;
 $('elapsed').textContent=clock(t);
 set($('seek'),'aria-valuetext',clock(t)+' of '+clock(p.seconds));
 $('bar').textContent='Bar '+(section(p.bars,t)+1)+' / '+p.bars.length;
 state.art.frame(t);state.art.timeline(t,range());
}
function loopCheck(){
 if(!state.loop||!state.play||state.grab||state.pending!==null)return;
 const [begin,end]=range();
 if(time()>=end-.017)setTime(begin)
}
let raf=0,painted=-100;
const still=window.matchMedia('(prefers-reduced-motion: reduce)');
function tick(ms){
 raf=0;if(!state.play||document.hidden)return;
 loopCheck();
 if(ms-painted>=(still.matches?250:39)){display();painted=ms}
 raf=requestAnimationFrame(tick)
}
function updatePlay(){
 if(!state.play&&raf){cancelAnimationFrame(raf);raf=0}
 if(state.play&&!raf)raf=requestAnimationFrame(tick);
 set($('play'),'aria-label',state.play?'Pause':'Play');
 set($('play').querySelector('path'),'d',state.play?'M5 4H10V20H5Z M14 4H19V20H14Z':'M7 4L21 12 7 20Z');
}
function stop(){
 state.stamp++;state.play=false;audio.pause();updatePlay();display()
}
function failure(reason){
 stop();$('message').textContent=reason
}
function play(){
 if(audio.error){source(state.recording,true,time());return}
 if(time()>=work().seconds-.04||audio.ended)setTime(range()?.[0]??0);
 $('message').textContent='';state.play=true;updatePlay();
 const stamp=++state.stamp;
 audio.play().catch(e=>{
   if(stamp!==state.stamp||!state.play)return;
   if(e.name==='NotAllowedError')failure('Press Play to resume in your browser.');
   else if(audio.error)reportAudio();
   else failure('Playback paused. Press Play to resume.');
 })
}
function reportAudio(){
 const copy=state.source.startsWith('data:')?'Try another recording or open the downloaded page in a desktop browser.':'Extract the entire album, keeping the music folders next to this page.';
 failure('This recording could not be played. '+copy)
}
function toggle(){if(state.play)stop();else play()}
function jump(t,run=false){
 if(state.loop)selectPhrase(section(work().cues,t));
 setTime(t);display();
 if(run&&!state.play)play()
}
function repeat(){
 state.loop=!state.loop;pressed($('loop'),state.loop);
 $('repeatLabel').textContent=state.loop?'Repeating':'';
 display()
}
// Reuse one media element. A pending seek survives a source swap until
// metadata is available, even if a second swap interrupts the first.
function source(n,run,at){
 state.stamp++;state.play=false;state.grab=false;audio.pause();
 $('message').textContent='';state.recording=n;
 const recs=work().takes;
 state.pending=at;
 state.source=focusAvailable()&&state.voice>=0?work().focus[state.voice]:recs[n][1];
 voiceLabels();
 audio.src=state.source;audio.load();audio.playbackRate=+$('speed').value;
 Array.from($('takes').children).forEach((b,j)=>pressed(b,n===j));
 updatePlay();display();if(run)play()
}
audio.onloadedmetadata=()=>{
 if(state.pending!==null)setTime(state.pending);
 audio.playbackRate=+$('speed').value;display()
};
audio.onseeked=()=>display();
audio.ontimeupdate=()=>{if(state.loop)loopCheck()};
audio.onplay=()=>{if(!audio.paused){state.play=true;updatePlay()}};
audio.onpause=()=>{if(audio.paused&&!audio.ended&&state.play&&!audio.error){state.play=false;updatePlay();display()}};
audio.onerror=()=>{if(audio.error)reportAudio()};
audio.onended=()=>{
 if(!audio.ended)return;
 if(state.loop){setTime(range()[0]);play();return}
 if(state.index<movements.length-1&&!movements[state.index].finish)openTrack(state.index+1,true);
 else stop()
};
function focusAvailable(){
 return work().focus?.length>0 && /^grand\b/i.test(work().takes[state.recording]?.[0])
}
function voiceLabels(){
 const row=$('voices'),all=$('allVoices'),hint=$('voicePrompt');
 const active=state.voice>=0,mixes=focusAvailable();
 const prompt=mixes?'Hear a voice':'Trace a voice';
 const reset=mixes?'Restore the full Grand mix':'Show every voice in the picture';
 const explain=mixes?'The other voices remain softly audible.':'Only the picture changes.';
 hint.hidden=active;hint.textContent=prompt;
 all.hidden=!active;all.textContent=mixes?'All voices':'All lines';all.title=reset;
 set(all,'aria-label',all.textContent+' · '+reset);
 set(row,'aria-label',prompt+'. '+explain);
 const sel=row.querySelector('select');
 if(sel){
   sel.value=state.voice;sel.title=prompt+'. '+explain;
   set(sel,'aria-label',sel.title)
 }
 Array.from(row.querySelectorAll('button')).forEach((b,j)=>{
   const on=j===state.voice;
   pressed(b,on);b.classList.toggle('dim',active&&!on);
   b.title=on?reset:(mixes?'Bring '+b.textContent+' forward in the Grand mix. ':'Trace '+b.textContent+'. ')+explain;
   set(b,'aria-description',b.title)
 })
}
function chooseVoice(i){
 if(i===state.voice)return;
 state.voice=i;state.art.select(i);
 if(focusAvailable())source(state.recording,state.play,time());
 else{voiceLabels();display()}
}
$('allVoices').onclick=()=>chooseVoice(-1);
function legend(){
 const row=$('voices'),m=work();row.replaceChildren();
 const useSelect=m.voices.length>5||m.voices.join('').length>(innerWidth<=650?37:58);
 row.classList.toggle('with-select',useSelect);
 if(useSelect){
   const sel=element('select');
   sel.add(new Option('All '+m.voices.length+' voices',-1));
   m.voices.forEach((v,i)=>sel.add(new Option(v,i)));
   sel.onchange=()=>chooseVoice(+sel.value);row.append(sel)
 }else{
   m.voices.forEach((v,i)=>{
     const b=button(v,()=>chooseVoice(state.voice===i?-1:i));b.style.setProperty('--hue',River.hue(i));
     row.append(b)
   })
 }
 voiceLabels()
}
const rows=[],catalogue=[];
function programme(){
 const short=movements.length<=2;
 $('count').textContent=(short?'':'Browse all ')+movements.length+(short?(movements.length===1?' work':' works'):' ↗');
 $('count').disabled=short;
 if(short)document.querySelector('aside').classList.add('short');
 let group='';
 movements.forEach((m,i)=>{
   if(m.group!==group){
     group=m.group;
     if(!short)$('catalogue').append(element('div',m.group,'small group'))
   }
   const row=button('',()=>openTrack(i,true),'item'),num=element('span'),text=element('span');
   num.append(element('b',String(i+1).padStart(2,'0')));
   text.append(element('strong',m.title));
   if(m.subtitle)text.append(element('em',m.subtitle));
   row.append(num,text,element('time',clock(m.seconds)));
   $('tracks').append(row);rows.push(row);
   if(!short){
     const item=row.cloneNode(true);item.onclick=()=>{$('contents').close();openTrack(i,true)};
     $('catalogue').append(item);catalogue.push(item)
   }
 })
}
function chooseEdition(j){
 const all=editions();
 if(!all[j]||chosen[state.index]===j)return;
 const from=work(),target=all[j],at=correspondence(from,target,time());
 const voice=from.voices[state.voice],run=state.play;
 chosen[state.index]=j;
 state.voice=target.voices.indexOf(voice);
 state.phrase=-1;
 mount(run,at,true)
}
function openTrack(i,run=false){
 state.voice=-1;state.index=(i+movements.length)%movements.length;state.phrase=-1;
 state.loop=false;pressed($('loop'),false);$('repeatLabel').textContent='';
 mount(run,0,false)
}
function mount(run,at,swap){
 const p=work(),all=editions(),many=all.length>1;
 document.body.classList.toggle('comparing',many);
 $('compare').hidden=!many;
 const bits=p.description.split(' · ');
 $('description').replaceChildren();
 bits.forEach((text,i)=>{
   if(i)$('description').append(element('span',' · ','divide'));
   $('description').append(element('span',text))
 });
 if(!swap){
   $('editions').replaceChildren();
   if(many)all.forEach((v,j)=>{
     const b=button(v.label,()=>chooseEdition(j));
     b.title=v.description+' ('+(j+1)+')';
     set(b,'aria-description',v.description);set(b,'aria-keyshortcuts',String(j+1));
     $('editions').append(b)
   })
 }
 Array.from($('editions').children).forEach((b,j)=>pressed(b,j===chosen[state.index]));
 placeSpots();
 $('listen').hidden=p.listen.length===0;
 $('spots').replaceChildren();
 for(const [t,label] of p.listen){
   const b=button(label,()=>jump(t,true));
   b.title='Play from '+clock(t);$('spots').append(b)
 }
 for(const row of [rows[state.index],catalogue[state.index]]){
   if(row)row.querySelector('time').textContent=clock(p.seconds)
 }
 const n=Math.max(0,p.takes.findIndex(r=>r[0]===instrument));
 document.title=p.title+' · In tempo';
 caption();
 $('title').textContent=p.title;$('subtitle').textContent=p.subtitle;
 $('duration').textContent=clock(p.seconds);
 $('credit').textContent=p.credit||'The Well-Tempered clAIvier  ·  Cantabile';
 $('takes').replaceChildren();$('takes').classList.toggle('single',p.takes.length===1);
 if(p.takes.length===1)$('takes').textContent=p.takes[0][0];
 else p.takes.forEach(([name],n)=>{
   const b=button(name,()=>{instrument=name;if(n!==state.recording)source(n,state.play,time())});
   b.title='Switch to '+name+' here';
   if(/^viols/i.test(name))b.title+=' · Synthesized viols. Voice selection changes only the picture.';
   if(/^grand/i.test(name)&&p.focus?.length)b.title+=' · Choose a voice to bring it forward. The other voices remain softly audible.';
   $('takes').append(b)
 });
 catalogue.forEach((row,j)=>set(row,'aria-current',state.index===j));
 rows.forEach((row,j)=>set(row,'aria-current',state.index===j));reveal(rows[state.index],$('tracks'));
 $('cues').replaceChildren();
 for(const [t,s]of p.cues){
   const el=button('',()=>jump(t,true),'cue');el.append(element('span',s),element('time',clock(t)));$('cues').append(el)
 }
 $('cues').scrollTop=0;
 fitCaption();
 const picture=p.title==='Fugue VIII'&&many?1:p.title==='Five Windows'?0:state.index;
 state.art=River.drawPlate($('score'),$('map'),p,picture);state.art.zoom(state.close);state.art.select(state.voice);state.art.layout();
 selectPhrase(section(p.cues,at));
 legend();
 source(n,run,at)
}
function expand(){
 const on=document.body.classList.toggle('expanded');
 set($('expand'),'aria-label',on?'Return to programme':'Expand picture');
 $('expand').title=(on?'Return to programme':'Expand picture')+' (F)';
 window.scrollTo(0,0);caption();layout();
 if(!on){reveal(rows[state.index],$('tracks'));reveal($('cues').children[state.phrase],$('cues'))}
}
function view(){
 state.close=!state.close;pressed($('view'),state.close);
 $('view').textContent=state.close?'Full score':'Close-up';
 state.art.zoom(state.close);display()
}
function fitCaption(){
 const h=$('plate').clientHeight,w=$('plate').clientWidth;
 const box=document.querySelector('.caption');
 const title=$('title'),subtitle=$('subtitle');
 title.style.fontSize='';subtitle.style.fontSize='';
 let font=parseFloat(getComputedStyle(title).fontSize);
 let small=parseFloat(getComputedStyle(subtitle).fontSize);
 const limit=Math.max(.37*h,97);
 for(let i=0;i<8 && box.offsetTop+box.clientHeight>limit;i++){
   title.style.fontSize=Math.max(20,font*=.9)+'px';
   subtitle.style.fontSize=Math.max(14,small*=.97)+'px'
 }
}
// On a phone keep the score jumps beside the transport, above the
// programme list. On a wide page keep the jumps beside their passages.
function placeSpots(){
 const narrow=innerWidth<=940;
 const panel=narrow?$('controls'):$('passages');
 const target=narrow?$('message'):$('cues');
 if($('listen').parentElement!==panel)panel.insertBefore($('listen'),target)
}
function layout(){placeSpots();if(state.art){fitCaption();state.art.layout();legend();display()}}
$('previous').onclick=()=>openTrack(state.index-1,true);
$('next').onclick=()=>openTrack(state.index+1,true);
$('play').onclick=$('score').onclick=toggle;
$('loop').onclick=repeat;
$('seek').oninput=()=>{
 state.grab=true;const u=work().seconds*(+$('seek').value/100000);
 jump(u)
};
$('seek').onblur=$('seek').onchange=$('seek').onpointercancel=()=>{state.grab=false;display()};
$('seek').onkeydown=e=>{
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   e.preventDefault();jump(time()+(e.key==='ArrowRight'?5:-5))
 }
};
$('speed').onchange=()=>audio.playbackRate=+$('speed').value;
$('view').onclick=view;$('expand').onclick=expand;
$('count').onclick=()=>{
 $('contents').showModal();
 const b=catalogue[state.index];
 b.focus({preventScroll:true});reveal(b,$('catalogue'));
};
$('dismiss').onclick=()=>$('contents').close();
for(const dialog of document.querySelectorAll('dialog'))dialog.onclick=e=>{
 if(e.target!==dialog)return;
 const r=dialog.getBoundingClientRect();
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()
};
$('about').onclick=()=>$('notes').showModal();
$('close').onclick=()=>$('notes').close();
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||$('notes').open||$('contents').open||e.target.matches('select,input,textarea')||(e.target.matches('button,summary')&&e.code==='Space'))return;
 const key=e.key.toLowerCase();
 if(/^[1-9]$/.test(key))chooseEdition(Number(key)-1);
 if(key===' '){e.preventDefault();toggle()}
 if(key==='l')repeat();if(key==='v')view();if(key==='f'||key==='escape'&&document.body.classList.contains('expanded'))expand();
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   e.preventDefault();const [a,b]=range()||[0,work().seconds];
   jump(Math.min(b-.08,Math.max(a,time()+(e.key==='ArrowRight'?5:-5))))
 }
});
document.addEventListener('visibilitychange',()=>{if(!document.hidden){updatePlay();display()}});
window.addEventListener('resize',layout);
programme();openTrack(0);
document.fonts?.ready.then(()=>{layout();reveal(rows[state.index],$('tracks'))})
