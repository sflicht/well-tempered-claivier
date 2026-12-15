'use strict';
const $=id=>document.getElementById(id),g=$('canvas').getContext('2d');
const clamp=(v,l=0,h=1)=>Math.min(h,Math.max(l,v)),clock=u=>Math.floor(u/60)+':'+String(Math.floor(u%60)).padStart(2,'0');
const pressed=(k,on)=>$(k).setAttribute('aria-pressed',String(on)),active=(ids,k)=>ids.forEach(id=>pressed(id,id===k));
const element=(tag,txt='',cls='')=>{let a=document.createElement(tag);a.textContent=txt;a.className=cls;return a};
const button=(txt,fn,cls='')=>{let a=element('button',txt,cls);a.onclick=fn;return a};
const views=['Theatre','Atlas','Roll','Parts'],numbers=n=>Array.from({length:n},(_,i)=>i+1);
const highlights=[[7,1,100,16],[11,1,148,22],[16,1,19,23],[18,1,256,20],[3,0,0,15],[1,1,2,17],[8,1,95,21],[19,1,144,22],[28,0,61,17],[20,1,160,23],[21,1,230,50],[22,1,130,17],[24,1,207,59]];
// Edition, quarter and voice addresses are independent of the recording clock.
const labs=[
 [1,1,3,16,'Which voice is chasing?','Leave the upper line alone. The running accompaniment vanishes and you can hear the subject lose its footing before the answer.','Upper line alone',[0]],
 [7,1,102,17,'The missing crown','The alto interrupts the tenor. Take away the two bystanders and the dispute becomes a duet.','Tenor & alto',[1,2]],
 [8,1,96,25,'Under the high D','The bass returns four beats after the last D. Remove it. Hear how the same two upper voices suddenly seem to be hanging in the air.','No bass',null,[3]],
 [11,1,148,23,'Who spoils the joke?','Take out the trumpet. Its companions seem to hesitate for no reason. Bring it back to hear what keeps stopping them.','No trumpet',null,[0]],
 [16,1,19,25,'Two feet','The feet imitate one another six and a half beats apart. Listen to them in isolation, then restore the three hands above.','Pedals alone',[3,4]],
 [17,1,207,30,'The father waits','The lowest singer has spent most of the piece waiting. The four other voices cannot make his entrance for him.','Without the father',null,[4]],
 [19,1,141,26,'A private dance','Listen to the sarabande against the gigue. Let the other two dancers join them for the bourrée.','Slow against fast',[0,2]],
 [20,1,38,23,'A change of bow','The violin has been playing its own bass. Follow that low strand into the first cello.','Violin & cello',[0,14]],
 [21,1,234,51,'An imperfect spectrum','A crowd becomes one B♭. Equal temperament spreads the overtones apart. Then the fourth partial leaves the chord and calls from far away.','Equal temperament',null,null,'equal'],
 [23,1,265,12,'Tame the wolf','The two ends of the chain of fifths meet. Take away the meantone tuning and listen to the pulse inside the bare fifth.','Equal temperament',null,null,'equal'],
 [24,1,211,29,'Just the ladder','The opening subject climbs through three octave canons. Keep just those six parts, then replay with all their neighbours.','Six voices',[23,15,16,14,6,0]]
];
const band=new Ensemble(),record=new Audio();
let studio=hasRecords,ed='air',view='Theatre',idx=0,shown=-1,part,track,mode='cycle',queue=[],poster=true,focus=-1;
let drag=false,pending=null,advance=false,loop=null,raf=0,stamp=0,lastTick=-1,labAlt=false,custom=null,tab='book',loading=false,playingIcon=null,ann='',tipTimer;
const playing=()=>studio?!record.paused:band.playing;
function now(){return !studio?band.currentTime:pending??record.currentTime??0}
const locate=()=>track.cut>0&&now()>=track.cut?1:0;
const local=()=>Math.max(0,now()-(shown===1?track.cut:0));
const offset=()=>shown===1?track.cut:0;
function info(msg){$('notice').textContent=msg}
function toast(msg){clearTimeout(tipTimer);$('hint').textContent=msg;$('hint').hidden=false;tipTimer=setTimeout(()=>$('hint').hidden=true,2400)}
function dismiss(){poster=false;$('poster').hidden=true}
function panel(k){
 tab=k;for(let id of ['book','mixer','find'])$(id+'Panel').hidden=k!==id;
 active(['book','mixer','find'],k);
 if(k==='mixer')drawMixer();
 if(k==='find')search();
 if(k==='book')selectRow()
}
function programme(k){
 mode=k;$('program').value=mode;
 queue=mode==='highlights'?highlights:mode==='lab'?labs:(mode==='concert'?[1,3,7,8,17,20,21,22,23,24]:mode==='last'?[20,21,22,23,24]:mode==='appendix'?numbers(ed==='air'?7:4).map(i=>i+24):numbers(library[ed].length)).map(i=>[i,0,0,0]);
}
function cut(item=queue[idx]){
 let [n,j,q,d]=item,o=library[ed][n-1],m=o.m[j];let st=(j?o.cut:0)+Theatre.when(q,m.b);return[st,d?Math.min(st+d,o.seconds):o.seconds]
}
function list(){
 $('list').replaceChildren();
 queue.forEach((item,j)=>{
   let [no,k]=item,o=library[ed][no-1],label=mode==='lab'?item[4]:mode==='highlights'?o.m[k].title:o.key,[a,b]=cut(item);
   if(mode==='cycle'&&[0,24,27,28,29,30].includes(j))$('list').append(element('div',({0:'The 24 pairs',24:'Appendix',27:'Walking quartet',28:'Encore',29:'Play your own path',30:'Five choirs'})[j],'small group'));
   let el=button('',()=>load(j,true));el.id='rec'+j;
   el.append(element('span',o.roman,'tag'),element('span',label),element('small',clock(b-a)));$('list').append(el)
 })
}
function selectRow(){
 document.querySelectorAll('#list button').forEach(e=>e.classList.toggle('active',e.id==='rec'+idx));
 let row=$('rec'+idx),div=$('list');if(row){let y=row.offsetTop-div.offsetTop;if(y<div.scrollTop||y+row.offsetHeight>div.scrollTop+div.clientHeight)div.scrollTop=Math.max(0,y-div.clientHeight*.26)}
 active(['air','ink'],ed)
}
function describe(keep=false){
 let oldPart=part;
 shown=locate();part=track.m[shown];if(!keep)focus=-1;
 let lab=mode==='lab';
 $('forks').hidden=part.no!==30;$('ink').disabled=part.no>=30;
 if(part.no===30){for(let i=0;i<3;i++)active(['path'+i+'0','path'+i+'1'],'path'+i+part.forks[i]);}
 $('name').textContent=lab?queue[idx][4]:part.title;$('signature').textContent=part.roman+'   ·   '+track.key+'  /  '+(part.no===30?'G minor':part.no>24?'Extra':part.pre?'Prelude':'Fugue');
 $('note').textContent=lab?queue[idx][5]:scenes[part.no-1][part.pre?0:1];
 for(let k of ['pre','fug'])$(k).hidden=!track.cut;
 active(['pre','fug'],part.pre?'pre':'fug');
 $('experiment').hidden=!lab;
 if(lab){$('variant').textContent=queue[idx][6];active(['variant','whole'],labAlt?'variant':'whole')}
 $('marks').replaceChildren();
 for(let [beat,label] of part.cues){
   let at=Theatre.when(beat,part.b),el=button(label,()=>jump(offset()+at));
   el.append(element('span',clock(at),'stamp'));$('marks').append(el)
 }
 $('entries').hidden=!part.entries.length;
 if(tab==='mixer'&&(!keep||oldPart!==part))drawMixer();
 if(ann==='entries')annotations('');if(ann==='saved')annotations('saved');
 map()
}
function video(){
 if(poster){frontispiece(g);return}
 if(part.no===31)part.audible=studio?-1:part.voices.reduce((mask,_,i)=>band.factor(part,i)>0?mask|(1<<i):mask,0);
 Theatre.draw(g,1440,810,part,local(),view,focus)
}
function map(){
 const ctx=$('map').getContext('2d'),[a,b]=cut(),X=u=>(u-a)*1440/(b-a);
 ctx.clearRect(0,0,1440,68);
 for(let [j,m] of track.m.entries()){
   let off=j?track.cut:0,bands=new Float32Array(720);
   for(let e of m.e){
     let end=Math.min(719,Math.floor(X(e[1]+off)/2));
     for(let i=Math.max(0,Math.floor(X(e[0]+off)/2));i<=end;i++)bands[i]+=e[3]*(e[7]?1.4:1)
   }
   let high=Math.max(120,...bands);
   for(let i=0;i<720;i++){
      let h=31*Math.sqrt(bands[i]/high);if(!h)continue;
      ctx.fillStyle=m.pre?'#77a6a4':'#c6a374';ctx.globalAlpha=.63+.37*(i%2);ctx.fillRect(i*2,34-h,1.75,h*2)
   }
   ctx.globalAlpha=1;
   if(j===1){ctx.fillStyle='#fff7de';ctx.fillRect(X(off),0,2,68)}
   for(let [q] of m.cues){let x=X(off+Theatre.when(q,m.b));ctx.fillStyle='#ffe4b4';ctx.fillRect(x,0,2,10)}
 }
 if(loop){ctx.fillStyle='#83fccc42';ctx.fillRect(X(loop[0]),0,X(loop[1])-X(loop[0]),68);ctx.fillStyle='#a1efdf';for(let t of loop)ctx.fillRect(X(t),0,2,68)}
}
function refresh(){
 if(!track)return;
 if(locate()!==shown)describe();
 let t=now(),[a,b]=cut(),fraction=clamp((t-a)/(b-a)),running=playing();
 $('clock').textContent=clock(Math.max(0,t-a))+(window.innerWidth<=440?'':' / '+clock(b-a));
 if(playingIcon!==running){
    playingIcon=running;$('play').setAttribute('aria-label',running?'Pause':'Play');$('play').querySelector('path').setAttribute('d',running?'M5 4H10V20H5Z M14 4H19V20H14Z':'M6 3L21 12L6 21Z')
 }
 if(!drag)$('seek').value=fraction*10000;$('cursor').style.left=100*fraction+'%';
 if(part.no===30){
    const q=Theatre.at(t,part.b),next=Math.floor(q/24);
    $('when').textContent=next<3?'Fork '+(next+1)+' in '+Math.ceil(24*(next+1)-q)+' beats':q<96?'Last branch':'The return'
 }
 if(tab==='mixer')meters();
 video()
}
function frame(ms){
 if(!playing())return;
 if(ms-lastTick>32){refresh();lastTick=ms}
 raf=requestAnimationFrame(frame)
}
function spin(){cancelAnimationFrame(raf);raf=requestAnimationFrame(frame)}
function halt(){record.pause();band.pause();cancelAnimationFrame(raf)}
function setTime(t){
 t=clamp(t,0,track.seconds-.002);
 if(!studio){band.seek(t);return}
 pending=t;try{record.currentTime=t;if(record.readyState>0)pending=null}catch{}
}
function run(){
 dismiss();info('');
 if(now()>=cut()[1]-.045||now()<cut()[0]-.1)setTime(cut()[0]);
 const n=stamp;
 try{
   if(studio)record.play().then(()=>{if(n===stamp&&studio)spin()}).catch(e=>{if(n===stamp&&e.name!=='AbortError')info('Press Play to resume, or choose Live.')});
   else {band.play();spin()}
 }catch(e){info('The browser could not start this performance. '+e.message)}
 refresh()
}
function toggle(){if(!playing())run();else{halt();refresh()}}
function load(n,play=false,at=null,keep=false){
 if(n<0||n>=queue.length)return;
 if(!keep)endTrial();stamp++;halt();loading=true;info('');if(play)dismiss();
 idx=n;track=library[ed][queue[n][0]-1];shown=-1;
 let start=clamp(at??cut()[0],0,track.seconds-.04);
 if(!keep){loop=null;loopUI()}
 if(track.no===30&&!keep&&at===null){studio=false;$('sound').value='live'}
 if(studio){record.src=track.no===30?'garden/'+track.path+'.mp3':ed+'/'+String(track.no).padStart(2,'0')+'.mp3';record.playbackRate=band.speed;setTime(start)}
 else{band.load(track,start);pending=null;loading=false}
 describe(keep);selectRow();refresh();if(play)run()
}
function changeSound(useStudio,resume=true){
 if(studio===useStudio)return;
 const t=now(),run=playing()&&resume;halt();studio=useStudio;$('sound').value=studio?'studio':'live';load(idx,run,t,true)
}
function live(){if(studio)changeSound(false);return band}
function advanceTrack(){
 if(advance||drag||loading)return;
 advance=true;
 try{
   if(loop){setTime(loop[0]);if(!playing())run();return}
   if(idx===queue.length-1){halt();setTime(cut()[1]-.018);refresh();return}
   load(idx+1,true)
 }finally{advance=false}
}
setInterval(()=>{if(playing()&&!drag&&!loading&&now()>=(loop?loop[1]:cut()[1])-.012)advanceTrack()},32);
band.finished=()=>{if(!studio)advanceTrack()};
record.preload='metadata';record.onloadedmetadata=()=>{if(!studio)return;loading=false;if(pending!==null){record.currentTime=pending;pending=null}record.playbackRate=band.speed;refresh()};
record.onplaying=()=>{if(studio){loading=false;spin()}else record.pause()};
record.onended=()=>{if(studio&&record.ended)advanceTrack()};
record.onerror=()=>{if(studio){let t=now();changeSound(false,false);info('Recording unavailable. Switched to Live. Press Play to resume.')}};
function fullPiece(){
 if(!queue[idx][3])return;
 endTrial();programme('cycle');idx=track.no-1;list();selectRow();loop=null;loopUI();describe(true)
}
function jump(t,play=true){
 dismiss();fullPiece();loop=null;loopUI();setTime(t);refresh();if(play&&!playing())run()
}
function flip(target){
 if(ed===target)return;if(track.no>=30&&target==='ink'){toast(track.key+' belongs to Air');return}
 if(mode==='lab'&&target==='ink'){toast('Experiments use Air. Opening the full piece.');fullPiece()}
 let running=playing(),was=queue[idx],j=locate(),old=track.m[j],t=now()-(j?track.cut:0),beat=Theatre.at(t,old.b);
 ed=target;programme(mode);list();let ix=queue.findIndex(item=>item[0]===was[0]);
 if(ix<0){load(queue.length-1,running);info('La porta stretta is exclusive to Air. Ink ends with the walking quartet.');return}
 let next=library[ed][was[0]-1],m=next.m[j],z=Theatre.when(beat,m.b)+(j?next.cut:0);
 let [a,b]=cut(queue[ix]);load(ix,running,clamp(z,a,b-.09));if(tab==='find')search()
}
function setView(k){dismiss();view=k;active(views,k);refresh()}
function switchMode(k){
 if(k==="highlights"||k==="lab"){view="Theatre";active(views,view)}
 if(k==='lab'){ed='air';resetBand(false);studio=false;$('sound').value='live'}
 programme(k);list();panel('book');load(0,true)
}
function loopUI(){
 $('loopbar').hidden=!loop;pressed('loop',!!loop);
 if(loop){let start=cut()[0];$('span').textContent=clock(loop[0]-start)+' – '+clock(loop[1]-start)}
 if(track)map()
}
function repeat(){
 if(loop)loop=null;
 else{
   let [a,b]=cut(),t=clamp(now(),a,Math.max(a,b-.75)),q=Theatre.at(local(),part.b),stop=Theatre.when(q+4*part.bar,part.b)+offset();
   if(stop<t+1)stop=b;loop=[t,Math.min(stop,b)];dismiss()
 }
 loopUI();refresh()
}
function expand(){
 if(document.fullscreenElement)document.exitFullscreen();
 else if(document.body.classList.contains('big'))document.body.classList.remove('big');
 else{const big=()=>document.body.classList.add('big');if($('room').requestFullscreen)$('room').requestFullscreen().catch(big);else big()}
}
function screenClick(ev){
 if(poster||!['Parts','Roll'].includes(view)){toggle();return}
 let r=$('canvas').getBoundingClientRect(),x=(ev.clientX-r.left)*1440/r.width,y=(ev.clientY-r.top)*810/r.height,i=-1;
 if(view==='Parts'){
   let n=part.voices.length,step=Math.min(96,554/n),j=Math.round((y-404)/step+(n-1)*.5);if(j>=0&&j<n)i=j
 }else{
   let time=local()+(x-578)*18/1190,d=18;
   for(let e of part.e){
     let h=666-(e[2]-part.lo+2)/(part.hi-part.lo+4)*513;
     if(e[0]<=time+.07&&e[1]>=time-.07&&Math.abs(y-h)<d){d=Math.abs(y-h);i=e[4]}
   }
 }
 if(i<0)toggle();else{focus=focus===i?-1:i;panel('mixer');refresh();$('desk'+i)?.scrollIntoView({block:'nearest'})}
}
