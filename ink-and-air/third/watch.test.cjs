// Run with node --test watch.test.cjs. Exercise the real controls with a
// deterministic clock. No network, installed packages or audio device needed.
const assert=require('node:assert/strict');
const {test}=require('node:test');
const vm=require('node:vm');
const source=require('node:fs').readFileSync(__dirname+'/watch.js','utf8');

function fixture(){
  class View {
    children=[];
    classList={add(){},remove(){}};
    style={setProperty(){}};
    hidden=true;
    set textContent(text){this.children=[];this.text=text;}
    get textContent(){return this.text;}
    get lastChild(){return this.children.at(-1);}
    append(item){this.children.push(item);}
    click(){this.onclick();}
    setAttribute(k,v){this[k]=v;}
    reportValidity(){return true;}
    showModal(){this.open=true;}
    close(){this.open=false;}
    focus(){}
  }
  const nodes={},el=id=>nodes[id]??=new View(),audio=el('piano');
  const timers=new Map(),saved=new Map();
  let next=0;
  const document={
    getElementById:el,createElement:()=>new View(),addEventListener(){},
    querySelectorAll:()=>[],querySelector:()=>el('pad').open
  };
  Object.assign(audio,{
    currentTime:0,paused:true,ended:false,loads:0,plays:0,readyState:0,
    load(){this.loads++;this.paused=true;this.ended=false;this.readyState=0;this.currentTime=0;this.error=null;},
    metadata(){this.readyState=1;this.onloadedmetadata();},
    play(){this.plays++;this.paused=false;this.ended=false;this.onplay();return Promise.resolve();},
    pause(){this.paused=true;this.onpause();},
    move(t){this.currentTime=t;this.ontimeupdate();},
    finish(t){this.move(t);this.ended=true;this.pause();this.onended();}
  });
  const tracks=['04f','05p'].map(code=>({
    code,title:code,label:'Fugue IV',meter:4,end:176,names:[],seconds:178,
    clock:Array.from({length:353},(_,i)=>i/2),
    systems:[{first:1,w:100,h:20,edges:Array.from({length:45},(_,j)=>100*j/44)}]
  }));
  vm.runInNewContext(source,{
    document,window:{Tracks:tracks,addEventListener(){}},location:{hash:''},
    navigator:{},history:{replaceState(){}},Image:View,matchMedia:()=>({matches:false}),
    localStorage:{getItem:k=>saved.get(k),setItem:(k,v)=>saved.set(k,v)},
    requestAnimationFrame(){},cancelAnimationFrame(){},
    setTimeout(fn){timers.set(++next,fn);return next;},clearTimeout(id){timers.delete(id);}
  });
  audio.metadata();
  const tick=()=>{for(const [id,fn] of [...timers])if(timers.delete(id))fn();};
  const at41=()=>{el('from').value=40;el('to').value=42;el('cycle').click();audio.move(161);};
  return {audio,el,tick,at41,saved,document};
}

test('one automatic recovery, then a bar retry with loop and saved notes intact',()=>{
  const {audio,el,tick,at41,saved}=fixture();
  el('mark').click();el('remark').value='Listen here';el('entry').onsubmit({preventDefault(){}});
  const notes=[...saved];
  at41();tick(); // progress since the initial play
  assert.equal(audio.loads,0);
  tick();
  assert.equal(audio.loads,1);assert.equal(audio.currentTime,161);
  audio.move(0); // transient reset while loading metadata
  assert.equal(el('measure').textContent,'Bar 41 of 44');
  audio.metadata();assert.equal(audio.currentTime,161);
  tick();tick();tick();
  assert.equal(audio.loads,1);assert.equal(audio.paused,true);
  assert.equal(el('error').lastChild.textContent,'Retry from bar 41');
  el('error').lastChild.click();audio.metadata();
  assert.equal(audio.currentTime,160);assert.equal(audio.paused,false);
  audio.move(168);assert.equal(audio.currentTime,156);
  assert.deepEqual([...saved],notes);
});

test('a short file cannot skip the rest of the piece or break the loop',()=>{
  const {audio,el,at41}=fixture();
  at41();audio.finish(161);
  assert.equal(audio.src,'04f.mp3');assert.equal(audio.paused,true);
  el('play').click();audio.metadata();
  assert.equal(audio.currentTime,160);
  el('repeat').click(); // clear loop
  audio.finish(178);
  assert.equal(audio.src,'05p.mp3');assert.equal(audio.paused,false);
});

test('pause, editing and switching pieces cancel any pending reload',()=>{
  const {audio,el,at41,tick,document}=fixture();
  at41();tick();el('play').click();tick();tick();assert.equal(audio.loads,0);
  el('play').click();el('mark').click();tick();assert.equal(audio.loads,0);
  el('pad').close();el('play').click();document.hidden=true;tick();assert.equal(audio.loads,0);
  el('next').click();document.hidden=false;el('play').click();tick();
  assert.equal(audio.loads,0);assert.equal(audio.paused,true);
});

test('an explicit media error can be retried without changing piece',()=>{
  const {audio,el,at41,tick}=fixture();
  at41();audio.error={code:2};audio.onerror();tick();
  assert.equal(audio.loads,0);assert.equal(audio.src,'04f.mp3');
  el('error').lastChild.click();audio.metadata();
  assert.equal(audio.currentTime,160);assert.equal(audio.plays,2);
});
