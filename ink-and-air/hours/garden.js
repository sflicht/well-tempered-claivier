/* A blackbird on an espalier. The three forks affect the fruit, the bough
   carrying the bird and the weather over the distant house respectively. */
(function(){
'use strict';
const {PI,sin,cos,max,min,exp}=Math,W=1440,H=810,ink='#0b1921',gold='#efb15b',cream='#fce8ae';
const ease=x=>(x=min(1,max(0,x)),x*x*(3-2*x));
function roll(s){return ()=>((s=(1664525*s+1013904223)>>>0)/4294967296)}
function line(g,x,y,u,v,c,w=1){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
function dot(g,x,y,r,c,h=r,a=0){g.fillStyle=c;g.beginPath();g.ellipse(x,y,r,h,a,0,PI*2);g.fill()}
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function path(g,d,c,b,w=1){let p=new Path2D(d);if(c){g.fillStyle=c;g.fill(p)}if(b){g.strokeStyle=b;g.lineWidth=w;g.stroke(p)}}
function grad(g,y,z,...cs){let p=g.createLinearGradient(0,y,0,z);cs.forEach((c,j)=>p.addColorStop(j/(cs.length-1),c));return p}
function glow(g,x,y,r,c){let p=g.createRadialGradient(x,y,0,x,y,r);p.addColorStop(0,c);p.addColorStop(1,c.slice(0,7)+'00');dot(g,x,y,r,p)}
function place(g,x,y,s,a,fn){g.save();g.translate(x,y);g.rotate(a);g.scale(s,s);fn();g.restore()}
function leaf(g,x,y,s,a,r){
 place(g,x,y,s,a,()=>{
  path(g,'M0 0Q14 -24 54 -4Q32 15 0 0Z',r()<.5?'#254535':'#172f2a','#a5894d',.72);
  path(g,'M0 0Q31 -4 53 -4M13 -2L24 -11M23 -2L34 4M33 -3L42 -9',null,'#a6a062',.75)
 })
}
function fruit(g,x,y,s,r){
 place(g,x,y,s,r()*.42-.21,()=>{
  line(g,0,8,-6,-25,'#713921',4);leaf(g,-6,-19,.71,-.28,r);
  path(g,'M0 5C-39 -16 -55 33 -26 65Q-15 75 0 70Q23 78 34 55C58 12 29 -10 0 5Z',
       grad(g,2,72,'#f3b557','#bf5129','#792723','#481f23'),'#c98f43',1.3);
  for(let i=0;i<10;i++)path(g,'M-4 6Q'+(-45+i)+' '+(7+i)+' '+(-21+i)+' 53',null,'#ffce733c');
  dot(g,-22,17,5,'#fbd680',8,.59);dot(g,0,69,5,ink,2)
 })
}
function hedge(g,x,y,u,v,h,r){
 line(g,x,y,u,v,'#152c27',h);
 line(g,x,y-h*.35,u,v-h*.35,'#516342',h*.4);
 for(let j=0;j<148;j++){let t=r();dot(g,x+t*(u-x),y-h*.25+t*(v-y)-r()*h*.4,r()*4+1,r()<.14?'#a99c53':'#354f37')}
}
function print(g,apple,leaves,moon){
 const r=roll(241);
 rect(g,0,0,W,H,moon?grad(g,0,520,'#122b48','#458197','#e1cc95'):grad(g,0,510,'#172537','#726a69','#ffb163'));
 if(moon){
  glow(g,969,187,257,'#fff2a06b');dot(g,969,187,58,'#fff4c9');
  for(let i=0;i<140;i++)dot(g,r()*W,270*r(),1,'#ffe7ab6f')
 }else{
  glow(g,960,391,227,'#ffc358b8');
  for(let i=0;i<82;i++)dot(g,r()*W,229*r()-40,53+230*r(),'#1b2a3c55',12+r()*69,-.084)
 }
 for(let i=0;i<780;i++){
  let x=r()*W,y=24+r()*330;line(g,x,y,x+8+r()*104,y-(moon?1:7),'#ffe6b413')
 }
 for(let j=0;j<4;j++){
  const c=['#7f7971','#485860','#374749','#263c36'][j];
  for(let x=0;x<W;x+=4){
   let y=390+43*j+31*sin(x/130+j*7)+12*sin(x/47+j);
   rect(g,x,y,5,810-y,c);dot(g,x,y,6,c,r()*11)
  }
 }
 // A belvedere, a narrow canal and the trimmed garden.
 place(g,941,486,1,0,()=>{
  rect(g,-74,-62,148,69,'#1c2c33');path(g,'M-87 -62L-45 -107H45L87 -62Z',ink);
  dot(g,0,-107,23,'#213036',25);line(g,0,-143,0,-117,ink,3);
  for(let x=-57;x<=58;x+=19){rect(g,x,-48,8,14,r()<.73?gold:'#987048');rect(g,x,-23,8,16,'#99653d')}
 });
 for(let j=0;j<20;j++){
  let x=748+388*r();if(x>858&&x<1023)continue;
  rect(g,x,439,5,61,ink);dot(g,x+2,440,13,'#192d2b',43+r()*32)
 }
 rect(g,0,489,W,330,grad(g,493,810,'#627051','#314432','#1a302b'));
 path(g,'M917 490H965L1105 821H585Z',moon?'#779492':'#be9365');
 for(let i=0;i<680;i++){
  let y=r()*320,x=918-y+(.12+y/270)*r()*367;line(g,x,492+y,x+r()*22,492+y,r()<.5?'#ffde9e47':'#162d303d')
 }
 for(let j=0;j<5;j++){
  let y=j*j*13;hedge(g,0,508+y,902-y,508+y,15+j*5,r);hedge(g,977+y*.5,508+y,1440,508+y,15+j*5,r)
 }
 hedge(g,903,505,600,817,23,r);hedge(g,976,505,1110,817,23,r);
 // The stipple is separate from the sharply cut foreground.
 for(let i=0;i<7300;i++){let x=r()*W,y=r()*H;line(g,x,y,x+r()*6,y-1.5,r()<.5?'#ffe0a51c':'#0b192119')}
 const fruitSpots=[];
 function spray(x,y,a,l,n){
  let X=x+l*cos(a),Y=y+l*sin(a);
  line(g,x,y,X,Y,ink,n*3+1.5);line(g,x,y-1,X,Y-1,'#9c794b',.6);
  if(!apple){
   for(let j=1;j<4;j++)place(g,x+(X-x)*j/4,y+(Y-y)*j/4,.92,a+(j%2?PI:0),()=>{
    path(g,'M-5 3L-9 -21Q3 -8 7 2Z',ink,'#bb8e4d',.66)
   })
  }
  if(n>0){
   spray(X,Y,a-.35+r()*.28,l*.74,n-1);spray(X,Y,a+.18+r()*.57,l*.73,n-1)
  }else{
   for(let i=0;i<(leaves?6:2);i++)leaf(g,X+14*r(),Y+9*r(),.32+r(),a-1.8+r()*3.6,r);
   if(apple&&r()<.17)fruitSpots.push([X,Y,.48+r()*.5]);
   if(!apple&&r()<.43)dot(g,X,Y,4,'#af4530',6)
  }
 }
 path(g,'M-10 826V-5H197Q61 159 177 427Q292 562 126 834Z',ink);
 for(let i=0;i<16;i++)path(g,'M'+(81+i*6)+' -4Q'+(55+i*5)+' 224 '+(109+i*6)+' 409',null,'#966d443b',1+r()*2);
 path(g,'M81 802Q198 521 628 472L798 453Q651 499 537 521Q264 589 207 808Z',ink,'#937048',3);
 for(let i=0;i<14;i++)path(g,'M'+(120+i*6)+' 732Q301 '+(499+3*i)+' '+(726-i*8)+' '+(468+3*i),null,i%2?'#765d3f':'#302728',1.54);
 spray(151,556,-1.79,175,5);spray(20,293,-.5,201,5);
 spray(1430,494,-1.51,161,5);spray(1542,685,-2,112,5);
 spray(40,764,-.42,159,4);spray(1500,825,-2.73,146,5);
 if(leaves){spray(203,38,.024,194,5);spray(1367,9,3.04,123,4)}
 else{
  for(let i=0;i<8;i++){
   let d='M88 682C'+(248+i*11)+' '+(541+i*41)+' '+(341+i*18)+' '+(787+i*8)+' '+(450+i*24)+' '+(773+i*12)+'Q637 751 856 831';
   path(g,d,null,ink,25);path(g,d,null,'#745138',2.7)
  }
 }
 const used=[];
 for(let f of fruitSpots){
  if((f[0]>453&&f[0]<780&&f[1]>148&&f[1]<502)||used.some(z=>(z[0]-f[0])**2+(z[1]-f[1])**2<3100))continue;
  used.push(f);fruit(g,...f,r)
 }
}
function blackbird(g,b,t,q,leaves){
 place(g,559,490,1.05,0,()=>{
  for(let x of [-49,0]){
   let foot=x<0?8:0;
   line(g,x,foot,x-12,-50,'#b88243',5);line(g,x-9,foot,x+18,foot-6,'#d8a259',3);
   line(g,x,foot-6,x+4,foot+3,gold,2)
  }
  let a=sin(t*.93)*.025+(leaves?.045:.022)*b;
  place(g,-39,-78,1,a,()=>{
   path(g,'M-45 2L-262 69L-253 88L-86 61L-49 44Z','#081222','#6b7470');
   for(let i=0;i<6;i++)line(g,-223,75+i*1.2,-52,14+i*4,'#344248')
  });
  path(g,'M-190 -19Q-163 -46 -85 -97Q-35 -127 17 -157L88 -142Q133 -56 51 -32Q-33 -10 -119 -36Z',
      grad(g,-166,-23,'#132833','#0b111e','#252e31'),'#99955c',1.1);
  path(g,'M-175 -27Q-44 -156 7 -108Q-27 -40 -175 -27Z','#27363e','#627267',1.35);
  for(let i=0;i<11;i++){
   let x=-179+7*i,y=-25-6*i;
   path(g,'M'+x+' '+y+'Q-51 '+(-43-i*8)+' -18 -101Q-64 -66 '+x+' '+y,ink,'#4e625f',1)
  }
  place(g,48,-145,1,-.095*sin(t*1.36)-.09*b,()=>{
   dot(g,0,-13,53,'#0c1725',48);dot(g,19,-28,10,'#db982f');dot(g,19,-28,7,'#02111c');
   dot(g,21,-30,2,cream);
   path(g,'M40 -25Q81 -34 112 -22L44 -13Z',gold);
   place(g,43,-12,1,b*.29,()=>path(g,'M0 -2L67 -9Q17 10 0 7Z','#cf8126'));
   for(let i=0;i<14;i++)line(g,-39+i*3,18+i*.43,-41+i*3,24+i*.33+4*cos(i*2),'#374553',1.2)
  })
 })
}
window.Orchard=function(canvas,piece){
 const [apple,leaves,moon]=piece.code.slice(-3).split('').map(Number),g=canvas.getContext('2d');
 const base=document.createElement('canvas');base.width=W;base.height=H;
 print(base.getContext('2d'),apple,leaves,moon);
 let focus=-1;
 function draw(bar,t,playing){
  let q=(bar-1)*piece.meter,v=0;
  const song=q>=48&&q<72?(leaves?0:3):q<6?1:0;
  for(let [on,off,p,vel,c,i] of piece.notes){
   const d=t-on;if(d<0)break;if(d>.86||i!==(focus>=0?focus:song))continue;
   v+=vel/65*exp(-5*d)*(1-exp(-36*d))
  }
  const b=min(1,v),weather=ease((q-69)/6)*(1-ease((q-96)/8));
  g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);g.drawImage(base,0,0);
  if(moon){
   glow(g,969,187,226+weather*152,'#ffefa346');
   glow(g,943,571,77+b*18,'#ffea884b')
  }else if(weather>0){
   g.save();g.globalAlpha=weather*.3;
   for(let i=0;i<305;i++){
    let y=(i*237+t*368)%900,x=((i*67+sin(i*38)*321+1926)%1722)-y*.33;
    line(g,x,y,x-10,y+31,'#cbebe871')
   }
   g.restore()
  }
  blackbird(g,b,t,q,leaves);
  glow(g,940,466,49+ease((q-22)/3)*(apple?22:9)+b*12,'#ffb85742');
  if(moon&&q>114){g.globalAlpha=ease((q-114)/5);glow(g,887,443,87,'#ffac4fab');rect(g,884,438,7,13,cream)}
  g.restore()
 }
 return {draw,focus(i){focus=i??-1},reset(){focus=-1},destroy(){base.width=1}}
}
})();
