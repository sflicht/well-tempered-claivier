const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas'),art=require('../stage/scored.js'),book=require('../stage/data.json');
const [ed,view,...opt]=process.argv.slice(2);
const [no,start,frames,w,h,fps,first,last]=opt.map(Number);
const m=book[ed][no-1].m[1],canvas=createCanvas(w,h),g=canvas.getContext('2d');
const clip=x=>Math.min(1,Math.max(0,x));
function draw(frame){
 let s=frame/fps,remaining=(frames-frame)/fps;
 art.draw(g,w,h,m,start+s,view);
 g.save();g.scale(w/1440,h/810);g.fillStyle='#080d17';g.globalAlpha=clip(Math.max(1-s/.56,1-remaining/.7));g.fillRect(0,0,1440,810);
 if(first&&s<4.7||last&&remaining<4.4){
   let a=first?clip(Math.min(1,s/.7,(4.7-s)/1.56)):clip(Math.min(1,(4.4-remaining)/1.41,remaining/.7));
   g.globalAlpha=.8*a;g.fillRect(0,0,1440,810);g.globalAlpha=a;g.textAlign='center';
   g.fillStyle='#fbe2be';g.font='italic '+(first?138:70)+'px "Cormorant Garamond",serif';
   g.fillText(first?'Ink & Air':'The Well-Tempered clAIvier',720,first?419:378);
   g.fillStyle='#bdd9cd';g.font='21px "DM Mono",monospace';g.fillText(first?'T H E   S T O L E N   C R O W N':'Music by Sam and Claude  ·  after J. S. Bach',720,first?490:447);
   if(last){g.fillStyle='#dfbe97';g.font='20px "DM Sans",sans-serif';g.fillText('Ink & Air     /     Six scenes from the living score',720,505)}
 }
 g.restore()
}
let j=0;
function more(){
 while(j<frames){draw(j++);if(!process.stdout.write(canvas.data())){process.stdout.once('drain',more);return}}
}
more()
