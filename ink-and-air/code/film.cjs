/* Render a chapter with no dependence on a running browser. */
const fs=require('fs'),path=require('path'),{createCanvas}=require('@napi-rs/canvas');
const theatre=require('../stage/theatre.js'),d=require('../stage/data.json');
const [id,j,b,duration,first,last,w,h,fps]=process.argv.slice(2).map(Number);
const m=d.air[id-1].m[j],canvas=createCanvas(w,h),g=canvas.getContext('2d');
let j0=0;
function draw(k){
 let u=k/fps,t=b+u;
 theatre.draw(g,w,h,m,t);
 let fade=Math.max(0,1-u/.52,1-(duration-u)/.65);
 g.save();g.fillStyle='#060b16';g.globalAlpha=Math.min(1,fade);g.fillRect(0,0,w,h);g.restore();
 if(first&&u<6){
  let a=Math.min(1,u/.72,(6-u)/1.33);
  g.save();g.scale(w/1440,h/810);g.textAlign='center';g.fillStyle='#081120';g.globalAlpha=a*.7;g.fillRect(0,0,1440,810);
  g.globalAlpha=a;g.fillStyle='#fae7c1';g.font='italic 126px "Cormorant Garamond",Georgia,serif';g.fillText('Ink & Air',720,418);
  g.fillStyle='#b4dadb';g.font='20px "DM Mono",monospace';g.fillText('T H E   W E L L - T E M P E R E D   c l A I v i e r',720,488);g.restore()
 }
 if(last&&duration-u<6){
  g.save();g.scale(w/1440,h/810);g.textAlign='center';g.fillStyle='#080e19';g.globalAlpha=Math.min(1,(u-duration+6)/1.8);g.fillRect(0,0,1440,810);g.globalAlpha=Math.min(1,(u-duration+6)/2,(duration-u)/.78);
  g.fillStyle='#fae7c1';g.font='italic 64px "Cormorant Garamond",Georgia,serif';g.fillText('The Well-Tempered clAIvier',720,371);
  g.font='23px "DM Sans",sans-serif';g.fillStyle='#b9d8d8';g.fillText('Music by Sam and Claude, after J. S. Bach',720,445);
  g.font='18px "DM Mono",monospace';g.fillStyle='#f4bd77';g.fillText('A I R    /    A   P E R F O R M A N C E   I N   L I G H T',720,514);g.restore()
 }
}
function more(){
 while(j0<Math.round(duration*fps)){
  draw(j0++);if(!process.stdout.write(canvas.data())){process.stdout.once('drain',more);return}
 }
}
more();
