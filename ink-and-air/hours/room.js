(function(){
'use strict';
const $=id=>document.getElementById(id), cap=(x,a,b)=>Math.min(b,Math.max(a,x)),
 {order,works,keys,numbers,instruments}=Hours,scene=$('scene'),seek=$('seek'),leaf=$('leaf');
const watches=['Dawn','Forenoon','Afternoon','Night','Cabinet'];
let seq=order.slice(),p,m,solo=-1,stage=null,repeat=false,score=false,which=0;
let freeze=false,was=false,seen='',lastFrame=-1000,dirty=true;
const fmt=t=>Math.floor(t/60)+':'+('0'+Math.floor(t%60)).slice(-2);
const watch=k=>Math.min(4,Math.floor(seq.indexOf(k)/12));
const route=k=>k.startsWith('garden');
const fold=k=>k==='28f'||k==='mirror';
const normal=k=>$('piano').checked?'P':works[k].instruments[0];
const current=()=>seq.indexOf(p.code);
const button=(el,name,click,on)=>{
 const b=document.createElement('button');b.textContent=name;b.onclick=click;
 if(on!=null)b.setAttribute('aria-pressed',on);el.appendChild(b);return b
};
const option=(el,key,label)=>el.add(new Option(label,key));
function quarter(t){
 const c=p.clock;
 let i=0,j=c.length-1;
 while(i+1<j){let mid=(i+j)>>1;if(c[mid]<=t)i=mid;else j=mid}
 return (i+cap((t-c[i])/(c[j]-c[i]),0,1))/2
}
function time(q){
 const x=cap(q*2,0,p.clock.length-1),i=Math.floor(x);
 return p.clock[i]+(x-i)*((p.clock[i+1]??p.clock[i])-p.clock[i])
}
function reading(next){
 if(!next||repeat)return {p,m,solo};
 const k=seq[current()+1];
 if(!k||solo>=0)return null;
 return {p:works[k],m:normal(k),solo:-1}
}
function indicate(playing,busy,message){
 $('playIcon').setAttribute('href',playing?'#wait':'#go');
 $('play').setAttribute('aria-label',playing?'Pause':'Play');
 $('play').classList.toggle('busy',busy);
 $('status').textContent=message||(busy?'Opening the score…':'');
 dirty=true;
}
const concert=Concert({reading,arrived:select,indicate,finished:()=>{dirty=true}});
function jump(t,on=concert.running()){
 t=cap(t,0,p.span);concert.seek(t,on);dirty=true;show(t)
}
function travel(code,t=0,play=concert.running(),mode=null,voice=-1){
 concert.halt();
 if(route(code))seq[order.indexOf('garden011')]=code;
 select({p:works[code],m:mode||normal(code),solo:voice});
 jump(t,play)
}
// The final dance of XIX changes from three beats to two at bar 53.
function writtenBar(q){
 if(p.code==='19f')return q<156?1+q/3:53+(q-156)/2;
 return 1+q/p.meter
}
function caption(){
 const k=p.code,i=current(),idx=watch(k);
 $('watch').textContent=idx===4?'The Cabinet   ·   '+String(i-47).padStart(2,'0'):watches[idx]+'   ·   '+p.label;
 $('label').textContent=i<48?p.key:p.label;
 $('key').hidden=i<48;document.querySelector('.pin').hidden=i<48;
 $('key').textContent=p.key;$('title').textContent=p.title;$('text').textContent=p.text;
 const b=Math.floor(writtenBar(p.cue));
 $('cue').querySelector('span').textContent=p.cue?'Listen from bar '+b:'Hear the opening';
 $('pairs').replaceChildren();
 if(i<48||fold(k)||k==='stay'||k==='panes'||k==='hour'||k==='lantern'){
   const pair=i<48?seq.slice(i&~1,(i&~1)+2):fold(k)?['28f','mirror']:k==='stay'||k==='panes'?['stay','panes']:['lantern','hour'];
   const labels=i<48?['Prelude','Fugue']:fold(k)?['Quartet','Keyboard']:pair[0]==='stay'?['Five voices','Five choirs']:['Invention','Chorale'];
   pair.forEach((code,j)=>button($('pairs'),labels[j],()=>code!==p.code&&travel(code),code===k))
 }
 const box=$('paths');box.replaceChildren();box.hidden=false;
 if(route(k)){
   const ways=[['Thorns','Orchard'],['Roots','Leaves'],['Storm','Moonlight']],bits=k.slice(-3).split('');
   ways.forEach((pair,n)=>{
     const v=+bits[n],go=()=>{
       const q=quarter(concert.position()),fork=24*(n+1);
       const out=bits.slice();out[n]=1-v;
       travel('garden'+out.join(''),time(q<fork?q:fork-1.5),concert.running(),m,solo);
     };
     const el=button(box,pair[v]+' ⇄',go);
     el.title='At bar '+(9+8*n)+', take '+pair[1-v];
     el.setAttribute('aria-label',pair[v]+'. Change to '+pair[1-v])
   })
 }else if(k==='return'||k==='25f'){
   button(box,k==='return'?'Trade hands · 12 bars':'Turn the table',()=>{
     const q=quarter(concert.position()),dest=k==='return'?(q+36)%72:Math.max(0,p.end-q-1.5);
     const index=solo===0?1:solo===1?0:solo;
     if(index!==solo)voice(index,false);
     jump(time(dest),true)
   })
 }else box.hidden=true;
 $('prev').disabled=!i;$('next').disabled=i===seq.length-1;
 $('reset').hidden=!fold(k)||score;
 $('take').replaceChildren();$('part').replaceChildren();
 for(const id of p.instruments)option($('take'),id,k==='09p'&&id==='O'?'Drifting organ':k==='lantern'&&id==='P'?'Two grands':instruments[id]);
 option($('part'),-1,'All '+p.voices.length+' voices');
 p.voices.forEach((v,i)=>option($('part'),i,v+' · solo'));
 $('part').value=solo;$('take').value=m;
 $('take').disabled=solo>=0;
 $('end').textContent=fmt(p.span);seek.max=p.span;
 if(location.hash!=='#'+k)try{history.replaceState(null,'','#'+k)}catch{}
 document.title=p.title+' · The Book of Hours';
 hints()
}
function hints(){
 let k=p.code;
 $('hint').textContent=score?'Touch a system to hear it. The score follows the player.':
 solo>=0?'One voice on the study piano. Select all voices to return to the recital.':
 fold(k)?'Drag to turn the strip. Pinch or double-tap to read the notes.':
 route(k)?'Touch a path to change it. A turn already passed takes you back to the fork.':
 k==='return'?'Trade hands at any instant to hear the same tune over the other bass.':
 k==='25f'?'Turn the table to find the answering hand at the far end of the piece.':
 k==='09p'?'Try the fixed organ at the last bell, then change back to the drifting one.':
 k==='panes'?'Each window has five singers. Choose a voice to find its place in the glass.':
 k==='24f'?'Wait for the empty space after the twenty-five voices meet.':
 'Choose a voice to follow it alone on the study piano.'
}
function instrument(r){
 if(fold(r.code))return Ribbon(scene,r.score);
 if(['09p','09f','after'].includes(r.code))return Bank(scene,r.score,{'09p':'prelude','09f':'fugue','after':'after'}[r.code]);
 if(r.code==='lantern'||r.code==='hour'){
   const c=scene.getContext('2d');
   const adapt=z=>({...z,notes:z.notes.map(n=>[...n.slice(0,5),0,0,0,0,n[5]])});
   const film=r.code==='lantern',doc=film?{main:adapt(r),encore:adapt(works.hour)}:adapt(r);
   return {draw(_,t){
     c.save();c.setTransform(scene.width/1280,0,0,scene.height/720,0,0);
     (film?paint:rose)(c,t,doc);c.restore()
   }}
 }
 const style=route(r.code)?Orchard:r.code==='stay'||r.code==='panes'?Glass:r.code==='08f'?Day:
 [Morning,Day,Afternoon,Night,Brass][watch(r.code)];
 return style(scene,r)
}
function select(r){
 const replace=r.p!==p;
 if(replace){
   stage?.destroy?.();stage=null;scene.width=scene.width;
   $('blind').href='blind.html?piece='+encodeURIComponent(r.p.code);
   p=r.p;seen='';$('page').removeAttribute('src');$('pagenum').textContent='';
 }
 m=r.m;solo=r.solo;scene.dataset.fixed=String(m==='F');
 caption();dirty=true;
 if(!stage&&!score)stage=instrument(p);
 if(solo>=0)stage?.focus?.(solo);
}
function scorePage(q,force=false){
 const i=Math.max(0,p.systems.findLastIndex(x=>x[0]<=q+.0005));
 const [start,num,a,b]=p.systems[i];
 $('pdf').href=p.file+'#page='+num;
 if(!score||!force&&seen===p.code+i)return;
 seen=p.code+i;
 const url=p.file.replace('books/','plates/').replace('.pdf','-'+num+'.png');
 if($('page').getAttribute('src')!==url){
   $('page').src=url;
   const next=p.pages.find(t=>t[1]>num);
   if(next){let img=new Image();img.src=url.replace('-'+num+'.png','-'+next[1]+'.png')}
 }
 $('pagenum').textContent='p. '+num;
 const h=$('page').height;
 $('cursor').style.top=(a*100)+'%';$('cursor').style.height=((b-a)*100)+'%';
 leaf.scrollTop=Math.max(0,Math.min(h*a-18,h*(a+b)/2-leaf.clientHeight*.5));
}
$('page').onload=()=>{if(score)scorePage(quarter(concert.position()),true)};
$('paper').onclick=e=>{
 const rect=$('page').getBoundingClientRect(),y=(e.clientY-rect.top)/rect.height;
 const num=Number($('pagenum').textContent.slice(3)),rows=p.systems.filter(r=>r[1]===num);
 const cost=r=>Math.abs(y-(r[2]+r[3])/2);
 if(rows.length)jump(Math.max(0,time(rows.sort((a,b)=>cost(a)-cost(b))[0][0])-.065),true);
};
function view(asScore){
 score=asScore;document.body.classList.toggle('read',score);
 leaf.hidden=!score;scene.hidden=score;
 $('reset').hidden=score||!fold(p.code);
 $('sceneTab').setAttribute('aria-pressed',!score);$('scoreTab').setAttribute('aria-pressed',score);
 if(!score&&!stage){stage=instrument(p);stage?.focus?.(solo)}
 if(!score)$('pagenum').textContent='';
 seen='';dirty=true;hints();resize();show(concert.position())
}
function show(t){
 let q=quarter(t),bar=1+q/p.meter;
 seek.value=t;seek.style.setProperty('--pos',cap(t/p.span*100,0,100)+'%');
 $('now').textContent=fmt(t);
 const n=Math.ceil(writtenBar(p.end)-1);
 $('count').textContent='Bar '+Math.min(n,Math.floor(writtenBar(q)))+' / '+n;
 scorePage(q);
 if(!score)stage?.draw(bar,t,concert.moving());
 dirty=false
}
function resize(){
 const w=$('frame').clientWidth,d=Math.min(2,1552/Math.max(w,1),window.devicePixelRatio||1);
 if(!score&&scene.width!==Math.round(w*d)){scene.width=Math.round(w*d);scene.height=Math.round(w*d*9/16)}
 seen='';dirty=true
}
new ResizeObserver(resize).observe($('frame'));
const slow=matchMedia('(prefers-reduced-motion: reduce)');
function render(ts){
 requestAnimationFrame(render);
 if(freeze)return;
 concert.tick();
 if(dirty||concert.moving()&&ts-lastFrame>(slow.matches?400:33)){
   lastFrame=ts;show(concert.position())
 }
}
function play(){if(concert.running())concert.halt();else concert.start()}
$('play').onclick=play;
function skip(n){const k=seq[current()+n];if(k)travel(k)}
$('prev').onclick=()=>skip(-1);$('next').onclick=()=>skip(1);
$('cue').onclick=()=>jump(Math.max(0,time(p.cue)-.16),true);
$('repeat').onclick=()=>{repeat=!repeat;$('repeat').setAttribute('aria-pressed',repeat);if(concert.running())jump(concert.position())};
$('reset').onclick=()=>{stage?.reset?.();dirty=true};
$('wide').onclick=()=>{
 const big=document.body.classList.toggle('big');
 $('wideIcon').setAttribute('href',big?'#close':'#open');
 $('wide').setAttribute('aria-label',$('wide').title=big?'Restore view':'Expand view');
 scrollTo(0,0);resize()
};
$('sceneTab').onclick=()=>view(false);$('scoreTab').onclick=()=>view(true);
seek.oninput=()=>{
 if(!freeze){was=concert.running();freeze=true;concert.halt()}
 show(Number(seek.value))
};
seek.onchange=()=>{const t=Number(seek.value);freeze=false;jump(t,was)};
seek.onpointercancel=()=>{if(freeze)seek.onchange()};
function voice(i,resume=true){
 solo=i;$('part').value=i;$('take').disabled=i>=0;stage?.focus?.(i);dirty=true;hints();
 if(!resume)return;
 let t=concert.position();
 if(i>=0){
   const ns=p.notes.filter(n=>n[5]===i);
   if(ns.length&&(t<ns[0][0]-.7||t>ns[ns.length-1][1]))t=Math.max(0,ns[0][0]-.14)
 }
 jump(t)
}
$('part').onchange=()=>voice(+$('part').value);
function take(n){
 m=n;$('take').value=n;scene.dataset.fixed=String(m==='F');voice(-1)
}
$('take').onchange=()=>{if($('take').value!=='P')$('piano').checked=false;take($('take').value)};
$('piano').onchange=()=>take(normal(p.code));
function menu(index){
 const el=$('list');el.replaceChildren();$('times').replaceChildren();
 watches.forEach((name,j)=>button($('times'),name,()=>menu(j),index===j));
 const choose=k=>{$('menu').close();travel(k)};
 function add(tag,name,text,papa){
   const e=document.createElement(tag);e.className=name;e.textContent=text;papa.appendChild(e);return e
 }
 const count=index===4?seq.length-48:6;
 for(let t=0;t<count;t++){
   const i=index*6+t,row=add('div',index===4?'row extra':'row','',el);
   if(index<4){
     add('span','index',numbers[i]+'  ·  '+keys[i],row);
     for(let j=0;j<2;j++){
       const k=seq[i*2+j],a=works[k],b=button(row,'',()=>choose(k),k===p.code);
       add('small','',j?'Fugue':'Prelude',b);add('span','',a.title,b)
     }
   }else{
     const k=seq[48+t],a=works[k];
     add('span','index',a.label,row);
     const b=button(row,a.title,()=>choose(k),k===p.code);add('small','',fmt(a.span),b)
   }
 }
 if(!$('menu').open)$('menu').showModal();$('menu').scrollTop=0
}
$('programme').onclick=()=>menu(watch(p.code));
$('cabinet').onclick=()=>menu(4);
$('phoneAbout').onclick=$('about').onclick=()=>$('note').showModal();
document.querySelectorAll('.dismiss').forEach(b=>b.onclick=()=>b.closest('dialog').close());
document.querySelectorAll('dialog').forEach(d=>d.onclick=e=>{if(e.target===d&&e.clientX<d.getBoundingClientRect().left||e.target===d&&e.clientX>d.getBoundingClientRect().right)d.close()});
document.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.altKey||e.metaKey||e.ctrlKey)return;
 if(e.key==='Escape'&&document.body.classList.contains('big'))return $('wide').click();
 if(e.target.tagName==='SELECT'||e.target.tagName==='INPUT'&&e.target!==seek)return;
 if(e.key===' '){if(e.target.tagName==='BUTTON'&&e.target!==$('play'))return;e.preventDefault();play()}
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   e.preventDefault();const d=e.key==='ArrowRight'?1:-1;
   if(e.shiftKey)skip(d);else jump(concert.position()+5*d)
 }
 if(e.key==='s')view(!score);
 if(e.key==='f')$('wide').click();
 if(e.key==='r')$('repeat').click()
});
function fromHash(){
 const [k,anchor]=location.hash.slice(1).split('@');
 if(!Object.hasOwn(works,k)){travel('01p');return}
 if(!/^[1-9][0-9]{0,3}$/.test(anchor)){travel(k);return}
 const bar=Number(anchor);
 travel(k,0,false,'P');
 const q=k==='19f'?(bar>=53?156+(bar-53)*2:(bar-1)*3):(bar-1)*p.meter;
 if(q<p.end){view(true);jump(time(q),false)}
}
window.addEventListener('hashchange',fromHash);
const sound=$('small'),steps=Echoes.times,segments=[];
let line=-1;
function mark(){
 const t=sound.currentTime;
 const j=Math.max(0,steps.findLastIndex(x=>x<=t));
 const slot=Math.min(j>>1,4);
 const [x,y,width,height]=j<8?[5.4+22.6*slot,j%2?24.8:16.7,21.9,6.9]:
   t<Echoes.turns[0]?[14,42.9,80,22.4]:
   t<steps[9]?[14,66.8,23,22.4]:t<steps[12]?[37,66.8,17,22.4]:t<Echoes.turns[1]?[54,66.8,25,22.4]:[76,66.8,18,22.4];
 const bar=$('glint');
 Object.assign(bar.style,{left:x+'%',top:y+'%',width:width+'%',height:height+'%'});
 if(line!==y&&$('proof').open&&$('sheet').clientHeight){
   line=y;
   requestAnimationFrame(()=>{
     const box=$('proofPage');
     const bottom=bar.offsetTop+bar.offsetHeight;
     const shift=cap(bottom-box.clientHeight+25,0,$('sheet').offsetHeight-box.clientHeight);
     $('sheet').style.transform='translateY('+(-shift)+'px)'
   })
 }
 segments.forEach((b,n)=>b.setAttribute('aria-pressed',n===slot&&!sound.paused))
}
function listen(i){
 sound.currentTime=Math.max(0,steps[i]-.11);
 sound.play().catch(()=>{});
 mark()
}
['I · VIII','XIII · XIV','XIX · XX','Clock · Hour','Chorale'].forEach((l,i)=>segments.push(button($('lessons'),l,()=>listen(i*2),false)));
$('sheet').onclick=e=>{
 const r=$('sheet').getBoundingClientRect(),u=(e.clientX-r.left)/r.width,v=(e.clientY-r.top)/r.height;
 listen(v>.4?v>.64?9:8:cap(Math.floor((u-.05)/.226),0,3)*2+(v>.24?1:0))
};
$('echoes').onclick=()=>{concert.halt();$('proof').showModal();$('proof').scrollTop=0;line=-1;listen(0)};
$('proof').onclose=()=>sound.pause();
sound.onpause=sound.onplaying=sound.ontimeupdate=mark;
$('sheet').querySelector('img').onload=()=>{line=-1;mark()};
window.studyReady=new Promise((resolve,reject)=>{
 const study=document.createElement('script');study.src='study.js';study.onload=resolve;study.onerror=reject;document.head.appendChild(study)
});
fromHash();resize();requestAnimationFrame(render)
})();
