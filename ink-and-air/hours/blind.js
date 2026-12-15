(function(){
'use strict';
const $=id=>document.getElementById(id), text=(id,t)=>{$(id).textContent=t};
const works=window.Trials, find=k=>works.find(w=>w.code===k);
const names=w=>[w.previous,'The Book of Hours'];
const readings=['A','B'];
const bookKey='clAIvier.samehands.1', memory={};
let safe=true;
function read(key){
 try{return localStorage.getItem(bookKey+key)}catch(e){safe=false;return null}
}
function write(key,value){
 try{localStorage.setItem(bookKey+key,value)}catch(e){safe=false}
 text('storage',safe?'Saved in this browser':'Temporary · save a copy')
}
function rounds(k){
 if(!memory[k]){
   try{memory[k]=JSON.parse(read('.'+k)||'[]')}catch(e){memory[k]=[];safe=false}
 }
 return memory[k]
}
function fresh(k){
 const a={order:crypto.getRandomValues(new Uint8Array(1))[0]&1,heard:[false,false],vote:'',shown:false,notes:[]};
 rounds(k).push(a);return a
}
const name=(r,i)=>r.shown?names(p)[r.order^i]:readings[i];
const answer=(w,r)=>'A · '+names(w)[r.order]+'     /     B · '+names(w)[r.order^1];
const choice=r=>r.vote==='='?'No preference':r.vote?'Keep '+r.vote:'Undecided';
const bars=w=>'bars '+w.first+'–'+(w.first+w.bars.length-1);
const label=w=>w.label+' · '+w.key;
const description=w=>label(w)+' · '+bars(w);
const completed=w=>rounds(w.code).some(r=>r.vote);
const meaningful=r=>r.vote||r.notes.length;
const entries=()=>works.flatMap(w=>rounds(w.code).map((r,n)=>({w,r,n}))).filter(x=>meaningful(x.r));
function el(parent,tag,value,onClick){
 const node=document.createElement(tag);node.textContent=value;
 if(onClick)node.onclick=onClick;
 parent.append(node);return node
}
const pressed=(b,on)=>b.setAttribute('aria-pressed',String(!!on));
let p,r,editing=null,scrub=false,wasPlaying=false;
const engine=new BlindAudio.Comparison(paint,i=>{
 if(!r.heard[i]){r.heard[i]=true;save(p);decision()}
});
function save(w){
 write('.'+w.code,JSON.stringify(rounds(w.code)));
 const n=entries().reduce((a,x)=>a+x.r.notes.length,0);
 text('total',n||'')
}
function catalogue(){
 const count=works.filter(completed).length;
 text('progress',count+' of '+works.length+' rated');
 $('piece').replaceChildren();
 let group;
 works.forEach((w,i)=>{
   if(i%12===0){group=el($('piece'),'optgroup','');group.label=['Dawn','Forenoon','Afternoon','Night','Cabinet'][i/12]}
   group.append(new Option((completed(w)?'✓  ':'')+label(w),w.code))
 });
 $('piece').value=p.code;
 text('onward',count===works.length?'See notebook ›':'Next unrated ›')
}
function select(w,round=null){
 if(p)engine.stop();
 p=w;r=round||rounds(w.code).at(-1)||fresh(w.code);
 engine.select(w,r.order);scrub=false;
 write('.last',w.code);save(w);
 if(!window.Standalone){
   $('home').href='./#'+p.code;
   try{history.replaceState(null,'','?piece='+w.code)}catch(e){}
 }
 text('heading',p.label);text('subhead',p.key+'   ·   '+bars(p));
 $('time').max=p.q;$('repeat').value='off';
 $('ticks').replaceChildren();$('bars').replaceChildren();
 $('track').classList.toggle('dense',p.bars.length>8);
 p.bars.forEach((q,i)=>{
   const left=(100*q/p.q)+'%';
   el($('ticks'),'i','').style.left=left;
   const b=el($('bars'),'button',p.first+i,()=>engine.jump(q,true));
   b.setAttribute('aria-label','Play from bar '+(p.first+i));b.style.left=left;
   b.style.width=Math.min(11,98/p.bars.length)+'%'
 });
 catalogue();paint();decision();margins()
}
function step(d=1,unrated=false){
 let i=works.indexOf(p);
 for(let j=0;j<works.length;j++){
   i=(i+d+works.length)%works.length;
   if(!unrated||!completed(works[i])){select(works[i]);window.scrollTo(0,0);return}
 }
 openBook()
}
$('piece').onchange=()=>select(find($('piece').value));
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('onward').onclick=()=>step(1,true);
readings.forEach((s,i)=>$(s).onclick=()=>engine.toggle(i));
$('pause').onclick=()=>engine.toggle();
$('restart').onclick=()=>engine.jump(0,true);
$('tandem').onclick=()=>{
 if(engine.chain){engine.pause();return}
 $('repeat').value='off';engine.mode='off';engine.play(0,0,true)
};
$('repeat').onchange=()=>engine.loop($('repeat').value);
$('time').oninput=()=>{
 if(!scrub){scrub=true;wasPlaying=engine.busy;engine.pause()}
 engine.q=Number($('time').value);pointer()
};
function finishScrub(){
 if(!scrub)return;
 scrub=false;engine.jump(engine.q,wasPlaying)
}
$('time').onchange=$('time').onpointercancel=$('time').onblur=finishScrub;
function linkScore(n){
 $('fullScore').hidden=!r.shown||!!window.Standalone;
 if($('fullScore').hidden)return;
 $('fullScore').href='./#'+p.code+'@'+n;
 text('fullScore','Open bar '+n+' in the Hours score ›')
}
function pointer(){
 const q=engine.position(),b=BlindAudio.whichBar(p,q),n=p.first+b;
 if(!scrub)$('time').value=q;
 $('ticks').style.setProperty('--at',100*q/p.q+'%');
 if($('bars').children[b].getAttribute('aria-current')!=='true'){
   [...$('bars').children].forEach((v,i)=>v.setAttribute('aria-current',String(i===b)));
   linkScore(n);
   $('time').setAttribute('aria-valuetext','Bar '+n);
   $('annotate').querySelector('span').textContent='Note · '+n;
   $('annotate').setAttribute('aria-label','Write a note at bar '+n)
 }
}
const icons=['<path fill="currentColor" d="M6 4L20 12L6 20Z"/>','<path d="M8 5V19M16 5V19" style="stroke-width:3"/>'];
function paint(){
 const on=engine.busy,j=engine.side;
 readings.forEach((s,i)=>{
   const btn=$(s),active=on&&i===j,act=active?'Pause':'Play';
   btn.querySelector('.who').textContent=r.shown?name(r,i):act+' '+s;
   btn.setAttribute('aria-label',act+' '+s+(r.shown?' · '+name(r,i):''));
   pressed(btn,active)
 });
 pressed($('tandem'),engine.chain);
 $('pause').setAttribute('aria-label',on?'Pause':'Play '+readings[j]);
 $('pause').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+icons[+on]+'</svg>';
 text('status',engine.error?'The pair could not load. Tap either reading to retry.':
   engine.waiting?'Opening both readings…':engine.between?'Now B…':
   engine.chain?'A, then B from the same bar.':
   engine.sound?'Playing '+readings[j]+' · Tap '+readings[1-j]+' to switch on this beat.':
   engine.q>=p.q?'End of '+readings[j]+' · Play either reading from the start.':
   engine.q>0?'Paused · Tap either reading to continue.':'One grand, one touch. Tap A or B to compare the writing.');
 pointer()
}
function tick(){if(engine.sound&&!scrub)pointer();requestAnimationFrame(tick)}
const ballots=[...$('vote').children];
function decision(){
 const ready=r.heard.every(Boolean);
 ballots.forEach(b=>{b.disabled=!ready||r.shown;pressed(b,b.dataset.v===r.vote)});
 text('prompt',r.shown?'Your blind choice':'Which would you keep?');
 $('instructions').hidden=r.shown;
 text('instructions',r.vote?'Choice saved. You can keep the answer hidden.':
   ready?'Choose a reading or mark them equal.':
   r.heard.some(Boolean)?'Hear '+readings[r.heard.indexOf(false)]+' before choosing.':'Hear both readings to choose.');
 $('answer').hidden=$('again').hidden=!r.shown;
 $('reveal').disabled=!r.vote;$('reveal').hidden=r.shown;
 linkScore(p.first+engine.bar);
 text('key',r.shown?answer(p,r):'');text('hint',r.shown?p.hint:'')
}
ballots.forEach(b=>b.onclick=()=>{
 if(!r.heard.every(Boolean)||r.shown)return;
 r.vote=b.dataset.v;save(p);decision();catalogue()
});
function reveal(w,round){
 if(!round.vote)return;
 round.shown=true;save(w);
 if(round===r){decision();paint();margins()}
}
$('reveal').onclick=()=>reveal(p,r);
$('again').onclick=()=>select(p,fresh(p.code));

function note(w,round,x){
 engine.pause();
 editing={w,round,x};
 text('markFor',label(w));
 $('bar').replaceChildren();
 w.bars.forEach((_,i)=>$('bar').add(new Option(w.first+i,w.first+i)));
 $('bar').value=x?.bar??(w.first+engine.bar);
 $('side').value=x?.side??readings[engine.side];
 $('words').value=x?.words||'';
 $('editor').showModal();$('words').focus()
}
$('annotate').onclick=()=>note(p,r,null);
$('editForm').onsubmit=e=>{
 e.preventDefault();
 const words=$('words').value.trim();
 if(!words){$('words').focus();return}
 const {w,round,x}=editing;
 const value={bar:Number($('bar').value),side:$('side').value,words};
 if(x)Object.assign(x,value);else round.notes.push(value);
 round.notes.sort((a,b)=>a.bar-b.bar);
 save(w);$('editor').close();margins();
 if($('book').open)pages()
};
function mark(parent,w,round,x){
 const row=el(parent,'div','');row.className='mark';
 el(row,'button','▷  '+x.side+' · bar '+x.bar,()=>{
   $('book').close();
   if(w!==p||round!==r)select(w,round);
   if(x.side==='Both'){$('repeat').value='off';engine.mode='off'}
   engine.play(x.side==='B'?1:0,w.bars[x.bar-w.first],x.side==='Both');
   window.scrollTo(0,0)
 });
 el(row,'button','Edit',()=>note(w,round,x));
 el(row,'button','Delete',()=>{
   round.notes.splice(round.notes.indexOf(x),1);save(w);
   row.replaceChildren();
   el(row,'button','Note removed · Undo',()=>{
     round.notes.push(x);round.notes.sort((a,b)=>a.bar-b.bar);
     save(w);margins();if($('book').open)pages()
   });
   if($('book').open)margins()
 });
 el(row,'p',x.words)
}
function margins(){
 const m=$('margins');m.replaceChildren();
 if(r.notes.length){
   const a=el(m,'article','');
   r.notes.forEach(x=>mark(a,p,r,x))
 }
}
function pages(){
 const items=entries(),list=$('pages');list.replaceChildren();
 const shown=items.filter(x=>x.r.shown);
 const tally=[0,0,0];
 shown.forEach(({r})=>tally[r.vote==='='?2:r.order^(r.vote==='B'?1:0)]++);
 text('summary',!items.length?'Your choices and bar notes will appear here.':
   shown.length?'Revealed rounds · Earlier text '+tally[0]+' · The Book of Hours '+tally[1]+' · No preference '+tally[2]:
   'Your edition keys are still sealed.');
 $('download').disabled=$('copy').disabled=!items.length;
 items.forEach(({w,r:round,n})=>{
   const article=el(list,'article','');
   el(article,'button',description(w)+(n?' · round '+(n+1):''),()=>{
     $('book').close();select(w,round);window.scrollTo(0,0)
   });
   el(article,'div',choice(round));
   if(round.shown)el(article,'p',answer(w,round));
   else if(round.vote)el(article,'button','Reveal this pair',()=>{reveal(w,round);pages()});
   round.notes.forEach(x=>mark(article,w,round,x))
 })
}
function openBook(){
 engine.pause();$('identities').checked=false;text('exportStatus','');$('fallback').hidden=true;
 pages();$('book').showModal();$('book').scrollTop=0
}
$('openBook').onclick=openBook;
function exportText(){
 const out=['The Well-Tempered clAIvier','Blind listening  ·  Same grand and performance controls  ·  Composition',''];
 for(const {w,r,n} of entries()){
   out.push(description(w)+'  ·  round '+(n+1),choice(r));
   if(r.shown||$('identities').checked)out.push(answer(w,r));
   for(const x of r.notes)out.push('  '+x.side+'  ·  bar '+x.bar+'  —  '+x.words.replace(/\n/g,'\n  '));
   out.push('')
 }
 return out.join('\n')
}
$('download').onclick=()=>{
 const blob=new Blob([exportText()],{type:'text/plain;charset=utf-8'});
 const a=el($('book'),'a','');a.href=URL.createObjectURL(blob);a.download='Listening-notebook.txt';a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),60000)
};
$('copy').onclick=async()=>{
 const value=exportText();
 try{await navigator.clipboard.writeText(value);text('exportStatus','Notebook copied.')}
 catch(e){$('fallback').hidden=false;$('fallback').value=value;$('fallback').select();text('exportStatus','Select and copy the text below.')}
};
$('identities').onchange=()=>{$('fallback').hidden=true;text('exportStatus','')};
$('help').onclick=()=>{engine.pause();$('guide').showModal()};
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey||e.ctrlKey||document.querySelector('dialog[open]')||e.target.matches('select,textarea,input'))return;
 const k=e.key.toLowerCase();
 if(k===' '&&e.target.matches('button:not(.plate):not(#pause),a'))return;
 if(e.repeat&&['a','b',' ','n'].includes(k))return;
 if(k==='a'||k==='b')engine.toggle(k==='a'?0:1);
 else if(k===' ')engine.toggle();
 else if(k==='n')note(p,r,null);
 else if(k==='arrowleft'||k==='arrowright'){
   const i=Math.max(0,Math.min(p.bars.length-1,engine.bar+(k==='arrowleft'?-1:1)));
   engine.jump(p.bars[i])
 }else return;
 e.preventDefault()
});
window.addEventListener('pagehide',()=>engine.pause());
$('home').hidden=!!window.Standalone;
text('credits',window.Credits);
const request=new URLSearchParams(location.search).get('piece');
select(find(request)||find(read('.last'))||find('16f'));
requestAnimationFrame(tick)
})();
