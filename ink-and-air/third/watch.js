'use strict';
const $=id=>document.getElementById(id);
const tracks=window.Tracks,a=$('piano'),key=window.Recital?.key||'clAIvier.lastwatch.notes.v1';
const str=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const count=m=>Math.round(m.end/m.meter);
const ms=m=>Array.from({length:count(m)+1},(_,j)=>m.clock[Math.round(j*m.meter*2)]);
const path=(m,j)=>'score/'+m.code+'-'+j+'.webp';
const label=m=>m.label+' · '+m.key;
const album=window.Recital?.title||'The Last Watch';
const points=window.Recital?tracks.map(x=>x.listen):[16,29,18,32,32,37,23,7,5,25,17,27,19,53,19,30];
let i=0,m=tracks[i],times=ms(m),bar=1,row=-1,loop=null,raf=null,saved=[],draft=null,link='',persistent=true;
function make(tag,txt,parent,go){
  const node=document.createElement(tag);
  node.textContent=txt;
  if(go)node.onclick=go;
  parent.append(node);
  return node;
}
const choices=[];
const phone=matchMedia('(max-width:620px)');
let detail=true;
tracks.forEach((x,j)=>{
  if(j%2===0){
    const group=make('div','',$('list'));
    make('span',x.label.split(' ')[1],group);
    make('em',x.key,group);
  }
  const button=make('button',x.label.split(' ')[0],$('list').lastChild,()=>select(j,true));
  button.setAttribute('aria-label',label(x));choices.push(button);
  make('option',label(x),window.Recital?.menu(j)||$('menu')).value=j;
});
$('menu').onchange=()=>select(Number($('menu').value),true);
function current(t){
  let lo=0,hi=times.length-1;
  while(hi-lo>1){const mid=(lo+hi)>>1;if(times[mid]<=t)lo=mid;else hi=mid;}
  return lo+1;
}
function show(t){
  const b=current(t);
  $('elapsed').textContent=str(t);
  $('seek').value=t;
  $('seek').style.setProperty('--point',Math.min(100,t/m.seconds*100)+'%');
  if(bar===b&&row!==-1)return;
  bar=b;
  $('measure').textContent='Bar '+bar+' of '+count(m);
  $('backbar').disabled=bar<=1;
  $('forthbar').disabled=bar>=count(m);
  const r=m.systems.findIndex((s,j)=>b>=s.first&&b<s.first+s.edges.length-1);
  const s=m.systems[r];
  if(row!==r){
    row=r;
    const line=$('line');
    line.src=path(m,r);
    line.alt=label(m)+', bars '+s.first+'–'+(s.first+s.edges.length-2);
    line.style.aspectRatio=s.w+' / '+s.h;
    if(m.systems[r+1])new Image().src=path(m,r+1);
    else if(tracks[i+1])new Image().src=path(tracks[i+1],0);
  }
  const e=s.edges,j=bar-s.first;
  $('tint').style.left=e[j]+'%';
  $('tint').style.width=(e[j+1]-e[j])+'%';
  frameBar();
}
function frameBar(){
  if(row<0)return;
  const s=m.systems[row],j=bar-s.first,e=s.edges;
  const center=(e[j+1]+e[j])/200;
  const zoom=phone.matches&&detail?Math.min(2.65,865/$('desk').clientWidth,89/(e[j+1]-e[j])):1;
  const shift=Math.max(0,Math.min(zoom-1,zoom*center-.5));
  $('paper').style.width=(zoom*100)+'%';
  $('paper').style.left=(-shift*100)+'%';
}
window.addEventListener('resize',frameBar);
$('size').onclick=()=>{
  detail=!detail;
  $('size').textContent=detail?'Full line':'Enlarge';
  frameBar();
};
function update(){
  if(pending!==null||retry)return;
  if(loop&&!a.paused&&a.currentTime>=times[loop[1]]){jump(loop[0]);return;}
  show(a.currentTime);
}
function frame(){
  update();
  if(!a.paused)raf=requestAnimationFrame(frame);
}
function button(){
  $('play').setAttribute('aria-label',a.paused?'Play':'Pause');
  $('glyph').setAttribute('d',a.paused?'M6 3L21 12L6 21Z':'M5 3H10V21H5ZM14 3H19V21H14Z');
}
// A short buffer wait is normal. Allow one reload per movement only while
// the listener is still playing it. No delayed callback ever calls play()
// after a pause, manual seek, note, or change of movement.
let timer=null,attempt=0,reloaded=false,retry=null,pending=null;
function disarm(){
  clearTimeout(timer);timer=null;
}
function monitor(){
  if(timer!==null||a.paused||a.ended||retry)return;
  const position=a.currentTime;
  timer=setTimeout(()=>{
    timer=null;
    if(a.paused||a.ended||retry)return;
    if(position!==a.currentTime||document.hidden||document.querySelector('dialog[open]')){
      monitor();return;
    }
    if(reloaded){interrupted('Playback stalled.');return;}
    reloadAt(pending??position);
  },6500);
}
function reloadAt(t){
  reloaded=true;
  a.load();
  seek(t,true);
}
function interrupted(message){
  disarm();attempt++;
  const b=loop?Math.min(loop[1],Math.max(loop[0],bar)):bar;
  retry=()=>reloadAt(times[b-1]);
  a.pause();button();
  $('error').textContent=message+' ';
  const action=make('button','Retry from bar '+b,$('error'),retry);
  action.style.textDecoration='underline';
}
function start(){
  if(retry){retry();return;}
  const id=++attempt;
  $('error').textContent='';
  a.play().catch(err=>{
    if(id!==attempt)return;
    if(err.name!=='AbortError')interrupted('Playback stopped.');
    button();
  });
  monitor();
}
a.onplay=()=>{button();cancelAnimationFrame(raf);frame();monitor()};
a.onpause=()=>{if(a.paused){disarm();button();cancelAnimationFrame(raf)}};
a.onloadedmetadata=()=>{
  if(pending===null||!a.readyState)return;
  const t=pending;pending=null;
  if(Math.abs(a.currentTime-t)>.1)a.currentTime=t;
};
a.ontimeupdate=update;
a.onended=()=>{
  if(!a.ended||retry)return;
  disarm();
  if(a.currentTime+1<m.seconds){interrupted('The recording ended early.');return;}
  if(loop){jump(loop[0],true);return;}
  if(i+1<tracks.length)select(i+1,true);
};
a.onerror=()=>{if(a.error)interrupted('The recording could not load.')};
function reset(){
  loop=null;$('repeat').textContent='Loop';$('repeat').classList.remove('active');$('loopbox').hidden=true;
}
function seek(t,play=false){
  disarm();attempt++;
  retry=null;$('error').textContent='';
  if(loop&&(t<times[loop[0]-1]||t>=times[loop[1]]))reset();
  if(a.error)a.load();
  pending=a.readyState===0?t:null;
  a.currentTime=t;show(t);
  if(play)start();else monitor();
}
function jump(b,play=false){seek(times[Math.min(count(m),Math.max(1,b))-1],play)}
function select(j,play=false,at=1){
  if(j<0||j>=tracks.length)return;
  reset();a.pause();row=-1;reloaded=false;
  i=j;m=tracks[i];times=ms(m);
  window.Recital?.select(i);
  $('menu').value=i;
  choices.forEach((el,n)=>el.setAttribute('aria-current',String(n===i)));
  $('title').textContent=m.title;
  $('caption').textContent=label(m)+'  ·  '+m.names.length+' voices';
  $('cue').textContent=m.note;
  $('hear').textContent='Hear from bar '+Math.max(1,points[i]-2);
  $('duration').textContent=str(m.seconds);
  $('seek').max=m.seconds;
  $('book').href=album.replaceAll(' ','-')+'.pdf#page='+m.page;
  $('prev').disabled=i===0;$('next').disabled=i===tracks.length-1;
  $('error').textContent='';
  document.title=m.label+' · '+m.title+' · '+album;
  a.src=m.code+'.mp3';
  if('mediaSession' in navigator&&window.MediaMetadata)
    navigator.mediaSession.metadata=new MediaMetadata({title:m.title,artist:label(m),album});
  try{history.replaceState(null,'','#'+m.code+(at>1?'.'+at:''))}catch{}
  jump(at,play);button();
}
$('seek').oninput=()=>seek(Number($('seek').value));
$('hear').onclick=()=>{reset();jump(points[i]-2,true)};
$('play').onclick=()=>a.paused?start():a.pause();
$('prev').onclick=()=>select(i-1,true);
$('next').onclick=()=>select(i+1,true);
$('backbar').onclick=()=>jump(bar-1);
$('forthbar').onclick=()=>jump(bar+1);
$('measure').onclick=()=>jump(bar,true);
$('paper').onclick=event=>{
  const rect=$('paper').getBoundingClientRect();
  const percent=100*(event.clientX-rect.x)/rect.width,s=m.systems[row];
  const j=s.edges.slice(1).findIndex(x=>x>percent);
  jump(s.first+(j===-1?s.edges.length-2:j),true);
};
$('repeat').onclick=()=>{
  if(loop||!$('loopbox').hidden){reset();return;}
  $('from').max=$('to').max=count(m);
  $('from').value=bar;$('to').value=Math.min(count(m),bar+3);
  $('loopbox').hidden=false;
};
$('cycle').onclick=()=>{
  for(const id of ['from','to'])if(!$(id).value||!$(id).reportValidity())return;
  const from=Number($('from').value),to=Number($('to').value);
  loop=[Math.min(from,to),Math.max(from,to)];
  $('repeat').textContent='Stop ↻ '+loop.join('–');
  $('repeat').classList.add('active');
  $('loopbox').hidden=true;
  jump(loop[0],true);
};
$('unloop').onclick=reset;
document.addEventListener('keydown',ev=>{
  if(ev.code!=='Space'||ev.repeat||document.querySelector('dialog[open]')||ev.target.closest('button,a,input,select,textarea'))return;
  ev.preventDefault();$('play').click();
});
function loadLink(){
  const [code,b]=location.hash.slice(1).split('.');
  select(Math.max(0,tracks.findIndex(x=>x.code===code)),false,parseInt(b,10)||1);
}
window.addEventListener('hashchange',loadLink);
function noteCount(){
  $('notes').textContent='Notebook'+(saved.length?' · '+saved.length:'');
  if(!persistent)$('privacy').textContent='Local saving is unavailable. Copy your notes before leaving this page.';
}
try{
  const s=JSON.parse(localStorage.getItem(key)||'[]');
  saved=s.filter(n=>Number.isInteger(n.i)&&tracks[n.i]&&Number.isInteger(n.bar)&&n.bar>=1&&n.bar<=count(tracks[n.i])&&typeof n.text==='string');
}catch{persistent=false}
function persist(){
  try{localStorage.setItem(key,JSON.stringify(saved))}catch{persistent=false}
  noteCount();
}
const pad=$('pad');
function panel(edit){
  $('journal').hidden=edit;$('entry').hidden=!edit;
  $('topic').textContent=edit?'In the margin':'Notebook';
  if(!pad.open)pad.showModal();
  pad.scrollTop=0;
}
function where(n){return label(tracks[n.i])+' · bar '+n.bar}
function pencil(n){
  a.pause();draft=n;
  $('location').textContent=where(n);
  $('remark').value=n.text;
  $('discard').textContent=saved.includes(n)?'Delete note':'Cancel';
  panel(true);$('remark').focus();
}
$('mark').onclick=()=>pencil({i,bar,text:''});
$('entry').onsubmit=ev=>{
  ev.preventDefault();draft.text=$('remark').value.trim()||'Listen again';
  if(!saved.includes(draft))saved.push(draft);
  persist();pad.close();
};
$('discard').onclick=()=>{
  if(!saved.includes(draft)){pad.close();return}
  if($('discard').textContent!=='Confirm deletion'){$('discard').textContent='Confirm deletion';return}
  saved=saved.filter(x=>x!==draft);persist();notebook();
};
function notebook(){
  const leaves=$('leaves');leaves.replaceChildren();
  let data=album+' · The Well-Tempered clAIvier\n';
  if(!saved.length)make('p','Use Mark bar when a phrase catches your ear.',leaves);
  for(const n of saved.slice().sort((x,y)=>x.i-y.i||x.bar-y.bar)){
    const div=make('div','',leaves);
    make('button','Edit',div,()=>pencil(n)).className='edit';
    make('button',where(n),div,()=>{pad.close();select(n.i,true,Math.max(1,n.bar-2))});
    make('p',n.text,div);
    data+='\n'+where(n)+'\n'+n.text+'\n';
  }
  if(link)URL.revokeObjectURL(link);
  link=URL.createObjectURL(new Blob([data],{type:'text/plain;charset=utf-8'}));
  $('download').href=link;
  $('copy').textContent='Copy notes';
  $('copy').disabled=!saved.length;$('download').hidden=!saved.length;
  $('copy').onclick=async()=>{
    try{await navigator.clipboard.writeText(data);$('copy').textContent='Copied'}
    catch{$('copy').textContent='Use Save text file'}
  };
  panel(false);
}
$('notes').onclick=notebook;
$('about').onclick=()=>$('preface').showModal();
document.querySelectorAll('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
noteCount();loadLink();
