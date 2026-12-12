const $=id=>document.getElementById(id),g=$('stage').querySelector('canvas').getContext('2d');
const audio=new Audio(),clamp=(v,l=0,h=1)=>Math.min(h,Math.max(l,v)),clock=u=>Math.floor(u/60)+':'+String(Math.floor(u%60)).padStart(2,'0');
const actives=(ids,k)=>ids.forEach(id=>$(id).setAttribute('aria-pressed',String(id===k)));
const views=['Theatre','Roll','Parts'],allNumbers=n=>Array.from({length:n},(_,i)=>i+1);
let ed='air',view='Theatre',idx=0,shown=-1,part,track,mode='cycle',queue=[],raf=0,lastFrame=-1,poster=true,focus=-1,silent=false,ac,osc=[],runID=0,fallback=false,previous=-1,drag=false,changing=false,pending=null;
const scenes=[
 ['The stairs are made of octaves. As one strand grows faint, a higher one takes its place.','The upper voice cuts into Bach’s opening. The two birds trace their own lines and keep stealing the lead.'],
 ['The pulse stays put while the groups of notes slide across it.','Listen through the bright top line for the moving centre of the trio.'],
 ['The spacing between the bells is part of the tune. Each pitch sets one shell swinging.','Two directions of the gigue finally have to dance at once. The last steps stay in tempo.'],
 ['The urgent outer hands enclose a more hesitant middle line.','A chromatic cross meets a subject that keeps asking for one more voice. Save the major third for the last moment.'],
 ['A tattoo passes from hand to hand. Look for the places where a sustained note leaves the run exposed.','The fifth voice is a visitor. It has its own tune and its own way of stopping.'],
 ['The keyboard opens in octaves, breaks into speech twice, then leaves the last D for the fugue.','Three statements of the ground end up in different registers. In Air a new high line intrudes before F major arrives.'],
 ['The chorale has long breaths. The quick line anticipates the argument in the fugue.','The lower choir is pompous. The upper one grows impatient and steals its subject. Watch the alto in bar 28.'],
 ['A woven figure rests on B♭ and D. The next E♭ arrives while those notes still hang in the air.','Watch the last drop go dark. Four beats later the bass changes the scale of everything above it. Then the harmony gives way to C♭.'],
 ['The same notes return at slightly different pitches as the commas accumulate.','Four singers take turns in a circle. In Air the positions drift with the successive entries.'],
 ['The singer has just settled into the aria when the keyboard runs away.','A steadily sung chorale has to keep its composure between two quicker speakers.'],
 ['Two parts exchange an idea with almost no room to spare.','One player cannot let go of C. The other voices have to stop and teach it how to come back in.'],
 ['Give each chord the space of a choir taking breath.','A response to Bach’s unfinished fugue. Listen for the fifth voice entering from far below the alto.'],
 ['The ground moves under a melody full of small turns.','The distances between the canons grow. The folk songs at the end are the players putting down their books.'],
 ['The two halves of the canon look into one another. Listen to the hidden middle.','The Royal Theme finds its way up from C minor. Each new key makes F♯ minor sound a little less remote.'],
 ['A drone holds the landscape still while the tune skips above it.','The four lines of a chorale converge. The brief common passage is the reward for hearing them separately.'],
 ['The bass comes to life before the two feet begin their argument.','Follow the two pedal parts. The distance between them contracts until they seem to be a single instrument.'],
 ['The cradle keeps moving underneath a tune that cannot quite go to sleep.','The children keep dodging the cadence. Wait through the eclipse for the lowest voice. He still has to sing the tune.'],
 ['The knocks are very short against the held notes.','As the watchman moves toward dawn the same room brightens, one altered note at a time.'],
 ['A single pulse supports four different kinds of step.','The four meters coincide every twelve common beats. At the end the rings close around the same bourrée.'],
 ['One line leaps between strings. Try hearing the low notes as a separate player.','One violin divides into twenty-one players. Follow the low plucked strand into the first cello and back out of it. The counter tracks membership, including rests.'],
 ['The friends plead for the traveller to stay. Their sixths return when the coach leaves.','Each player leaves behind a partial of one B♭. In Air, listen for the fourth part stepping out of the spectrum to blow the last call.'],
 ['A slow dance for someone who is gone.','The first half draws the image. The exact reverse of its notes takes it apart. On the way home the inner lines gain weight.'],
 ['Six scale degrees become an entire ground.','The long scale passes through twelve pitch levels. In Air the tuning itself drifts until the open fifth starts beating, then recovers.'],
 ['Under a succession of Bach’s fugue openings, the bass walks through all twenty-four keys.','Listen for the two voices from the beginning of the book. Three octave canons climb the spiral. In Air the first answer has space to speak.'],
 ['','Two musicians read one line from opposite ends of the table.'],
 ['','The four hands move at different speeds. The fastest arrives last and they finish together.'],
 ['','Four lines take each of the twenty-four possible orders. Look for the B–A–C–H figure.'],
 ['','A listener walks around four players. The strip has only one side. Across the silence the first violin turns its opening upside down.'],
 ['','A new encore. The horn begins on the final B. The opening duet rises a semitone into C, gathers companions and leaves two players behind.']
];
const excerpts=[[3,0,0,19],[1,1,1,19],[8,1,96,23],[19,1,141,25],[28,0,61,19],[20,1,160,25],[21,1,222,65],[22,1,130,22],[24,1,207,58]];
function programme(k){
 mode=k;$('program').value=mode;
 queue=mode==='highlights'?excerpts:(mode==='concert'?[1,3,7,8,17,20,21,22,23,24]:mode==='last'?[20,21,22,23,24]:mode==='appendix'?allNumbers(ed==='air'?5:4).map(i=>i+24):allNumbers(library[ed].length)).map(i=>[i,0,0,0]);
}
function cut(item,edition=ed){
 let [n,j,q,d]=item,o=library[edition][n-1],m=o.m[j];let st=(j?o.cut:0)+Theatre.when(q,m.b);return[st,d?Math.min(st+d,o.seconds):o.seconds]
}
function list(){
 $('list').replaceChildren();$('mobile').replaceChildren();
 queue.forEach((item,j)=>{
  let [no,k]=item,o=library[ed][no-1],label=mode==='highlights'?o.m[k].title:o.key,[a,b]=cut(item);
  if(mode==='cycle'&&(j===0||j===24||j===27||j===28)){
   let tag=document.createElement('div');tag.className='group';tag.textContent=j===0?'The 24 pairs':j===24?'Appendix':j===27?'Walking quartet':'Encore';$('list').append(tag)
  }
  let el=document.createElement('button');el.id='rec'+j;el.onclick=()=>load(j,true);
  for(let s of [o.roman,label,clock(b-a)]){let span=document.createElement(s===clock(b-a)?'small':'span');span.textContent=s;el.append(span)}
  $('list').append(el);$('mobile').add(new Option(o.roman+' · '+label,j))
 })
}
function active(){
 document.querySelectorAll('#list button').forEach(e=>e.classList.toggle('active',e.id==='rec'+idx));
 let row=$('rec'+idx),div=$('list');if(row){if(row.offsetTop<div.scrollTop||row.offsetTop+row.offsetHeight>div.scrollTop+div.clientHeight)div.scrollTop=Math.max(0,row.offsetTop-div.clientHeight*.26)}
 $('mobile').value=idx;actives(['air','ink'],ed);
}
function video(m,seconds){Theatre.draw(g,1440,810,m,seconds,view,focus)}
function now(){return pending===null?audio.currentTime||0:pending}
function resetVoices(){stopNotes();silent=false;focus=-1;audio.muted=false;$('hear').textContent='Solo';$('hear').setAttribute('aria-pressed','false')}
function locate(){return track.cut>0&&now()>=track.cut?1:0}
function isf(){return shown===1||track.cut===0}
function local(){return Math.max(0,now()-(shown===1?track.cut:0))}
function mark(label,fn){let b=document.createElement('button');b.textContent=label;b.onclick=fn;$('marks').append(b)}
function describe(){
 shown=locate();part=track.m[shown];resetVoices();
 $('name').textContent=part.title;$('signature').textContent=part.roman+'  ·  '+track.key+'  /  '+(part.no>24?'Extra':part.pre?'Prelude':'Fugue');
 $('note').textContent=scenes[part.no-1][part.pre?0:1];
 for(let k of ['pre','fug'])$(k).hidden=!track.cut;
 actives(['pre','fug'],part.pre?'pre':'fug');
 $('voice').replaceChildren();$('voice').add(new Option('All voices',-1));part.voices.forEach((name,j)=>$('voice').add(new Option((j+1)+' · '+name,j)));$('voice').value=-1;
 controls()
}
function controls(){
 $('marks').replaceChildren();
 for(let [beat,label] of part.cues){let at=Theatre.when(beat,part.b);mark(label+'  '+clock(at),()=>jump((shown?track.cut:0)+at))}
 $('hear').disabled=focus<0;
 if(focus>=0)mark('Next entrance →',()=>{let next=part.e.find(x=>x[4]===focus&&x[0]>local()+.22)||part.e.find(x=>x[4]===focus);if(next)jump((shown?track.cut:0)+Math.max(0,next[0]-.32))});
 $('help').textContent=focus>=0?silent?'Study solo uses a simple flute voice, synchronized to the recording.':'The highlighted line is brighter. Press Solo to hear it on its own.':mode==='highlights'?'The next scene follows automatically. Picking a cue opens the full piece.':'Switch Ink and Air at the same beat. The times above start at the beginning of this movement.'
}
function stopNotes(){for(let [e,o] of osc){try{o.stop()}catch{}}osc=[];previous=-1}
function schedule(){
 if(!silent||!ac||!part.lines||focus<0||audio.paused||audio.seeking||audio.readyState<2)return;
 let t=local(),now=ac.currentTime;if(previous>=0&&Math.abs((t-previous)-(now-lastCtx))>.155)stopNotes();
 lastCtx=now;previous=t;osc=osc.filter(([n,o])=>n[1]+.1>t);
 for(let n of part.lines[focus]){
  if(n[0]>t+.16)break;if(n[1]<t+.013||osc.some(a=>a[0]===n))continue;
  let time=now+Math.max(0,n[0]-t),end=now+n[1]-t;
  let o=ac.createOscillator(),k=ac.createGain();o.type='triangle';o.frequency.value=440*2**((n[2]+n[8]/100-69)/12);
  k.gain.setValueAtTime(0,time);k.gain.linearRampToValueAtTime(.105*clamp(n[3]/75,.2,1.18),Math.min(end,time+.021));k.gain.setTargetAtTime(0,end,.019);
  o.connect(k);k.connect(ac.destination);o.start(time);o.stop(end+.081);osc.push([n,o])
 }
}
let lastCtx=0;
function dismiss(){poster=false;$('poster').hidden=true}
function switchMode(m){
 mode=m;programme(m);list();load(0,true)
}
function selectVoice(i){
 dismiss();stopNotes();focus=i;
 if(i<0){resetVoices()}controls();refresh()
}
function hear(){
 if(focus<0)return;
 if(silent){audio.muted=false;silent=false;stopNotes()}
 else{
  try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();ac.resume();silent=true;audio.muted=true;if(audio.paused)run()}
  catch{$('notice').textContent='Solo playback needs Web Audio in this browser.'}
 }
 $('hear').textContent=silent?'Ensemble':'Solo';$('hear').setAttribute('aria-pressed',String(silent));controls()
}
function refresh(){
 if(!track)return;if(locate()!==shown)describe();
 let z=now(),[begin,end]=cut(queue[idx]);
 $('clock').textContent=clock(Math.max(0,z-begin))+' / '+clock(end-begin);
 $('play').textContent=audio.paused?'Play':'Pause';
 if(!drag)$('seek').value=clamp((z-begin)/(end-begin))*1000;
 $('division').hidden=!track.cut||mode==='highlights';
 if(track.cut)$('division').style.left=(track.cut/track.seconds*100)+'%';
 if(poster){let m=library[ed][20].m[1];video(m,m.b[488]+.24)}else video(part,local());
}
function tick(ms){
 if(!audio.paused){
   if(mode==='highlights'&&now()>=cut(queue[idx])[1]-.02&&!changing&&!drag){forward(true);return}
   schedule();if(ms-lastFrame>29||lastFrame<0){refresh();lastFrame=ms}
   raf=requestAnimationFrame(tick)
 }else refresh()
}
function run(){
 dismiss();let n=runID;$('notice').textContent='';
 if(audio.ended||now()>=cut(queue[idx])[1]-.04)setTime(cut(queue[idx])[0]);
 audio.play().catch(e=>{if(n===runID&&e.name!=='AbortError')$('notice').textContent=audio.error?'Extract the entire folder and open index.html next to the ink and air folders.':'Press Play to resume audio.'})
}
function setTime(t){stopNotes();pending=t;try{audio.currentTime=t;if(audio.readyState>0)pending=null}catch{}}
function load(n,play=false,at=null){
 if(n<0||n>=queue.length)return;
 runID++;changing=true;stopNotes();cancelAnimationFrame(raf);audio.pause();if(play)dismiss();
 idx=n;track=library[ed][queue[n][0]-1];shown=-1;
 let start=at===null?cut(queue[n])[0]:at;
 let file=ed+'/'+String(track.no).padStart(2,'0')+'.mp3';
 audio.src=source(file);
 pending=clamp(start,0,track.seconds-.06);setTime(pending);
 describe();active();refresh();if(play)run()
}
function flip(target){
 if(ed===target)return;
 let running=!audio.paused,was=queue[idx],j=locate(),old=track.m[j],oldTime=local(),beat=Theatre.at(oldTime,old.b);
 ed=target;programme(mode);list();let newIndex=queue.findIndex(item=>item[0]===was[0]);
 if(newIndex<0){load(queue.length-1,running);$('notice').textContent='La porta stretta is exclusive to Air. Ink ends with the walking quartet.';return}
 let next=library[ed][was[0]-1],m=next.m[j],z=Theatre.when(beat,m.b)+(j?next.cut:0);
 let [a,b]=cut(queue[newIndex]);load(newIndex,running,clamp(z,a,b-.09))
}
function jump(t){
 dismiss();if(mode==='highlights'){
  let n=track.no;programme('cycle');list();idx=n-1;active()
 }
 setTime(t);refresh();run()
}
function forward(auto=false){
 if(auto&&idx===queue.length-1){audio.pause();setTime(cut(queue[idx])[1]-.015);refresh();return}
 load((idx+1)%queue.length,true)
}
function toggle(){if(audio.paused)run();else audio.pause()}
function setView(k){dismiss();view=k;actives(views,k);refresh()}
function expand(){
 if(document.fullscreenElement)document.exitFullscreen();
 else if(document.body.classList.contains('big')){document.body.classList.remove('big');$('full').textContent='Expand'}
 else{const big=()=>{document.body.classList.add('big');$('full').textContent='Shrink'};if($('room').requestFullscreen)$('room').requestFullscreen().catch(big);else big()}
}
let blob='';
function source(file){
 let tag=$(file);if(!tag)return file;
 if(blob)URL.revokeObjectURL(blob);
 let s=atob(tag.textContent),raw=new Uint8Array(s.length);for(let i=0;i<s.length;i++)raw[i]=s.charCodeAt(i);blob=URL.createObjectURL(new Blob([raw],{type:'audio/mpeg'}));return blob
}
audio.preload='metadata';audio.onloadedmetadata=()=>{if(pending!==null){audio.currentTime=pending;pending=null}changing=false;refresh()};
audio.onplaying=()=>{changing=false;cancelAnimationFrame(raf);lastFrame=-1;raf=requestAnimationFrame(tick)};
audio.onpause=()=>{stopNotes();refresh()};audio.onwaiting=()=>stopNotes();audio.onseeked=()=>{pending=null;refresh()};
audio.onended=()=>{if(!changing)forward(true)};
audio.onerror=()=>{$('notice').textContent='Unable to play this file. Open index.html from the extracted folder, with both audio folders beside it.'};
$('stage').onclick=toggle;$('play').onclick=toggle;$('next').onclick=()=>forward();
$('prev').onclick=()=>load((idx-1+queue.length)%queue.length,true);
$('pre').onclick=()=>jump(0);$('fug').onclick=()=>jump(track.cut);$('voice').onchange=()=>selectVoice(+$('voice').value);$('hear').onclick=hear;
$('mobile').onchange=()=>load(+$('mobile').value,true);$('program').onchange=()=>switchMode($('program').value);
$('tour').onclick=()=>switchMode('highlights');
$('home').onclick=e=>{e.preventDefault();audio.pause();poster=true;$('poster').hidden=false;programme('cycle');list();load(0);window.scrollTo(0,0)};
$('full').onclick=expand;document.onfullscreenchange=()=>{$('full').textContent=document.fullscreenElement?'Shrink':'Expand'};
for(let k of views)$(k).onclick=()=>setView(k);
for(let k of ['ink','air'])$(k).onclick=()=>flip(k);
$('seek').oninput=()=>{drag=true;dismiss();let [a,b]=cut(queue[idx]);setTime(a+($('seek').value/1000)*(b-a));refresh()};
$('seek').onchange=$('seek').onblur=()=>{drag=false;refresh()};
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey||e.ctrlKey||e.target.matches('select,input,textarea')||e.code==='Space'&&e.target.matches('button,summary'))return;
 let a=e.key.toLowerCase();if(a===' '){e.preventDefault();toggle()}
 if(a==='v')setView(views[(views.indexOf(view)+1)%3]);if(a==='a'||a==='i')flip(a==='a'?'air':'ink');
 if(a==='f'||a==='escape'&&document.body.classList.contains('big'))expand();
 if(['arrowleft','arrowright'].includes(a)){e.preventDefault();dismiss();let [b,z]=cut(queue[idx]);setTime(clamp(now()+(a==='arrowleft'?-5:5),b,z-.05));refresh()}
});
programme(mode);list();actives(views,view);load(0);
