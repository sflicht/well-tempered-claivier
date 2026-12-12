$('poster').onclick=e=>{e.stopPropagation();if(e.target.tagName!=='BUTTON')toggle()};
// Bookmark format contains only typed musical values. Imported data never
// becomes markup, an asset URL or an executable instruction.
const key='inkandair.passages.2';
let bookmarks=[];
function valid(x){
 let ok=x&&['air','ink'].includes(x.ed)&&Number.isInteger(x.no)&&x.no>0&&x.no<=library[x.ed].length&&Number.isFinite(x.t)&&x.t>=0&&views.includes(x.view)&&['written','well','mean','equal'].includes(x.tuning)&&['score','chapel','hall','studio'].includes(x.roomMode)&&[.5,.75,.9,1,1.15,1.3].includes(x.speed)&&Number.isInteger(x.colour)&&x.colour>=-1&&x.colour<Instrument.names.length&&Number.isFinite(x.space)&&x.space>=0&&x.space<=2;
 if(!ok)return false;
 let tr=library[x.ed][x.no-1],m=tr.m[tr.cut&&x.t>=tr.cut?1:0];
 return x.t<tr.seconds&&Number.isInteger(x.focus)&&x.focus>=-1&&x.focus<m.voices.length&&
 (!x.loop||Array.isArray(x.loop)&&x.loop.length===2&&x.loop.every(Number.isFinite)&&x.loop[0]>=0&&x.loop[1]<=tr.seconds&&x.loop[1]-x.loop[0]>.1)&&
 Array.isArray(x.seats)&&x.seats.length===m.voices.length&&x.seats.every(s=>s&&Number.isInteger(s.patch)&&s.patch>=-1&&s.patch<Instrument.names.length&&Number.isFinite(s.gain)&&s.gain>=0&&s.gain<=1.8&&Number.isFinite(s.pan)&&Math.abs(s.pan)<=1&&typeof s.solo==='boolean'&&typeof s.mute==='boolean')
}
try{bookmarks=JSON.parse(localStorage.getItem(key)||'[]').filter(valid).slice(0,100)}catch{}
function persist(){
 bookmarks=bookmarks.slice(0,100);
 try{localStorage.setItem(key,JSON.stringify(bookmarks))}catch{info('Bookmarks last for this session. Use Export to keep them.')}
 annotations('saved')
}
function save(){
 let {tuning,roomMode,colour,space,speed}=band;
 let b={ed,no:track.no,path:track.path,t:clamp(now(),0,track.seconds-.02),focus,view,loop:loop?.slice(),tuning,roomMode,colour,space,speed,studio,seats:part.voices.map((_,i)=>({...band.seat(part,i)}))};
 if(valid(b)){bookmarks.unshift(b);persist();toast('Passage saved')}
}
function restore(b){
 halt();endTrial();ed=b.ed;if(b.no===30&&typeof b.path==='string'&&/^[01]{3}$/.test(b.path))library.air[29]=gardenPaths[b.path];programme('cycle');list();
 const {tuning,roomMode,colour,space,speed}=b;Object.assign(band,{tuning,roomMode,colour,space,speed});$('speed').value=speed;
 studio=hasRecords&&b.studio===true;$('sound').value=studio?'studio':'live';load(b.no-1,false,b.t);
 band.mix.set(part,b.seats.map(s=>({...s})));focus=b.focus;loop=b.loop?.slice()||null;
 if(loop&&(now()<loop[0]||now()>=loop[1]))setTime(loop[0]);
 loopUI();setView(b.view);if(tab==='mixer')drawMixer();if(tab==='find')search();run()
}
function annotations(kind){
 let box=$('annotations');box.replaceChildren();ann=kind;box.hidden=!kind;active(['saved','entries'],kind);
 if(kind==='entries'){
   for(let [q,i,title] of part.entries.slice().sort((a,b)=>a[0]-b[0])){
     const t=Theatre.when(q,part.b),row=element('div');
     row.append(button(clock(t)+'   '+part.voices[i]+'   ·   '+title,()=>{jump(offset()+Math.max(0,t-.25));focus=i;setView('Parts');if(tab==='mixer')drawMixer()}));box.append(row)
   }
 }else if(kind==='saved'){
    let bar=element('div');
    let file=element('input');file.type='file';file.accept='.json';file.hidden=true;
    file.onchange=async()=>{
      try{let f=file.files[0];if(!f)return;if(f.size>1e6)throw Error();let data=JSON.parse(await f.text());if(!Array.isArray(data)||!data.every(valid))throw Error();bookmarks=data.concat(bookmarks);persist()}catch{info('Choose a JSON file exported from this player.')}
    };
    let link=button('Export',()=>{
      let a=element('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(bookmarks)],{type:'application/json'}));a.download='My-passages.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
    });link.disabled=!bookmarks.length;
    bar.append(link,button('Import',()=>file.click()),file);box.append(bar);
    if(!bookmarks.length)box.append(element('p','Save a moment to keep its position, mix and loop here.','intro'));
    bookmarks.forEach((b,i)=>{
      let row=element('div'),tr=library[b.ed][b.no-1],m=tr.m[tr.cut&&b.t>=tr.cut?1:0];
      row.append(button(tr.roman+'  ·  '+m.title+'  ·  '+clock(b.t)+'  /  '+b.ed+(b.loop?' ↻':''),()=>restore(b)),button('Remove',()=>{bookmarks.splice(i,1);persist()}));box.append(row)
    })
 }
}
$('stage').onclick=screenClick;$('play').onclick=toggle;$('next').onclick=()=>load((idx+1)%queue.length,true);
$('prev').onclick=()=>load((idx-1+queue.length)%queue.length,true);
$('pre').onclick=()=>jump(0);$('fug').onclick=()=>jump(track.cut);
$('program').onchange=()=>switchMode($('program').value);$('tour').onclick=$('start').onclick=()=>switchMode('highlights');$('begin').onclick=()=>switchMode('cycle');
$('home').onclick=e=>{e.preventDefault();halt();endTrial();poster=true;$('poster').hidden=false;view='Theatre';active(views,view);programme('cycle');list();load(0);panel('book');window.scrollTo(0,0)};
$('full').onclick=expand;
$('loop').onclick=$('resetLoop').onclick=repeat;
$('left').onclick=()=>{if(loop&&now()<loop[1]-.35){loop[0]=Math.max(cut()[0],now());loopUI()}else toast('Choose a start before the end')};
$('right').onclick=()=>{if(loop&&now()>loop[0]+.35){loop[1]=Math.min(cut()[1],now());loopUI();setTime(loop[0]);refresh()}else toast('Choose an end after the start')};
$('variant').onclick=()=>trial(true);$('whole').onclick=()=>trial(false);
$('entries').onclick=()=>annotations(ann==='entries'?'':'entries');$('saved').onclick=()=>annotations(ann==='saved'?'':'saved');$('save').onclick=save;
$('how').onclick=()=>$('guide').showModal();$('close').onclick=()=>$('guide').close();
$('sound').hidden=!hasRecords;$('sound').value=studio?'studio':'live';
$('sound').onchange=()=>{if(custom){endTrial();describe()}changeSound($('sound').value==='studio');if(studio)toast('Playing the studio recording')};
$('speed').onchange=()=>{let speed=+$('speed').value;band.change({speed});record.playbackRate=speed};
$('volume').oninput=()=>{record.volume=band.master=+$('volume').value/100;band.update()};record.volume=band.master;
$('reset').onclick=()=>{resetBand();refresh()};
for(let k of views)$(k).onclick=()=>setView(k);
for(let k of ['book','find','mixer'])$(k).onclick=()=>panel(k);
for(let k of ['ink','air'])$(k).onclick=()=>flip(k);
let wasRunning=false;
$('seek').oninput=()=>{
  if(!drag){wasRunning=playing();drag=true;halt()}
  dismiss();let [a,b]=cut(),t=a+($('seek').value/10000)*(b-a);setTime(t);
  if(loop&&(t<loop[0]||t>loop[1])){loop=null;loopUI()}refresh()
};
$('seek').onchange=$('seek').onblur=()=>{if(drag){drag=false;if(wasRunning)run();else refresh()}};
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey||e.ctrlKey||$('guide').open||e.target.matches('select,input,textarea')||e.code==='Space'&&e.target.matches('button,summary'))return;
 let a=e.key.toLowerCase();if(a===' '){e.preventDefault();toggle()}
 if(a==='v')setView(views[(views.indexOf(view)+1)%views.length]);if(a==='a'||a==='i')flip(a==='a'?'air':'ink');
 if(a==='f'||a==='escape'&&document.body.classList.contains('big'))expand();if(a==='l')repeat();
 if(['arrowleft','arrowright'].includes(a)){e.preventDefault();dismiss();let [b,z]=loop||cut();setTime(clamp(now()+(a==='arrowleft'?-5:5),b,z-.05));refresh()}
});
$('windows').onclick=()=>{
 halt();endTrial();ed='air';programme('cycle');list();setView('Theatre');load(30,true);panel('mixer')
};
$('garden').onclick=()=>{
 halt();endTrial();ed='air';programme('cycle');list();panel('book');setView('Theatre');load(29,true)
};
function chooseFork(i,pick){
 if(track.no!==30||part.forks[i]===pick)return;
 const t=now(),when=Theatre.when(24*(1+i),part.b),running=playing(),old=part;
 const route=part.forks.slice();route[i]=pick;
 const chosen=gardenPaths[route.join('')],next=chosen.m[0];
 band.seat(old,0);band.mix.set(next,band.mix.get(old));
 library.air[29]=chosen;
 const past=when<=t;
 if(studio||past||when-t<2*band.speed||document.hidden){
    halt();studio=false;$('sound').value='live';
    load(idx,running,past?Math.max(0,when-1.2):t,true)
 }else{
    // Keep already-sounding notes and change only the unqueued suffix.
    // The clock and the music up to the fork are identical in both routes.
    track=band.track=chosen;
    if(band.channels.has(old)){band.channels.set(next,band.channels.get(old));band.channels.delete(old)}
    band.events=next.e.map(e=>({m:next,e,start:e[0]}));describe(true)
 }
 loop=null;loopUI();refresh();if(tab==='find')search()
}
for(let i=0;i<3;i++)for(let bit=0;bit<2;bit++)$('path'+i+bit).onclick=()=>chooseFork(i,bit);
keyboard();programme(mode);list();active(views,view);load(0);panel('book');
document.fonts?.ready.then(()=>refresh());
