const path=require('path'),fs=require('fs'),vm=require('vm'),assert=require('assert');
const {createCanvas}=require('@napi-rs/canvas');
const canvas=createCanvas(1440,810);
const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
let tags={},idmap={};
class Node{
 constructor(id){this.id=id;this.children=[];this.style={};this.classList={toggle(){},add(){},remove(){},contains(){return false}};this.scrollTop=0;this.offsetTop=0;this.clientHeight=400;this.offsetHeight=30}
 append(c){this.children.push(c);if(c.id)tags[c.id]=c} add(c){this.append(c)}
 querySelector(k){if(k=='canvas')return canvas;throw Error(k)}
 replaceChildren(){this.children=[]}setAttribute(key,v){this[key]=v}
}
for(let id of source.matchAll(/\sid="([\w-]+)"/g))tags[id[1]]=new Node(id[1]);
let document={getElementById:id=>tags[id],body:new Node('body'),createElement:k=>new Node(),querySelectorAll:k=>k==='#list button'?tags.list.children.filter(x=>x.id):[],addEventListener(){}};
class Audio{
 constructor(){this.readyState=4;this.paused=true;this.currentTime=0;this.seeking=false}
 set src(s){this.currentTime=0;this._src=s}
 get src(){return this._src}
 pause(){this.paused=true}
 play(){this.paused=false;return Promise.resolve()}
}
class AC{
 constructor(){this.currentTime=0}
 resume(){}
 createGain(){return {gain:{setValueAtTime(){},linearRampToValueAtTime(){},setTargetAtTime(){}},connect(){}}}
 createOscillator(){return {frequency:{},connect(){},start(){},stop(){}}}
}
const ctx={console,Audio,document,Option:Node,requestAnimationFrame(){return 1},cancelAnimationFrame(){},window:{AudioContext:AC},check:assert,buffer(){canvas.getContext('2d').getImageData(0,0,1,1)},exists:s=>fs.existsSync(path.join(__dirname,'..',s))};
vm.runInNewContext(source.split('<script>')[1].split('</script>')[0]+String.raw`
let tested=0,total=0,renders=0;
for(let edition of ['ink','air']){
 flip(edition);programme('cycle');list();
 check(queue.length===(ed==='air'?29:28));
 for(let j=0;j<queue.length;j++){
    load(j,true);audio.onloadedmetadata();check(exists(audio.src));check(idx===j);check(ed===edition);tested++;
    for(let m of track.m){
      total++;let base=m.pre?0:track.cut;
      check(m.e.length>0);check(m.b[0]===0);
      for(let i=1;i<m.b.length;i++)check(m.b[i]>m.b[i-1]);
      for(let x of m.e)check(x[0]>=0&&x[1]>x[0]&&x[1]<m.duration+2&&x[4]<m.voices.length);
      for(let [q,label] of m.cues)check(q>=0&&q<m.end&&Theatre.when(q,m.b)<m.duration,label);
      setTime(base+.03);refresh();check(part===m);
      for(let mode of views){
       for(let k of [0,.047,.449,.5,.82,.989]){
        Theatre.draw(g,1440,810,m,m.duration*k,mode,-1);renders++;buffer()
       }
      }
      let a=m.e[Math.floor(m.e.length*.64)];setTime(base+(a[0]+a[1])*.5);refresh();selectVoice(a[4]);hear();schedule();
      check(osc.length>0,m.title+' mid-note');hear();selectVoice(-1);check(!audio.muted);
      if(track.no<29){let q=Theatre.at(local(),part.b);flip(ed==='air'?'ink':'air');audio.onloadedmetadata();check(Math.abs(q-Theatre.at(local(),part.b))<.003,m.title+' clock A/B');flip(edition);audio.onloadedmetadata()}
    }
 }
}
for(let m of ['concert','last','appendix','highlights']){
 switchMode(m);audio.onloadedmetadata();
 for(let i=0;i<queue.length;i++){load(i,true);audio.onloadedmetadata();let [a,b]=cut(queue[i]);check(now()===a&&b>a);audio.currentTime=b-.012;tick(30);if(m==='highlights'&&i<queue.length-1)check(idx===i+1)}
}
console.log({tested,total,renders});
`,ctx,{filename:'Offline-player'});
