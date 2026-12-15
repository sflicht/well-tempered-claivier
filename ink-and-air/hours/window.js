/* Five Windows · The glass. A day passes over a river.
   The stave order is also the order of windows, left to right. */
(function(){
'use strict'
const W=1600,H=900,A=Math.PI*2,{cos,sin,exp,floor,min,max}=Math
const black='#0b101a',amber='#d98536',gold='#ffce69',cream='#fff1ba',red='#a83437',
 blue='#22539a',sea='#298b8b',green='#679351',indigo='#142e62',wine='#631e32'
const crests=[403,346,306,346,403],peaks=[174,114,57,114,174],light=['#ffa233','#6ccfc8','#90c9f8','#e99756','#aeafff']
const center=i=>800+(i-2)*266
function paper(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function rng(n){return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)}
function within(g,x,y,s,fn,a=0,h=s){
 g.save();g.translate(x,y);g.rotate(a);g.scale(s,h);fn(g);g.restore()
}
function paint(g,d,c,b=black,w=3){
 const p=typeof d=='string'?new Path2D(d):d
 if(c){g.fillStyle=c;g.fill(p)}
 if(b){g.lineWidth=w;g.strokeStyle=b;g.stroke(p)}
 return p
}
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function dot(g,x,y,r,c,b=black,w=3){let p=new Path2D();p.arc(x,y,r,0,A);paint(g,p,c,b,w)}
function line(g,x,y,u,v,c=black,w=2){
 g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()
}
function grad(g,x,y,u,v,...stops){
 let a=g.createLinearGradient(x,y,u,v)
 stops.forEach((c,i)=>a.addColorStop(i/(stops.length-1),c))
 return a
}
function bathe(g,x,y,w,h,c,opacity=1){
 within(g,x,y,w,()=>{
  const a=g.createRadialGradient(0,0,0,0,0,1)
  a.addColorStop(0,c);a.addColorStop(.45,c+'66');a.addColorStop(1,c+'00')
  g.globalAlpha*=opacity;rect(g,-1,-1,2,2,a)
 },0,h)
}
function lancet(top,r,bottom=775){
 const m=top+1.6*r
 return 'M0 '+top+' Q'+r+' '+(top+.66*r)+' '+r+' '+m+'V'+bottom+'H'+(-r)+'V'+m+'Q'+(-r)+' '+(top+.66*r)+' 0 '+top+'Z'
}
function star(g,x,y,r,n=8,c=cream){
 let p=new Path2D()
 for(let i=0;i<=n*2;i++){
  const a=i*A/(2*n),l=i%2?r*.34:i%4?r*.72:r
  p.lineTo(x+sin(a)*l,y+cos(a)*l)
 }
 p.closePath();paint(g,p,c,black,r*.1)
 line(g,x,y-r*.56,x,y+r*.56,amber,r*.08)
}
function rose(g,x,y,r){
 within(g,x,y,r/40,()=>{
  dot(g,0,0,40,amber);dot(g,0,0,36,indigo,black,2)
  for(let n=0;n<6;n++)within(g,0,0,1,()=>{
    paint(g,'M0 0 C-30 -25 -1 -43 0 -26 C2 -43 30 -25 0 0Z',n%2?red:wine,black,2)
    paint(g,'M0 -6 Q-10 -17 0 -24 Q10 -17 0 -6Z',gold,black,1.3)
    dot(g,0,-33,1.5,cream,null)
  },n*A/6)
  dot(g,0,0,8,cream);dot(g,0,0,4,amber,null)
 })
}
function leaf(g,x,y,s,a,c){
 within(g,x,y,s,()=>{
   paint(g,'M0 0 Q-8 -3 -12 -18 L-7 -16 Q-10 -24 0 -38 Q11 -24 7 -17 L14 -21 Q10 -5 0 0Z',c,black,2)
   line(g,0,1,0,-29,black,1.5)
   for(let n=0;n<4;n++)for(let m of [-1,1])line(g,m, -6-n*4, m*(8-n), -12-n*4,m>0?cream:black,.8)
 },a)
}
// Two separately cut celestial bodies. The eyes face each other across the water.
function sun(g){
 for(let n=0;n<24;n++)within(g,0,0,1,()=>{
   paint(g,n%2?'M-8 -48 Q7 -69 0 -87 Q17 -71 7 -47Z':'M-8 -48 L0 -96 L8 -48Z',n%2?amber:gold,black,2.6)
   if(!(n%2))line(g,0,-55,0,-83,red,1)
 },A*n/24)
 dot(g,0,0,54,red);dot(g,0,0,49,grad(g,-42,34,22,-44,amber,gold,cream))
 paint(g,'M-32 -12 Q-20 -23 -5 -11 M13 -12 Q26 -20 36 -11 M7 -10 Q6 -3 14 6 Q9 11 0 8 M-5 21 Q6 15 17 20 Q10 29 -5 21Z',null,wine,2.4)
 for(let x of [-16,24]){
   within(g,x,-6,.8,()=>{paint(g,'M-13 0 Q-1 -11 11 0 Q0 8 -13 0Z',cream,wine,2);dot(g,2,-1,4,wine,null);dot(g,3,-3,1,cream,null)})
   for(let j=0;j<6;j++)line(g,x+j-8,7+j,x+j-4,4+j,red,1)
 }
 for(let j=0;j<10;j++)line(g,-17+j*3,32+(j%2),-14+j*3,36,red,.9)
}
function moon(g){
 for(let n=0;n<9;n++)star(g,sin(n*A/9)*80,cos(n*A/9)*80,n%3?6:11)
 paint(g,'M-34 -61 C75 -69 72 50 -39 60 C-5 55 1 41 3 28 Q-7 24 -5 18 L-13 13 L-6 6 L-24 2 L-5 -14 Q-2 -50 -34 -61Z',
   grad(g,-25,1,46,-3,cream,gold,amber),black,3.5)
 paint(g,'M-5 -14 Q9 -25 23 -14 M-4 -10 Q6 -3 18 -12 M4 -6 L1 -3 M10 -7 L9 -3 M-12 13 L1 13 M-1 27 Q13 26 14 18',null,wine,2.2)
 for(let i=0;i<14;i++)line(g,19+i*.5,21-i*2,27+i*.55,16-i*2,red,.95)
 star(g,-49,-16,13);star(g,-36,25,7)
}
function bird(g){
 // The outer primaries are individually cut, their shafts stained with silver.
 paint(g,'M-22 8Q-53 -27 -61 -76 Q-32 -41 -3 -46 Q16 -31 20 -8Z','#75a4bb')
 paint(g,'M-29 9 Q-40 -28 -14 -42 Q7 -51 27 -88 Q33 -61 15 -47 Q42 -60 54 -79 Q48 -42 21 -35 Q48 -42 66 -53 Q55 -22 23 -22 L56 -24 Q39 -3 15 -7Z',cream)
 for(let n=0;n<4;n++)paint(g,['M-23 -7 Q-20 -33 15 -47','M-14 -4 Q-4 -22 21 -35','M0 -4 Q5 -18 23 -22','M-25 -3 Q-5 -32 15 -11'][n],null,black,2)
 paint(g,'M-40 17 L-85 10 L-59 33 L-72 55 L-35 35 Q5 50 45 8 Q72 2 64 -13 Q51 -29 31 -12 L6 -7 Q-30 -25 -40 17Z',grad(g,0,-14,0,46,cream,'#ebe3ba','#68a5c1'))
 paint(g,'M64 -11 L85 -4 L63 -2Z',gold,black,2)
 dot(g,53,-9,4,black,null);dot(g,54,-10,1.4,cream,null)
 paint(g,'M-49 23 Q2 26 29 -11 M-56 28 L-73 17 M-54 32 L-61 43',null,black,2)
 for(let j=0;j<7;j++)line(g,-21+4*j,35, -14+5*j,29,indigo,1)
 paint(g,'M-48 77Q25 51 74 -5',null,gold,3)
 for(let i=0;i<5;i++)leaf(g,-29+17*i,69-7*i-i*i*.8,.59, i%2?2.2:-.5,i%2?green:sea)
}
function rain(g){
 for(let i=-3;i<=3;i++){
   const y=61-3*i*i,x=20*i-14
   line(g,x+21,-11,x,y,cream,1.3)
   within(g,x,y,.66,()=>paint(g,'M0 -16 C0 -8 -20 12 0 13 C20 12 0 -9 0 -16Z',cream,black,2.5),.29)
 }
 paint(g,'M-69 -4 C-92 -8 -90 -41 -67 -46 Q-64 -73 -36 -66 Q-5 -103 26 -65 Q62 -76 63 -44 C101 -32 84 12 47 0 L-17 4Z',
    grad(g,0,-74,0,0,cream,'#95c4d2',blue))
 paint(g,'M-65 -19 C-50 -40 -25 -11 -13 -26 C-5 -40 -37 -45 -28 -22 M-68 -46 Q-44 -46 -47 -27 M-36 -66 Q-13 -69 -8 -46 M26 -65 Q13 -55 21 -38 M64 -44 Q45 -56 37 -34 M-10 -20 Q14 -2 28 -28 C40 -51 55 -10 32 -13 M-9 -48 Q22 -60 17 -35',null,black,2.5)
 for(let i=0;i<8;i++)line(g,4*i-14,-10,4*i-10,-15,indigo,1)
}
function vine(g){
 paint(g,'M64 -88 Q43 -31 -34 -41 C-80 -50 -54 -81 -33 -69 Q-16 -56 -39 -55 M-8 -43 Q0 -33 0 -5',null,black,10)
 paint(g,'M64 -88 Q43 -31 -34 -41 C-80 -50 -54 -81 -33 -69 Q-16 -56 -39 -55 M-8 -43 Q0 -33 0 -5',null,amber,4)
 for(let [x,y,a,k] of [[-17,-39,-2.17,green],[25,-44,2.36,sea],[35,-48,-.64,green],[52,-28,2.9,green],[-53,-24,-2.68,sea]])
   leaf(g,x,y,1.58,a,k)
 for(let i=0;i<5;i++)for(let j=0;j<5-i;j++){
   const x=(2*j-4+i)*11.8,y=i*21-15
   dot(g,x,y,13,(i+j)%3?'#873966':'#bd3b4d',black,2.7)
   dot(g,x-4,y-4,3.4,'#f4ab79',null)
   paint(g,'M'+(x-5)+' '+(y+6)+'q10 5 13 -6',null,wine,1.4)
 }
}

// The river carries the day from one light to the next.
function valley(g,i,seed){
 const k=['#efbc5e','#acd2b9','#c0dadd','#e7a260','#48799f'][i]
 const c=['#6c694d','#236b6c','#26518a','#745169','#314c77'][i]
 g.save()
 const sc=[.87,.92,.89,1.16,.77][i]
 g.translate(0,582-582*sc);g.scale(i%2?-1:1,sc)
 paint(g,'M-120 540 L-47 506 L-7 546 L74 492 L120 521 V694 H-120Z',c)
 for(let j=0;j<9;j++)line(g,74+3*j,496+2*j,48+3*j,548,black,.9)
 paint(g,'M-120 531 Q-25 536 113 592 L110 645 H-114Z',i===4?blue:green)
 paint(g,'M-103 640 Q-51 539 112 528 V655Z',i===4?indigo:'#39756a')
 g.restore()
 paint(g,'M-115 632 Q-23 565 113 625 V775 H-115Z',grad(g,0,600,0,775,k,i===4?indigo:i===0?'#ad7a47':sea,indigo))
 for(let j=0;j<12;j++){
  const y=626+10*j
  paint(g,'M-116 '+y+'q29 -11 58 0 t58 0 t58 0 t58 0',null,j%3?indigo:black,j%3?1:3.7)
  for(let n=0;n<3;n++){let x=-88+143*seed();line(g,x,y+5,x+19*seed()+3,y+4,cream,1.5)}
 }
 function spire(x,y,s){
  within(g,x,y,s,()=>{
   paint(g,'M-12 0 V-55 H12 V0 Z',k)
   paint(g,'M3 0 V-55 H12 V0 Z',amber,black,1.4)
   paint(g,'M-17 -54 L0 -103 L17 -54 Z',red)
   paint(g,'M-3 -53 L0 -98 L13 -53 Z',wine,black,1)
   for(let n=0;n<3;n++)rect(g,-7,-46+n*14,5,10,black)
   dot(g,0,-107,4,gold,black,1.5)
  })
 }
 if(i===2){
  spire(-8,603,1.15);spire(41,603,.73);spire(-53,607,.67)
  paint(g,'M-75 586L-57 567H55L76 586V604H-73Z',k)
  paint(g,'M-78 583L-61 562H55L80 583Z',red)
  for(let j=-4;j<=4;j++)rect(g,15*j-3,588,6,13,black)
  paint(g,'M-112 598 H112 V649H89 Q62 587 35 646H27 Q0 570 -27 646 H-36 Q-68 587 -89 649H-112Z',amber)
  line(g,-95,606,97,606,black,2)
 }else if(i===0){
  // Light on the turning sails.
  paint(g,'M-31 601 L-20 550 H13 L25 601Z',cream)
  paint(g,'M-26 551 L-5 529 L18 551Z',red)
  rect(g,-11,583,10,18,black)
  for(let n=0;n<4;n++)within(g,-5,552,1,()=>{
    line(g,0,0,0,-54,black,5)
    rect(g,2,-51,12,37,amber)
    for(let i=0;i<=4;i++)line(g,0,-51+i*9,14,-51+i*9,black,1.6)
    line(g,14,-51,14,-15,black,1.6)
  },.94+n*A/4)
  dot(g,-5,552,6,gold)
 }else if(i===1){
  // A boat that follows the dove.
  for(const [x,y] of [[22,483],[-10,501],[51,511]])within(g,x,y,1,()=>{
   paint(g,'M-14 -4Q-4 -5 0 2Q5 -6 16 -7Q6 -3 0 7Z',black,black,1)
  })
  paint(g,'M-48 618 Q-2 628 51 613 L30 639 H-23Z',red)
  line(g,-31,629,34,626,cream,2)
  line(g,2,621,2,537,black,4.2)
  paint(g,'M-2 546 Q-22 568 -39 605 L-2 610Z',cream)
  paint(g,'M7 548 Q40 569 45 601 L7 609Z',gold)
  paint(g,'M2 537 L-29 542 L2 550Z',red,black,2)
  line(g,-3,579,-25,581,black,1.4);line(g,6,579,35,576,black,1.4)
 }else if(i===3){
  // Narrow terraces along the high bank.
  spire(-43,576,.82)
  for(let k=0;k<5;k++){
   for(let s of [-1,1])line(g,0,562+k*11,s*94,528+k*14,s===1?gold:green,9)
   for(let s of [-1,1])line(g,0,566+k*11,s*94,533+k*14,black,2)
   for(let l=-8;l<=8;l++){
     let x=l*9,y=562+k*11-Math.abs(l)*(3-k*.24)
     line(g,x,y,x+1,y-6,black,1.5)
   }
  }
 }else{
  spire(30,593,.84)
  for(let j=0;j<5;j++){
   const x=-42+21*j,y=597+7*sin(j*2)
   paint(g,'M'+(x-16)+' '+y+'v-22l13 -13h20l9 13v22Z',k)
   paint(g,'M'+(x-20)+' '+(y-22)+'l15 -15h24l12 15Z',j%2?red:amber,black,2.4)
   rect(g,x-8,y-16,7,15,gold);rect(g,x+10,y-16,5,7,cream)
  }
 }
 for(let side of [-1,1]){
  within(g,0,0,side,()=>{
   paint(g,'M-114 561Q-74 573 -48 611Q-52 643 -100 684H-114Z',i===4?indigo:sea)
   for(let j=0;j<(i===2?2:i===4?3:1+(i===3));j++){
    const y=582+j*16,x=-86+j*16,h=47+seed()*49
    rect(g,x-2,y-37,4,42,black)
    paint(g,'M'+x+' '+(y-9)+'q-23 -6 0 '+(-h)+'q24 '+(h-9)+' 0 '+h+'Z','#184544')
    line(g,x,y-h+9,x,y-9,black,1.75)
    for(let n=0;n<7;n++)line(g,x-1,y-13-n*4,x-7,y-25-n*4,green,1.2)
   }
   for(let j=0;j<4;j++)leaf(g,-86+7*j,683-j*7,1.08,j*.55,i===4?sea:green)
  },0,1)
 }
}
function glass(g,i,seed){
 const y=peaks[i],h=crests[i]
 const colors=[
  [wine,'#a63b32','#d7803f','#ffd668'],
  [indigo,blue,'#449a99','#fbe19b'],
  ['#202651','#315ba1','#78abd2','#d4e3c8'],
  [wine,'#77284f','#c55a40','#ffc563'],
  ['#111735','#182562',blue,'#9c81a6']
 ][i]
 g.lineJoin='round';g.lineCap='round'
 g.save();g.translate(center(i),0)
 const edge=paint(g,lancet(y,111),grad(g,0,y,0,562,...colors),black,4)
 g.clip(edge)
 // A lattice of small lozenges, each painted a little differently.
 for(let n=-4;n<=4;n++)for(let j=0;j<8;j++){
  let x=35*n,b=83*j+41.5*(n%2)
  paint(g,'M'+x+' '+(b-41.5)+'l35 41.5 -35 41.5 -35 -41.5Z',seed()>.47?'#fff5bd20':'#000a3428',black,2.5)
  dot(g,x,b-41.5,3,gold,black,1.3)
  if(seed()<.52)star(g,x,b,5,4)
 }
 valley(g,i,seed)
 // The row of eyes in the pointed heads.
 rose(g,0,y+93,40)
 for(const u of [-1,1])leaf(g,0,y+129,.87,u*2.33,sea)
 // Medallions. A different sky behind each creature.
 within(g,0,h,1,()=>{
  dot(g,0,0,109,red,black,6)
  dot(g,0,0,101,amber)
  dot(g,0,0,97,grad(g,0,-101,0,101,indigo,[red,sea,blue,indigo,'#101b4b'][i]))
  for(let n=0;n<48;n++){
   let x=105*cos(n*A/48),y=105*sin(n*A/48)
   dot(g,x,y,3.3,n%3?gold:cream,black,1)
  }
  for(let n=0;n<12;n++){
    let x=95*cos(n*A/12),y=95*sin(n*A/12)
    line(g,x,y,x*.44,y*.44,black,1.7)
    if(i>0&&i<4)star(g,x*.86,y*.86,5.5,4)
  }
  ;[sun,bird,rain,vine,moon][i](g)
 })
 // The flowering of the banks.
 for(let u of [-1,1])within(g,0,0,u,()=>{
   paint(g,'M0 765 Q-25 687 -77 709 Q-98 726 -73 741 C-57 741 -49 717 -69 719',null,black,8)
   paint(g,'M0 765 Q-25 687 -77 709 Q-98 726 -73 741 C-57 741 -49 717 -69 719',null,gold,3.5)
   leaf(g,-46,712,.94,-.45,green);leaf(g,-36,724,.95,-2.15,sea)
 },0,1)
 rose(g,0,708,36)
 for(const [r,c,w] of [[104,black,21],[104,red,13],[104,amber,7],[104,black,3],[96,gold,2]]){
   paint(g,lancet(y+1.62*(111-r),r,775-(111-r)),null,c,w)
 }
 for(let x of [-104,104])for(let b=y+176;b<767;b+=21)
   dot(g,x,b,4,gold,black,1.7)
 for(let k=0;k<9;k++)for(let u of [-1,1]){
   let z=k/9
   dot(g,104*(2*z-z*z)*u,y+12+104*(1.32*z+.28*z*z),4,gold,black,1.7)
 }
 g.restore()
}
function nave(g,r){
 rect(g,0,0,W,H,grad(g,0,0,0,H,'#111821','#393330','#191d24','#0b111c'))
 for(let j=0;j<14;j++)for(let k=-1;k<10;k++){
   let x=184*k-92*(j%2),y=j*72
   rect(g,x+2,y+2,181,69,r()>.54?'#b2845411':'#00091919')
   line(g,x,y,x+184,y,black,2);line(g,x,y,x,y+71,black,1.5)
   line(g,x,y+2,x+184,y+2,'#ffce9125',1)
   for(let m=0;m<37;m++){
     let a=x+156*r(),b=y+71*r()
     line(g,a,b,a+21,b-7,'#06091043',r()*1.6)
   }
 }
 for(let j=0;j<5;j++)within(g,center(j),0,1,()=>{
   for(let [w,c] of [[57,'#0a1119'],[49,'#695440'],[45,'#332e2a'],[38,'#0b0e15'],[33,'#453b32'],[25,'#85694b'],[22,'#272528'],[17,'#12121c'],[9,'#574532'],[6,'#070b0f']]){
     paint(g,lancet(peaks[j],111),w===57?black:null,c,w)
   }
 })
 for(let j=0;j<6;j++){
  const x=center(j)-133,y=j===0||j===5?385:298-49*(j===2||j===3)
  for(let [w,h,b] of [[24,784,y],[39,y+39,y-8],[49,y+11,y-11],[53,y-7,y-14],[43,793,732],[53,789,763]]){
   rect(g,x-w/2,b,w,h-b,grad(g,x-w/2,0,x+w/2,0,black,'#49392d','#806449','#39322c','#17181d','#513d2d',black))
   line(g,x-w/2,b,x+w/2,b,'#ae8c63',1.5)
   line(g,x-w/2,h,x+w/2,h,black,3)
  }
  for(let n of [-1,1])leaf(g,x,y+28,1.06,n*.39,'#72573f')
 }
 for(let y of [789,798,809,842,850,882]){
   rect(g,0,y,W,14,grad(g,0,y,0,y+14,'#71543b','#362c29',black))
 }
 for(let x of [0,W])within(g,x,0,x?1:-1,()=>{
    rect(g,-125,-2,125,H+2,grad(g,-126,0,-4,0,black,'#272525','#1c1e23',black))
    line(g,-120,0,-120,H,'#604a35',2)
 })
 rect(g,0,0,W,H,grad(g,0,0,W,0,'#040813dd','#0a0d1600','#0a0d1600','#0a0d1600','#040813dd'))
 rect(g,0,0,W,H,grad(g,0,0,0,H,'#050b158a','#00000100','#00000100','#050b1500','#050912bd'))
}

// A fixed pattern of pits, bubbles and waviness in the panes. Use the
// backing canvas pixels once when firing a new plate, never during play.
function enamel(c,seed){
 const g=c.getContext('2d'),w=c.width,h=c.height
 const img=g.getImageData(0,0,w,h),a=img.data
 const mote=()=>seed()-.5
 const wide=ceil(w/34),tall=ceil(h/34)
 function ceil(x){return Math.ceil(x)+2}
 const map=Float32Array.from({length:wide*tall},mote)
 const wave=Float32Array.from({length:h},(_,j)=>3*sin(j*20/h)+5*sin(j*135/h))
 for(let y=0,i=0;y<h;y++){
   let v=y/34,b=floor(v)*wide,f=v%1
   for(let x=0;x<w;x++,i+=4){
     if(!a[i+3])continue
     const u=(x+9+wave[y])/34,k=b+floor(u),z=u%1
     let p=map[k]*(1-z)+map[k+1]*z,q=map[k+wide]*(1-z)+map[k+wide+1]*z
     const lum=1+.41*(p+(q-p)*f)+.23*mote(),dust=10*mote()
     for(let j=i;j<i+3;j++)a[j]=a[j]*lum+dust
   }
 }
 g.putImageData(img,0,0)
}
function plate(w,h){
 const s=w/W,wall=paper(w,h),cells=paper(w,h),seed=rng(1927)
 for(const c of [wall,cells]){
   let g=c.getContext('2d')
   g.scale(s,h/H)
   if(c===wall)nave(g,seed)
   else for(let i=0;i<5;i++)glass(g,i,seed)
   g.setTransform(1,0,0,1,0,0);enamel(c,seed)
 }
 // A small, soft duplicate lets a little light escape around the leading.
 const blur=paper(60,34),bg=blur.getContext('2d')
 bg.imageSmoothingQuality='high'
 bg.drawImage(cells,0,0,60,34)
 return {wall,cells,blur,s}
}
window.Glass=function(canvas,piece){
 const g=canvas.getContext('2d'),ensemble=piece.code==='panes'
 const rows=piece.notes.slice().sort((a,b)=>a[0]-b[0])
 const levels=new Float32Array(piece.voices.length)
 const choir=i=>ensemble?floor(i/5):i
 let picked=-1,back=null,last=[1,0,false],closed=false
 function clear(){
   if(back)for(let c of [back.wall,back.cells,back.blur])c.width=c.height=1
   back=null
 }
 function draw(bar,t,playing){
   if(closed||!canvas.width||!canvas.height)return
   last=[bar,t,playing]
   const w=max(640,min(1920,Math.ceil(canvas.width/160)*160)),h=w*9/16
   if(!back||w!==back.cells.width){clear();back=plate(w,h)}
   levels.fill(0)
   let lo=0,hi=rows.length
   // Search from the playhead, so that seeking in silence and replaying
   // a phrase show exactly the same view as a continuous performance.
   while(lo<hi){let m=(lo+hi)>>1;if(rows[m][0]<t+.15)lo=m+1;else hi=m}
   for(let j=lo-1;j>=0&&rows[j][0]>t-12;j--){
     const [on,off,,v,,i]=rows[j]
     if(off<t-3)continue
     let e=min(1,max(0,(t-on+.15)*3.85))
     e=e*e*(3-2*e)*exp(-max(0,t-off)*1.64)
     if(picked>=0&&i!==picked)e*=.2
     e*=min(1.1,v/59)
     levels[i]=max(levels[i],e)
   }
   const q=(bar-1)*piece.meter,turn=ensemble?102.5:145
   const meeting=exp(-(((q-turn)/(q>turn?4:1.9))**2))
   const {wall,cells,blur,s}=back
   g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0)
   g.drawImage(wall,0,0,W,H)
   g.globalCompositeOperation='lighter'
   for(let i=0;i<5;i++){
     let x=center(i),focus=picked<0?0:choir(picked)===i?1:-1
     let lit=ensemble?0:levels[i],air=lit
     if(ensemble)for(let j=0;j<5;j++){
       const l=levels[i*5+j]
       lit=max(lit,l);air+=l
     }
     let bright=.62+min(.47,lit*.30+air*.10)+.078*meeting
     if(picked>=0)bright=focus===1?bright+.21:bright*.61
     g.globalAlpha=min(1,bright)
     g.drawImage(cells,(x-120)*s,0,240*s,h,x-120,0,240,H)
     if(bright>1){
       g.globalAlpha=bright-1
       g.drawImage(cells,(x-120)*s,0,240*s,h,x-120,0,240,H)
     }
     g.globalAlpha=1
     bathe(g,x,376,230,349,light[i],.022+.073*(bright-.48))
     bathe(g,x,788,170,79,light[i],.065*bright)
     // In the larger setting, five separate highlights in each window.
     // From top to bottom, the rose, the emblem, hills, water, the flowers.
     if(ensemble){
       const y=[peaks[i]+93,crests[i],538,617,708]
       for(let j=0;j<5;j++){
         let strength=levels[5*i+j]
         if(picked===5*i+j)strength+=1.3
         if(strength>.02)bathe(g,x,y[j],138,118,cream,strength*.12)
       }
     }
   }
   g.globalAlpha=(picked<0?.18:.07)+meeting*.18
   g.drawImage(blur,0,0,W,H)
   g.restore()
 }
 return {draw,focus(i){picked=i>=0&&i<piece.voices.length&&Number.isInteger(i)?i:-1;draw(...last)},
   reset(){picked=-1;draw(...last)},destroy(){closed=true;clear()}}
}
})()
