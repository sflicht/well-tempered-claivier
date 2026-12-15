/* Five mechanisms at the back of the book. All the angles are taken from
   the manuscript. The clappers, on the other hand, follow the performance. */
(function(){
'use strict';
const {PI,sin,cos,abs,exp,floor,min,max,sqrt}=Math,turn=PI*2,W=1280,H=720;
const ink='#170f0c',bronze='#663a21',dusk='#41231a',gold='#d29a51',leaf='#ffe6a1',ivory='#fff8d2',blue='#132938';
const jewels=['#e66549','#53cbbb','#7c9dea','#efbe59'];
const palettes={
 '25f':['#542623','#210f17','#742f28','#ea844f'],
 '26f':['#214645','#0d1d24','#1e515a','#4da985'],
 '27f':['#563441','#1b1224','#572e45','#e68573'],
 '29f':['#70452c','#2c130c','#69302c','#ec9e42'],
 'return':['#263a57','#0b1529','#1c3961','#5eafda']
};
const starts=[0,12,24,36,48,60,72,80,92,104,116,124,140,148,160,168,180,188,200,212,224,236,248,260,272];
// Plain Bob Minimus, x.14.x.14.x.14.x.12, three leads.
// Each column is one position, soprano to bass. Line A bears the long name.
const rows=[[0,3,1,2]];
for(let i=0;i<24;i++){
 let [a,b,c,d]=rows[i];
 rows.push(i%2===0?[b,a,d,c]:i%8===7?[a,b,d,c]:[a,c,b,d]);
}
const clamp=x=>min(1,max(0,x));
function ease(x){x=clamp(x);return x*x*(3-2*x)}
function rng(seed){return ()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)}
function at(g,x,y,s,fn,a=0,v=s){g.save();g.translate(x,y);g.rotate(a);g.scale(s,v);fn();g.restore()}
function path(g,d,c,b=ink,w=1.5){
 let p=new Path2D(d);
 if(c){g.fillStyle=c;g.fill(p)}
 if(b){g.strokeStyle=b;g.lineWidth=w;g.stroke(p)}
}
function dot(g,x,y,r,c,b,w=1){
 g.beginPath();g.arc(x,y,r,0,turn);
 if(c){g.fillStyle=c;g.fill()}
 if(b){g.strokeStyle=b;g.lineWidth=w;g.stroke()}
}
function line(g,x,y,a,b,c,w=1){
 g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.strokeStyle=c;g.lineWidth=w;g.stroke()
}
function mix(g,x,y,u,v,...cs){
 let a=g.createLinearGradient(x,y,u,v);
 cs.forEach((c,i)=>a.addColorStop(i/(cs.length-1),c));return a
}
function brass(g,r,vertical=false){
 return mix(g,-r,-r*.45,r,vertical?-r*.45:r*.45,bronze,gold,ivory,'#b17338',leaf,'#7d401e')
}
function glow(g,x,y,r,c,power=1){
 let a=g.createRadialGradient(x,y,0,x,y,r);a.addColorStop(0,c);a.addColorStop(1,c+'00');
 let alpha=g.globalAlpha;g.globalAlpha*=power;dot(g,x,y,r,a);g.globalAlpha=alpha
}
function stone(g,x,y,r,c){
 dot(g,x,y,r*1.41,brass(g,r),dusk,r*.17);dot(g,x,y,r*1.1,dusk);
 dot(g,x,y,r,mix(g,x-r,y-r,x+r,y+r,ivory,c,ink,c));dot(g,x-.23*r,y-.46*r,.23*r,ivory)
}
function spoke(g,n,r,fn,phase=0){
 for(let k=0;k<n;k++){
   let a=k*turn/n+phase;
   at(g,r*sin(a),-r*cos(a),1,()=>fn(k,a),a)
 }
}
function rosette(g,x,y,s,n,c){
 at(g,x,y,s,()=>{
   spoke(g,n,0,()=>{
     path(g,'M0 -2 Q-13 -12 -6 -23 L0 -30 L6 -23 Q12 -11 0 -2Z',brass(g,14),ink,1.15);
     path(g,'M-1 -3 Q-8 -14 0 -26 L0 -12 L3 -18 L1 -5Z',bronze,null)
   });
   stone(g,0,0,7,c)
 })
}
// The numerals are cut from the same punch, with bracketed serifs.
function roman(g,i,s=1,c=ink){
 let a=['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI'][i%12],u=-a.split('').reduce((n,k)=>n+(k==='I'?9:17),0)/2;
 for(let k of a){
   let w=k==='I'?9:17;
   at(g,(u+w/2)*s,0,s,()=>{
     if(k==='I')path(g,'M-4 -14 L4 -14 L4 -13 Q2 -13 2 -11 L2 11 Q2 13 4 13 L4 14 L-4 14 L-4 13 Q-2 13 -2 11 L-2 -11 Q-2 -13 -4 -13Z',c,null);
     else{

       path(g,k==='V'?'M-10 -14 L-1 -14 L-1 -13 L-3 -12 L1 6 L6 -12 L4 -13 L4 -14 L10 -14 L10 -13 L8 -12 L0 14 L-1 14 L-8 -12 L-10 -13Z':'M-9 -14 L0 -14 L0 -13 L-2 -12 L8 12 L10 13 L10 14 L1 14 L1 13 L3 12 L-7 -12 L-9 -13Z',c,null);
       if(k==='X'){line(g,-7,13,6,-13,c,1.7);line(g,-10,13,-4,13,c,1.4);line(g,3,-13,9,-13,c,1.4)}
     }
   });u+=w
 }
}
function volute(g,x,y,s,a,c){
 at(g,x,y,s,()=>{
   path(g,'M0 0 C-92 -10 -133 -80 -91 -120 C-63 -147 -13 -131 -28 -92 C-39 -69 -66 -77 -62 -94 Q-59 -106 -50 -102 Q-68 -113 -79 -95 C-106 -46 -34 -12 0 -7Z',brass(g,99),ink,2.2);
   path(g,'M-9 -5 C-106 -23 -127 -103 -68 -121 C-34 -133 -22 -97 -48 -86 M-12 -8 C-109 -42 -103 -97 -78 -112',null,dusk,1.1);
   stone(g,-53,-94,6.5,c);
   for(let j=0;j<7;j++){
     at(g,-7-83*sin(j*.177),-8-56*(1-cos(j*.241)),.68+.16*cos(j*2),()=>{
       path(g,'M0 0 Q4 -14 -12 -31 Q2 -27 4 -21 Q6 -43 -13 -51 Q18 -51 19 -33 Q25 -41 18 -51 C34 -39 29 -17 0 0Z',brass(g,29),ink,1.8);
       path(g,'M4 -5 Q23 -31 2 -44 M13 -17 L24 -30 M12 -23 L6 -31',null,bronze,1.4)
     },-.34-.29*j)
   }
 },a)
}
function casework(g,P,r){
 g.fillStyle=mix(g,0,0,0,H,P[1],P[0],P[1]);g.fillRect(0,0,W,H);
 for(let j=0;j<2900;j++){
  let x=r()*W,v=r()*H;
  line(g,x,v,x+72*r(),v-.44,r()<.45?'#00000045':'#f8c77920',.5+1.1*r())
 }
 // Countercut on two axes. Four spandrels, each worked from one pattern.
 for(let i of [-1,1])for(let j of [-1,1])at(g,i===1?0:W,j===1?0:H,i,()=>{
   for(let k of [8,14,18,26]){
     line(g,k,k,643,k,k===8?ink:gold,k===8?9:k===18?3:1.1);
     line(g,k,k,k,364,k===8?ink:gold,k===8?9:k===18?3:1.1)
   }
   for(let n=0;n<18;n++)dot(g,38+30*n,22,1.1,leaf);
   path(g,'M30 30 H489 Q317 112 287 361 H30Z',P[1],null);
   path(g,'M30 362 V30 H489 Q317 112 287 362',null,bronze,1.7);
   for(let m=0;m<43;m++)line(g,34,33+2.6*m,350-2*m,34,leaf+'30',.65);
   path(g,'M44 73 Q126 40 158 112 C180 137 214 55 250 75 Q291 109 361 50 M52 74 Q131 48 157 112 M89 62 C233 30 259 65 394 75',null,bronze,3.2);
   path(g,'M44 72 Q126 39 158 111 C180 136 214 54 250 74 Q291 108 361 49 M52 73 Q131 47 157 111 M89 61 C233 29 259 64 394 74',null,leaf,.85);
   volute(g,205,50,.89,PI-.16,P[3]);
   volute(g,157,111,.82,.33+PI/2,P[3]);
   volute(g,338,60,.65,PI-.46,P[3]);
   volute(g,110,150,.57,-.2,P[3]);
   rosette(g,160,114,1.24,10,P[3]);rosette(g,61,60,.82,8,P[3]);
   path(g,'M37 361 C19 126 282 84 274 361 M31 361 C19 124 283 63 281 361',null,gold,2.1);
   path(g,'M39 361 C38 173 247 130 267 361',null,bronze,5.4);
   rosette(g,349,109,.71,8,leaf);
 },0,j)
}
function bellHouse(g,x,y,s,P){
 at(g,x,y,s,()=>{
   path(g,'M-89 82 L-89 -18 A89 89 0 0 1 89 -18 L89 82Z',mix(g,0,-120,0,82,ink,P[2],ink),brass(g,96),8);
   for(let a=-1;a<=1;a+=2)at(g,a*88,0,1,()=>{
     g.fillStyle=brass(g,14,true);g.fillRect(-11,-14,22,99);
     for(let x=-8;x<9;x+=4)line(g,x,-10,x,72,'#542b1e91',1);
     for(let y of [-25,-17,69,78]){g.fillStyle=brass(g,19,true);g.fillRect(-18,y,36,7);line(g,-18,y,18,y,ivory,1)}
   });
   for(let i=0;i<=30;i++){
     let a=PI*i/30;
     dot(g,88*cos(a),-18-88*sin(a),1.9,i%5?bronze:leaf)
   }
   line(g,-105,87,105,87,bronze,11);line(g,-106,83,106,83,leaf,2);
   rosette(g,0,-110,.53,8,P[3])
 })
}
function bell(g,x,y,s,c,lift,phase,up=false){
 at(g,x,y,s,()=>{
   at(g,0,-67,1,()=>{
     line(g,0,2,0,105,bronze,4);dot(g,0,108,9,brass(g,11),ink,1);
   },-phase*.43);
   at(g,0,-67,1,()=>{
     path(g,'M-57 94 C-30 71 -43 14 -8 14 L-8 3 H8 V14 C43 14 30 71 57 94Z',brass(g,52,true),ink,2.6);
     path(g,'M-57 94 Q0 84 57 94 Q0 111 -57 94Z',dusk,leaf,2);
     path(g,'M-47 82 Q0 76 47 82 M-44 77 Q0 71 44 77 M-32 40 Q0 36 32 40 M-31 36 Q0 32 31 36',null,bronze,1.6);
     path(g,'M-50 87 Q0 80 50 87 M-33 42 Q0 38 33 42',null,leaf,1.3);
     stone(g,0,57,10,c);glow(g,0,57,32,ivory,.49*lift)
   },phase*.19);
   dot(g,0,-67,6,gold,ink,1.2)
 },up?PI:0)
}
function face(g,k,P,r){
 dot(g,0,6,343,ink,bronze,4);
 dot(g,0,0,338,brass(g,324),ink,2.8);
 for(let i of [301,304,310,324,331,335])dot(g,0,0,i,null,i===331?ivory:dusk,i===304?5:1.3);
 spoke(g,192,317,()=>dot(g,0,0,3.7,brass(g,5),bronze,1.4));
 let perm=k==='27f';
 dot(g,0,0,300,mix(g,-83,-262,40,270,'#e4c699','#fff0c4','#e7d0aa','#fcefcb','#c99559'),dusk,1.4);
 spoke(g,240,296,i=>line(g,0,0,0,i%5?6:13,ink,i%5?.9:2.1));
 dot(g,0,0,283,null,bronze,1.3);
 if(!perm)spoke(g,12,256,i=>roman(g,i,1.21));
 else spoke(g,24,276,i=>{for(let j=0;j<4;j++)stone(g,0,5+11*j,3.78,jewels[rows[i][j]])});
 spoke(g,perm?24:12,255,i=>path(g,'M0 -15 L3 -2 L0 15 L-3 2Z',ink,null),PI/(perm?24:12));
 dot(g,0,0,231,brass(g,243),ink,2.5);
 dot(g,0,0,219,mix(g,-112,-188,96,202,P[2],P[1],P[0]),bronze,3);
 for(let j=0;j<16;j++){
   g.beginPath();
   for(let i=0;i<=1280;i++){
     let a=i*turn/1280,b=191+22*sin(24*a+j*PI/8);
     g.lineTo(b*sin(a),-b*cos(a))
   }
   g.strokeStyle=j%4===1?gold:leaf+'85';g.lineWidth=.6;g.stroke()
 }
 for(let i of [163,168,216,221,227,235])dot(g,0,0,i,null,[168,221,235].includes(i)?bronze:leaf,1.4);
 spoke(g,48,192,i=>dot(g,0,0,i%4?1.3:3,leaf,dusk,.4));
 for(let i=0;i<11400;i++){
   let a=turn*r(),b=330*sqrt(r()),x=b*cos(a),y=b*sin(a);
   line(g,x,y,x+2+r()*6,y-.7,r()>.48?'#ffffff1c':'#270d0627',.8)
 }
}
function star(g,x,y,s){
 at(g,x,y,s,()=>{
   path(g,'M0 -14 L2 -3 L8 -8 L4 -1 L13 0 L3 2 L8 8 L2 4 L0 14 L-2 4 L-8 8 L-3 2 L-13 0 L-4 -1 L-8 -8 L-2 -3Z',leaf,bronze,1);
   line(g,0,-11,0,11,ivory,1)
 })
}
function solar(g,x,y,s){
 at(g,x,y,s,()=>{
   spoke(g,20,0,i=>path(g,i%2?'M-6 -19 Q-6 -24 1 -35 Q4 -27 5 -19':'M-5 -20 L0 -40 L5 -20Z',i%2?gold:leaf,dusk,1));
   dot(g,0,0,21,mix(g,-9,-21,9,22,ivory,leaf,'#e09439'),bronze,1.6);
   path(g,'M-15 -4 Q-11 -9 -5 -5 M5 -5 Q9 -10 15 -5 M2 -3 L4 4 L-1 5 M-6 10 Q1 13 6 9',null,dusk,1.5);
   for(let d of [-1,1]){
     line(g,d*6,-2,d*13,-2,bronze,1.4);dot(g,d*8,-1,1.7,dusk)
   }
 })
}
function lunar(g,x,y,s){
 at(g,x,y,s,()=>{
   dot(g,0,0,30,blue,ivory,1.4);
   path(g,'M-12 -25 C28 -34 43 15 5 27 Q-8 30 -18 22 Q4 18 4 10 L-3 9 L0 5 L-8 2 L1 -4 Q3 -18 -12 -25Z',mix(g,9,-18,22,21,ivory,'#c4e7e2','#739da8'),ink,1.4);
   path(g,'M3 -5 Q9 -11 15 -4 M4 -2 Q8 2 13 -2',null,blue,1.4);
   star(g,-15,-6,.58);star(g,-9,13,.26)
 })
}
function horn(g,x,y,s){
 at(g,x,y,s,()=>{
   const d='M-91 -57 C-37 -33 64 -3 47 54 C36 96 -53 93 -55 30 C-58 -41 41 -16 65 -59';
   for(let [c,w] of [[ink,16],[gold,13],[bronze,8],[leaf,4]])path(g,d,null,c,w);
   path(g,'M35 -41 Q71 -57 52 -105 Q121 -65 113 -8 Q78 -47 46 -27Z',brass(g,82),dusk,2);
   path(g,'M52 -105 Q43 -113 68 -90 Q106 -50 113 -8 Q120 -23 107 -57 Q83 -99 52 -105Z',dusk,leaf,2);
   path(g,'M-89 -51 L-110 -56 L-100 -72 L-83 -61Z',leaf,ink,2);
   for(let j=0;j<2;j++)at(g,8,8,.77,()=>{
     path(g,'M0 0 Q-55 -77 -59 -39 Q-60 -20 0 0 Q-21 8 -42 41 L-25 33 L-27 44 Q-17 17 0 0Z','#b63f32',ink,2);
     path(g,'M-7 -5 Q-55 -58 -50 -35 Q-45 -23 -7 -5',dusk,null)
   },0,j?.77:-.77);
   stone(g,6,7,9,'#bd4233')
 })
}
function cutPlate(canvas,piece,places){
 const k=piece.code,P=palettes[k],r=rng(14164+k.charCodeAt(1)),c=document.createElement('canvas');
 c.width=canvas.width>940?1536:1024;c.height=c.width*9/16;
 const g=c.getContext('2d');
 g.scale(c.width/W,c.width/W);casework(g,P,r);
 for(let [x,y,s,u] of places)at(g,x,y,1,()=>bellHouse(g,0,0,s,P),u?PI:0);
 g.translate(640,360);face(g,k,P,r);
 if(k==='return'){
   for(let i=0;i<137;i++){
     let a=r()*turn,b=158*sqrt(r());star(g,sin(a)*b,cos(a)*b,i%11===0?.54:.09+.16*r())
   }
   for(let [b,u] of [[-490,1],[490,-1]]){
     at(g,b,0,u,()=>{
       let col=mix(g,-94,-100,94,100,b>0?'#2b4572':'#d78135',b>0?'#071c30':'#6c391d');
       dot(g,0,0,104,brass(g,104),ink,3);dot(g,0,0,93,col,ink,3);
       spoke(g,32,98,()=>dot(g,0,0,1.8,bronze));
       spoke(g,16,77,i=>star(g,0,0,i%2?.38:.79));
       if(b<0)solar(g,0,0,1.6);else lunar(g,0,0,1.78)
     },0,1)
   }
 }else if(k==='29f'){
   // One posthorn, two calls at either side of the returning scale.
   horn(g,0,0,1.07);
   spoke(g,24,146,i=>star(g,0,0,i%3?.27:.65))
 }else if(k==='25f'){
   // Reverse the lower scrolls and the right tower as a single plate.
   for(let i=0;i<2;i++)at(g,0,0,1,()=>{
     volute(g,-33,-124,.86,PI*.86,P[3]);
     volute(g,23,-110,.61,2.75,P[3]);
     rosette(g,-26,-118,.74,8,P[3]);
   },PI*i)
 }else if(k==='27f'){
   // A coronet for each of the twenty-four changes. Its four stones,
   // reading inwards, have the same order as the bells on this bridge.
   line(g,-142,42,142,42,ink,9);line(g,-142,40,142,40,leaf,2);
   line(g,-130,-44,130,-44,bronze,10);line(g,-130,-48,130,-48,leaf,2);
   at(g,0,-96,.8,()=>rosette(g,0,0,1.95,16,P[3]));
   at(g,0,95,.8,()=>rosette(g,0,0,1.95,16,P[3]));
   for(let b of [-490,490]){
     g.save();g.translate(b,0);dot(g,0,0,105,brass(g,97),ink,3);
     dot(g,0,0,98,P[1],ink,2);rosette(g,0,0,3,16,P[3]);g.restore()
   }
 }else{
   spoke(g,12,137,i=>star(g,0,0,i%3?.52:1));
   for(let b of [50,91,120,150])dot(g,0,0,b,null,gold+'8c',1);
   spoke(g,144,119,i=>line(g,0,0,0,i%12?4:9,leaf+'8c',1))
 }
 return c
}
function needle(g,a,len,c,active,mode=0){
 let tail=mode===1||mode===2?48:61;
 let enamel=mode===2?'#bad6e2':leaf;
 at(g,0,0,1,()=>{
   line(g,2,tail+2,2,-len+5,'#100e12ac',9);
   line(g,0,tail,0,-len+9,ink,9);
   line(g,0,tail,0,-len+9,mode===2?'#779aab':gold,6);
   line(g,-1,tail,-1,-len+9,enamel,2);
   at(g,0,-len,mode===3?.52:.94,()=>{
     path(g,'M0 -6 L-14 37 L-4 29 L0 49 L4 29 L14 37Z',enamel,ink,2);
     path(g,'M0 -3 L0 29 L11 33Z',mode===2?'#46728c':bronze,null)
   });
   at(g,0,tail,.61,()=>{
     path(g,'M0 -32 Q-33 -8 0 17 Q33 -8 0 -32Z',brass(g,22),ink,2);
     dot(g,0,-7,6,c,ink,2)
   });
   if(mode===3){
     stone(g,0,29-len,11,c);glow(g,0,29-len,23,c,active*.66)
   }else if(!mode){
     let b=61-len;
     path(g,'M0 -40 Q-24 -81 0 -100 Q24 -81 0 -40Z',brass(g,24),ink,2);
     path(g,'M0 -54 Q-11 -80 0 -91 Q11 -80 0 -54Z',blue,bronze,1.7);
     stone(g,0,b,11,c);glow(g,0,b,26,c,active*.66)
   }else{
     at(g,0,55-len,1,()=>{
       if(mode===1)solar(g,0,0,.82);
       else lunar(g,0,0,.91);
       glow(g,0,0,51,c,.34*active)
     },-a)
   }
 },a)
}
function arbor(g,c,lift){
 dot(g,0,0,27,brass(g,27),ink,2);dot(g,0,0,21,blue,bronze,1.4);
 stone(g,0,0,11,c);glow(g,0,0,31,leaf,.54*lift)
}
function pointer(g,a,c){
 at(g,0,0,1,()=>{
   path(g,'M0 -232 L-15 -214 Q-11 -193 -25 -166 L-15 -171 L0 -139 L15 -171 L25 -166 Q11 -193 15 -214Z',brass(g,24),ink,2.1);
   path(g,'M0 -229 L-8 -205 L0 -210 L8 -205Z',ivory,bronze,1.2);
   stone(g,0,-181,10,c)
 },a)
}
window.Brass=function(canvas,piece){
 const k=piece.code,P=palettes[k],g=canvas.getContext('2d');
 const places=k==='25f'?[[158,360,1.23],[1122,360,1.23,true]]:
       k==='26f'||k==='29f'?[[163,251,.99],[1117,251,.99],[163,478,.99],[1117,478,.99]]:[];
 const plate=cutPlate(canvas,piece,places);
 const voices=piece.voices.map((_,i)=>piece.notes.filter(n=>n[5]===i).sort((a,b)=>a[0]-b[0]));
 const still=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 let focus=-1,glint=null,last;
 function pulse(v,t){
   let a=0,b=v.length;
   while(a<b){let j=(a+b)>>1;if(v[j][0]>t)b=j;else a=j+1}
   if(!a)return [0,0];
   let lift=0,swing=0;
   for(let i=a-1;i>=0&&t-v[i][0]<2;i--){
     let n=v[i],dt=t-n[0],w=clamp(n[3]/64);
     lift=max(lift,w*(.59*exp(-dt*5)+.41*exp(-max(0,t-n[1])*6)));
     swing+=sin(15*dt)*exp(-dt*4)*w
   }
   return [lift,still?0:min(1,max(-1,swing))]
 }
 function draw(bar,t,playing){
   last=[bar,t,playing];
   let q=min(piece.end,max(0,(bar-1)*piece.meter)),motion=voices.map(v=>pulse(v,t)),now=motion.map(v=>v[0]);
   g.save();g.scale(canvas.width/W,canvas.height/H);g.drawImage(plate,0,0,W,H);
   function light(i){return focus<0||focus===i?1:.42}
   for(let [i,[x,y,s,u]] of places.entries()){
     let a=motion[i],c=jewels[i];
     if(k==='26f'&&q<48*(3-i))g.globalAlpha=.52;
     g.globalAlpha*=light(i);
     bell(g,x,y,s,c,a[0],a[1],u);
     g.globalAlpha=1
   }
   g.translate(640,360);
   if(k==='return'){
     // At the twelfth stroke X and Y trade keyboards. The sun and moon
     // meet exactly over XII, then each takes the other hand's path.
     let hour=q/36,phase=turn*(hour<=1?hour:2-hour);
     for(let i of [0,1]){
       g.globalAlpha=light(i);
       needle(g,i?-phase:phase,i?192:282,i?jewels[2]:jewels[3],now[i],i+1)
     }
     g.globalAlpha=1;arbor(g,jewels[1],now[2]);
     glow(g,-490,0,91,leaf,.21*now[0]*light(0));
     glow(g,490,0,92,'#cee8ff',.22*now[1]*light(1))
   }else if(k==='25f'){
     // a(t) = b(96-t) + half a turn
     for(let i of [1,0]){
       g.globalAlpha=light(i);
       needle(g,i?PI-turn*q/96:turn*q/96,i?225:280,jewels[i],now[i])
     }
     g.globalAlpha=1;arbor(g,P[3],max(...now))
   }else if(k==='26f'){
     // One revolution per statement. Each slower clock is given a
     // proportionately longer head start. At 192 all four are at XII.
     for(let i of [0,1,2,3]){
       let duration=48*(i+1),pos=clamp(1+(q-192)/duration);
       g.globalAlpha=light(i)*(q>=192-duration?1:.55);
       needle(g,turn*pos,257-i*48,jewels[i],now[i],3)
     }
     g.globalAlpha=1;arbor(g,leaf,max(...now))
   }else if(k==='27f'){
     let j=0;
     while(j<24&&q>=starts[j+1])j++;
     let step=j<24?ease((q-starts[j+1]+1.5)/1.5):0;
     // In the link, neighbouring bells travel around each other. After
     // the last change the cantus returns in augmentation at quarter 272.
     for(let m=0;m<4;m++){
       let from=rows[j].indexOf(m),to=rows[min(j+1,24)].indexOf(m),v=motion[from];
       let x=67*(from-1.5+(to-from)*step),y=25*(to-from)*sin(PI*step);
       g.globalAlpha=light(from);
       bell(g,x,y,.57,jewels[m],v[0],v[1]);g.globalAlpha=1
     }
     pointer(g,turn*(j+step)/24,jewels[rows[j][0]]);
     if(q>=272)glow(g,q<288?-101:-33,-7,49,leaf,.27*(q<288?now[0]:now[1]))
   }else{
     // Cut time on the outside. The inner finger counts the returning
     // calls. On the four notes of the name the second bell takes over.
     let calls=[0,3.5,11.5,15.5,19.5,23.5,31.5,39.5,47.5,51.5,55.5,59.5,64];
     let i=0;while(i<12&&calls[i+1]<=q)i++;
     let phase=i+(i<12?ease((q-calls[i+1]+1.1)/1.1):0);
     pointer(g,turn*phase/12,q<43.5?jewels[2]:jewels[1]);
     at(g,0,0,1,()=>{
       path(g,'M0 -291 L-9 -303 L0 -325 L9 -303Z',leaf,dusk,1.2);
       stone(g,0,-305,4,P[3])
     },turn*q/64);
     glow(g,63,-64,62,leaf,.46*now[2]*light(2));glow(g,7,6,49,leaf,.31*now[1]*light(1))
   }
   if(glint){
     let [a,r]=glint;
     at(g,0,0,1,()=>{
       glow(g,0,-r,91,ivory,.27);glow(g,0,-316,53,ivory,.36);
       glow(g,0,316,36,leaf,.29)
     },a)
   }
   g.restore()
 }
 function move(e){
   if(still||!last)return;
   let b=canvas.getBoundingClientRect(),x=(e.clientX-b.left)*W/b.width-640,y=(e.clientY-b.top)*H/b.height-360;
   glint=[Math.atan2(x,-y),min(323,sqrt(x*x+y*y))];
   if(!last[2])draw(...last)
 }
 function leave(){glint=null;if(last&&!last[2])draw(...last)}
 canvas.addEventListener?.('pointermove',move,{passive:true});
 canvas.addEventListener?.('pointerleave',leave);
 return {draw,focus(i){focus=i??-1;if(last&&!last[2])draw(...last)},reset(){glint=null},destroy(){
   canvas.removeEventListener?.('pointermove',move);canvas.removeEventListener?.('pointerleave',leave);
   plate.width=plate.height=1
 }}
}
})();
