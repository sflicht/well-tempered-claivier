/* Six nocturnes, in twelve impressions. All paths drawn in stage coordinates.
   The orchestra is heard from inside at first, then across water. */
(function(){
'use strict';
const W=1440,H=810,{cos,sin,PI,abs,min,max,floor,exp,pow,sqrt}=Math;
const sat=x=>max(0,min(1,x)),ease=x=>sat(x)**2*(3-2*sat(x));
const dark='#101b28', black='#0c1821', brass='#bc854a', gold='#f3c579', ivory='#fff3c5';
function rng(n){return ()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296)}
function plate(){const p=document.createElement('canvas');p.width=W;p.height=H;return p}
function line(g,x,y,u,v,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function rec(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function dot(g,x,y,r,c,h=r,a=0){g.fillStyle=c;g.beginPath();g.ellipse(x,y,r,h,a,0,PI*2);g.fill()}
function path(g,d,c,b,w=1){let p=new Path2D(d);if(c){g.fillStyle=c;g.fill(p)}if(b){g.lineWidth=w;g.strokeStyle=b;g.stroke(p)}}
function grad(g,a,b,...c){const p=g.createLinearGradient(0,a,0,b);c.forEach((x,i)=>p.addColorStop(i/(c.length-1),x));return p}
function glow(g,x,y,r,c){let v=g.createRadialGradient(x,y,0,x,y,r);v.addColorStop(0,c);v.addColorStop(1,c.slice(0,7)+'00');dot(g,x,y,r,v)}
function place(g,x,y,s,fn,a=0,sy=s){g.save();g.translate(x,y);g.rotate(a);g.scale(s,sy);fn(g);g.restore()}
function flame(g,x,y,s,t){
 glow(g,x,y,122*s,'#ffb34236');glow(g,x,y,39*s,'#ffcb5684');
 dot(g,x,y,4*s,ivory,8*s+s*sin(t*7),.11*sin(4*t));
}
function lantern(g,x,y,s,t){
 place(g,x,y,s,g=>{
  path(g,'M-17 -14L0 -25L17 -14L12 15H-12Z',black,brass);
  rec(g,-10,-11,20,23,'#fa9e36');dot(g,0,-25,3,black);
  flame(g,0,0,1,t);line(g,-6,-11,-6,12,brass,1.4);line(g,6,-11,6,12,brass,1.4)
 })
}
// Boughs and stippled leaves, picked out along their upper edges.
function tree(g,x,y,h,colour,light,n,bend=0,leaf=1){
 const r=rng(n);let t=[];
 function branch(x,y,a,l,w,k){
  const b=a+(r()-.5)*.36,u=x+l*sin(b),v=y-l*cos(b);
  line(g,x,y,u,v,colour,w);if(w>4)line(g,x-w*.31,y,u-w*.31,v,light,w*.08);
  if(k){
   branch(u,v,b+(r()-.5)*.31,l*.80,w*.73,k-1);
   const d=(r()<.5?1:-1);branch(u,v,b+d*(.29+r()*.74),l*(.42+.42*r()),w*.61,k-1);
   if(r()<.36)branch(u,v,b-d*(.33+.45*r()),l*.63,w*.54,k-1)
  }else t.push([u,v])
 }
 g.save();g.lineCap='round';branch(x,y,bend,h*.246,h*.062,h>300?7:5);g.restore();
 for(const [u,v] of t){
  let l=h*(.035+r()*.044);
  for(let j=0;j<26*leaf;j++){
   let a=r()*6.28,d=r()*l,X=u+d*sin(a),Y=v+d*cos(a)*.72;
   dot(g,X,Y,h*(.004+r()*.009),Y<v-l*.41&&r()<.14?light:colour,h*(.002+.003*r()),r()-.43)
  }
 }
}
function hills(g,k,h,c,seed){
 const r=rng(seed),y=x=>h-33*sin(seed+x/155)-18*cos(seed+x/71)-8*sin(x/42);
 let p='M-8 815';
 for(let x=-8;x<W+16;x+=5)p+='L'+x+' '+(y(x)-r()*3);
 path(g,p+'V815Z',c);
 for(let i=0;i<800;i++){
  const x=r()*W;dot(g,x,y(x),3+r()*8,c,k*r()+4)
 }
}
function town(g,x,y,w,s,c,lit,seed){
 let r=rng(seed),lamps=[];
 place(g,x,y,s,g=>{
  const n=floor(w/s/42);
  for(let j=0;j<n;j++){
   const a=j*42,b=-19-r()*28-(.5-abs(j/n-.5))*72;
   const tower= j==floor(n*.43)||j==floor(n*.56);
   rec(g,a,b,46,-b+4,c);path(g,'M'+a+' '+b+'l19 -27l27 27Z',c);
   line(g,a,b,a+19,b-27,lit?'#dfaf7656':'#f7c08896',1.4);
   rec(g,a+30,b-20,4,18,c);
   if(tower){
    place(g,a+22,b,1,g=>{
     path(g,'M-14 0V-72H-18L-11 -84Q-22 -95 -7 -110L0 -164L7 -110Q22 -95 11 -84L18 -72H14V0Z',c);
     rec(g,-17,-63,34,3,c);line(g,0,-148,0,-176,c,2);line(g,-6,-170,6,-170,c,2);
     if(lit)dot(g,0,-45,5,gold)
    })
   }
   for(let y1=b+10;y1<-7;y1+=18)for(let j=0;j<3;j++){
    let x1=a+8+12*j;
    if(lit&&r()<.13){rec(g,x1,y1,4,7,gold);lamps.push([x+s*x1,y+s*y1])}
    else rec(g,x1,y1,4,7,'#0615266b')
   }
  }
 });return lamps
}
const palettes=[
 ['#295568','#6b9197','#ffd8a1','#ef965d','#b06956','#5e4849'],
 ['#203e5a','#667b8e','#f4ad77','#df6945','#834556','#49364a'],
 ['#182e51','#426d89','#d49f88','#e0975c','#724961','#3c3f54'],
 ['#142850','#395e7b','#7294a2','#d7b083','#526680','#30495a'],
 ['#102443','#265075','#5188a0','#9abcba','#48677c','#244356'],
 ['#071532','#14365a','#365f7c','#80a0ab','#30516c','#233c52']
];
function sky(g,k,F,mx,my){
 const p=palettes[k],r=rng(562+k*71+F);
 rec(g,0,0,W,H,grad(g,0,570,...p.slice(0,4)));
 if(k>1)for(let i=0;i<135;i++)dot(g,W*r(),r()*280,.2+r()*.84,'#fff4bc88');
 const h=k<=1?47:40;
 glow(g,mx,my,h*6,k<=1?'#ffad5185':'#e5f5ec46');glow(g,mx,my,h*2,'#ffdd9560');
 dot(g,mx,my,h,k<=1?'#fff1bf':'#fff4c9');
 for(let i=0;i<37;i++){
  const x=r()*W,y=r()*400+42,z=20+r()*132;
  for(let j=0;j<16;j++)dot(g,x+(r()-.5)*z,y+r()*18,z*(.05+r()*.7),k<=2?'#ffd7af14':'#c4edee09',.5+r()*2,-.018)
 }
 hills(g,8,420,p[4],130+k);hills(g,15,500,p[5],582-k)
}
function boards(g,y){
 let r=rng(431);rec(g,0,y,W,H-y,grad(g,y,H,'#49332e','#a6683e','#452725'));
 for(let i=-13;i<14;i++)line(g,720+i*65,y,720+i*193,H,'#2b1a1dce',2);
 for(let j=0;j<1300;j++){
  const x=r()*W,v=y+r()*(H-y);line(g,x,v,x+r()*84,v-.5,r()<.5?'#e9a95830':'#220e102f')
 }
 for(let x of [257,1084])glow(g,x,y+55,200,'#ffb14365')
}
function curtain(g,side){
 place(g,side?W:0,0,side?-1:1,g=>{
  const shape='M0 0H366Q355 280 135 438Q214 504 242 821H0Z';
  path(g,shape,grad(g,0,820,'#461728','#9a3326','#521826','#7d2221','#331524'));
  g.save();g.clip(new Path2D(shape));
  for(let i=0;i<19;i++){
   let x=14+i*19;path(g,'M'+x+' -12Q'+x+' 308 '+(i*7.5)+' 438Q'+(i*12)+' 675 '+(i*15)+' 840',null,i%2?'#150e217a':'#fc8a4436',i%2?13:4)
  }
  g.restore();path(g,shape,null,brass,6);path(g,'M366 0Q335 226 112 438Q190 514 219 821',null,gold,2);
  path(g,'M-7 409Q48 454 143 427L148 448Q51 475 -7 434Z',brass,gold,2);
  line(g,134,441,163,502,gold,5);dot(g,163,501,10,brass);
  for(let j=0;j<15;j++)line(g,159+j*.66,501,148+j*2.2,552,gold)
 },0,1)
}
function dancer(g,x,y,s,angle,lady,left,hand,body){
 place(g,x,y,left?-s:s,g=>{
  dot(g,0,0,89,'#24151e70',6);
  for(let z of [-1,1]){
   let a=z*(17+hand*5);line(g,z*8,-86,a,-6,lady?'#331f28':'#482635',12);dot(g,a+4,-5,14,black,5);
   if(!lady){line(g,z*8,-87,a,-45,body,20);line(g,a,-39,a,-6,'#e2bf93',8)}
  }
  if(lady){
   path(g,'M-21 -164Q-2 -155 18 -164L14 -114Q66 -88 86 -16Q25 4 -97 -16Q-69 -99 -16 -114Z',body,gold,1.5);
   for(let a=-3;a<=3;a++)path(g,'M'+(a*4)+' -109 Q'+a*19+' -55 '+(a*24-6)+' -21',null,a%2?'#27173285':'#ffd18277',7);
   path(g,'M-92 -25Q0 -3 82 -25M-20 -154L0 -117L16 -154',null,gold,3)
  }else{
   path(g,'M-28 -159L7 -168L25 -153L21 -109L38 -61L12 -68L4 -98L-4 -68L-58 -52L-20 -111Z',body,gold,1.7);
   path(g,'M-3 -163L14 -130L9 -104L-1 -130Z','#ecd8ae');
   for(let j=0;j<6;j++)dot(g,16,-148+8*j,1.9,gold)
  }
  dot(g,2,-180,15,'#c98b65',20);dot(g,16,-180,3,'#b8785d');
  for(let i=0;i<8;i++)dot(g,-12+8*sin(i),-193+i*5,8,'#efdcb9');
  dot(g,1,-197,19,'#efdcb9',8);
  if(!lady)path(g,'M-33 -203L-4 -199L17 -212L29 -197Q-12 -181 -33 -203Z',black,gold,1.4);
  else{dot(g,-12,-210,13,'#e8caa4');dot(g,-3,-211,6,body)}
  g.lineCap='round';
  line(g,-16,-152,-39,-121,body,16);line(g,-39,-121,-21,-111,body,10);
  line(g,16,-148,50,-129-hand*7,body,16);
  line(g,50,-129-hand*7,85,-147-hand*14,'#deb188',8);
  dot(g,88,-149-hand*14,8,'#f0c293',4,-.29)
 },angle,s)
}
function stage(g,F){
 sky(g,0,F,805,328);town(g,285,535,920,.75,'#714544',0,410);
 for(let j=0;j<9;j++){let x=207+j*128;dot(g,x,488,34,'#263636',112);rec(g,x-5,478,10,150,'#243635')}
 for(let x=125;x<1410;x+=35){rec(g,x-5,522,10,82,'#32292b');dot(g,x,576,11,'#32292b',26)}
 rec(g,0,514,W,16,'#392b2b');rec(g,0,514,W,3,gold);boards(g,600);
 for(let i=0;i<4;i++)place(g,360*i,0,1,g=>{
  path(g,'M0 0H360Q169 207 0 0Z','#571d29',brass,5);
  for(let j=0;j<5;j++)path(g,'M4 0Q169 '+(98+j*20)+' 356 0',null,'#d455313e',7)
 });
 curtain(g,1);curtain(g,0)
}

function violin(g){
 let r=rng(152);
 // The edge and the purfling follow the same mould.
 const d='M0 -341C-76 -346 -93 -292 -87 -260L-98 -241C-60 -249 -45 -165 -106 -171L-94 -151C-149 -43 -84 0 0 0C84 0 149 -43 94 -151L106 -171C45 -165 60 -249 98 -241L87 -260C93 -292 76 -346 0 -341Z';
 path(g,'M-14 -290L-12 -549Q-31 -572 -22 -610L24 -610L14 -549L16 -290Z','#955025',gold,2);
 for(let i=0;i<4;i++){
  let x=i%2?34:-34,y=-595+13*i;line(g,0,y,x,y,black,6);dot(g,x,y,7,black,11)
 }
 dot(g,0,-618,23,'#8e411f',14);dot(g,0,-618,14,'#ba6625',12);
 path(g,'M-20 -609Q8 -623 20 -609M-16 -601H15',null,gold,2);
 place(g,-15,-3,1,g=>path(g,d,'#3b191c',brass,2));
 path(g,d,grad(g,-337,0,'#783421','#e7872c','#8b3219','#e9842d','#6f251b'),gold,3);
 g.save();g.clip(new Path2D(d));glow(g,61,-199,143,'#ffd76497');
 for(let j=0;j<390;j++){
  let x=r()*226-113;line(g,x,0,x,-342,r()<.5?'#56222043':'#ffea9021',.4+r()*.7)
 }
 g.restore();
 place(g,0,-6,.959,g=>path(g,d,null,'#411c1a',3));
 for(let a of [-1,1])place(g,0,0,a,g=>{
  path(g,'M34 -222C30 -247 62 -228 59 -205S35 -160 59 -144Q68 -139 68 -149C62 -123 36 -145 41 -168S65 -212 43 -222Z','#36191b');
  dot(g,36,-222,6,'#34141b');dot(g,66,-148,6,'#34141b')
 },0,1);
 path(g,'M-11 -554H11L26 -243H-26Z',black,brass,1.5);
 path(g,'M-8 -6L-27 -117Q0 -130 27 -117L8 -6Z',black,brass,2);
 dot(g,0,-106,21,'#553c31',4);
 path(g,'M-35 -178Q0 -188 35 -178V-169H-35Z','#ebc989','#67341c');
 for(let i=-1.5;i<=1.5;i++){
  line(g,6*i,-554,14*i,-180,'#fceaba',1.1);
  line(g,14*i,-180,11*i,-113,ivory,1.15)
 }
}
function strings(g,F){
 sky(g,1,F,F?932:562,303);
 town(g,221,530,1050,1,'#443041',true,44);
 rec(g,130,535,1250,75,grad(g,535,610,'#7d4c42','#524055'));
 for(let x=110;x<W;x+=182){rec(g,x,0,13,570,dark);rec(g,x,0,2,570,brass)}
 rec(g,0,234,W,13,dark);
 for(let x of [0,W])place(g,x,0,x?-1:1,g=>{
  path(g,'M0 0H755Q140 4 168 576H0Z','#211923');
  path(g,'M170 570Q144 21 690 0M132 560Q129 20 623 0',null,'#875339',5)
 },0,1);
 boards(g,569);rec(g,0,552,W,25,'#281e23');rec(g,0,551,W,4,brass);
 let x=F?425:993;
 if(F){
  for(let j=0;j<4;j++)place(g,777+j*95,630,.40+j*.025,violin,.20+j*.052)
 }
 dot(g,x,704,218,'#140f1a91',16);
 place(g,x,721,1.03,violin,F?-.34:.28);
 let y=F?1225:260;
 place(g,y,687,1,g=>{
  dot(g,0,0,70,black,17);dot(g,0,-5,54,brass,11);
  path(g,'M-57 -7Q-3 -20 -18 -116H18Q3 -20 57 -7Z','#663323',gold,2);
  dot(g,0,-67,28,brass,23);dot(g,0,-110,42,'#b47539',12);
  rec(g,-16,-229,32,120,'#ebbd77');rec(g,-14,-229,8,117,ivory)
 })
}
function coach(g,x,y,s,t){
 place(g,x,y,s,g=>{
  dot(g,0,0,169,'#10142170',7);
  for(let X of [-100,-4]){
   place(g,X,-27,X< -10?1:.81,g=>{
    for(let i=0;i<8;i++)line(g,0,0,30*cos(i*.7854),30*sin(i*.7854),black,2);
    g.beginPath();g.arc(0,0,29,0,PI*2);g.strokeStyle=black;g.lineWidth=5;g.stroke();dot(g,0,0,5,brass)
   },t*.92)
  }
  path(g,'M-138 -130Q-80 -162 -15 -131L-25 -63L17 -61V-42H-137L-126 -74Z','#1e1a24',brass,2);
  for(let X of [-125,-89,-53]){
   rec(g,X,-125,25,41,'#e09241');rec(g,X+2,-124,16,36,'#f3d295');rec(g,X+18,-124,3,39,brass)
  }
  line(g,-135,-72,8,-72,brass,3);dot(g,-71,-67,9,brass,6);
  path(g,'M-33 -86L-5 -122L8 -114L9 -98L28 -85L33 -63H16L11 -74H-35Z',black);
  dot(g,4,-125,9,black);dot(g,2,-133,17,black,5);rec(g,-6,-146,17,13,black);
  // The rocking gait of a single posting horse.
  const b=2*sin(t*3.6);
  place(g,111,-57+b,1,g=>{
   for(let a of [-1,1])for(let j of [0,1]){
    let x=a*29,m=t*3.6+j*PI+a*1.15,
    u=x+9*cos(m),v=30+b*.2-5*sin(m),z=x+21*cos(m-.7);
    line(g,x,6,u,v,black,8);line(g,u,v,z,55-b-10*max(0,sin(m)),black,5);
    dot(g,z+2,55-b-10*max(0,sin(m)),6,black,3)
   }
   path(g,'M-41 -1Q-52 -10 -65 37Q-71 -17 -39 -19Q-14 -19 11 -16Q24 -18 39 -46L39 -61L47 -50L57 -59L56 -44L73 -26L66 -18L43 -28Q51 -10 37 5Q21 26 -15 16Q-46 26 -41 -1Z',black);
   path(g,'M-110 -31Q-15 -5 60 -28 M-106 9L28 0',null,black,2);
   path(g,'M21 -21L27 11M52 -42L60 -24',null,brass,2)
  });
  lantern(g,-139,-97,.72,t)
 },0,abs(s))
}
function road(g,F){
 const r=rng(28);
 sky(g,2,F,F?915:476,F?173:228);town(g,358,502,690,.65,'#333141',true,45);
 hills(g,35,525,'#1d3037',64);rec(g,0,543,W,290,grad(g,543,H,'#283337','#13242b'));
 const road='M699 499C867 522 901 529 722 563Q477 593 1171 810H264C28 646 345 608 639 556Q842 520 699 499Z';
 path(g,road,grad(g,500,810,'#c28357','#aa7756','#74513f'));
 g.save();g.clip(new Path2D(road));
 for(let i=0;i<1770;i++){let x=r()*W,y=490+r()*340;line(g,x,y,x+5+r()*57,y-1,r()<.5?'#3c21373f':'#ffcf8029')}
 path(g,'M570 810C46 602 827 599 803 535M925 810Q144 609 715 562',null,'#3328364d',7);g.restore();
 for(let x of [105,1280,37,1122,1370,345])tree(g,x,534+(r()*110),x==345||x==1122?320:750,'#13252c','#704938',x,-.18+r()*.34);
 for(let j=0;j<1340;j++){
  let x=r()*W,y=595+r()*243;
  if(x<245||x>720+(y-600)*2.3)line(g,x,y,x+r()*28-14,y-6-r()*21,r()<.45?'#414839':'#10212c',2)
 }
}

function arch(g,x,y,w,h,c,cut){
 place(g,x,y,1,g=>{
  g.scale(w/200,h/180);
  path(g,'M-106 -180H106V0H74V-43C74 -175 -74 -175 -74 -43V0H-106Z',c);
  path(g,'M-81 0V-45C-81 -187 81 -187 81 -45V0',null,cut,3);
  for(let i=0;i<17;i++){
   const a=i*PI/16;line(g,82*cos(a),-49-102*sin(a),101*cos(a),-49-122*sin(a),cut,1.4)
  }
  rec(g,-107,-176,214,5,cut);
  for(let x of [-98,98])rec(g,x-30,-51,60,10,c)
 })
}
function water(g,k,F){
 const y=523,mx=k==3?(F?720:704):F?984:537,my=k==3?213:F?228:129,r=rng(444+k),lamps=[];
 sky(g,k,F,mx,my);let dusk=k==5;
 if(dusk){
  let x=F?278:458;
  lamps.push(...town(g,x,y,F?590:840,F?.81:1.05,'#101e32',true,859));
 }else{
  town(g,F?325:586,495,571,.69,'#2d4553',true,836);
  for(let i=0;i<7;i++)arch(g,720+(i-3)*244,y,244,i==3?233:216,'#263340','#817064');
  rec(g,0,y-231,W,16,'#1c2837');rec(g,0,y-231,W,3,'#ba9371');
  for(let x=110;x<W;x+=244){rec(g,x-7,y-266,14,46,'#22313b');dot(g,x,y-268,9,'#22313b')}
  if(!F){
   rec(g,294,226,108,317,'#121f29');
   path(g,'M270 230L348 157L423 230Z','#18252f');
   dot(g,348,298,15,'#c48852',34);rec(g,346,258,4,80,'#172730');
   line(g,348,184,348,104,'#121f29',6);line(g,329,124,367,124,'#121f29',6)
  }
 }
 rec(g,0,y,W,2,'#091826');
 const d=g.getImageData(0,0,W,H),pixels=new Uint32Array(d.data.buffer);
 for(let j=0;j<H-y;j++){
  const m=1+17*(j/(H-y))**1.65,dx=Math.round((r()-.5)*m*2);
  const src=W*(y-1-j),dst=W*(y+j);
  pixels.copyWithin(dst+max(0,dx),src+max(0,-dx),src+W-max(0,dx));
 }
 g.putImageData(d,0,0,0,y,W,H-y);
 rec(g,0,y,W,H-y,grad(g,y,H,'#10264365','#10213ea1','#101c2fc7'));
 for(let j=0;j<2000;j++){
  const x=r()*W,u=y+r()*(H-y);line(g,x,u,x+3+r()*57,u,r()<.7?'#08122249':'#d5dbd421')
 }
 for(let [x,Y] of lamps)for(let j=0;j<7;j++){
  let u=y+r()*(y-Y+25);
  line(g,x-r()*4,u,x+r()*9,u,'#ffb45d67')
 }
 if(!dusk){
  for(let x of (F?[18,1404]:[110,1200,1360]))tree(g,x,583,521,'#101d2b','#44404a',x,.2-r()*.47,.56);
  for(let x of [0,W])place(g,x,0,x?-1:1,g=>{
   path(g,'M0 478L58 537L173 561L263 598L0 622Z','#101e2a');
   for(let i=0;i<20;i++)dot(g,14+r()*206,583+r()*16,40,black,6)
  },0,1)
 }else{
  const x=F?105:1342,side=F?1:-1;
  tree(g,x,759,815,'#071322','#293246',163,side*.23,F?.32:.8);
  tree(g,x-101*side,714,574,'#071322','#293246',124,side*.11);
  path(g,'M0 680Q360 714 536 782Q908 868 1440 657V818H0Z','#0b1722');
  for(let j=0;j<670;j++){
   let x=W*r(),y=697+sin((x/W)*PI)*108;
   line(g,x,y+14,x-14+r()*28,y-54*r()**3,black,1.6)
  }
 }
 return lamps
}
function stair(g,F){
 sky(g,4,F,F?545:917,183);
 town(g,180,540,1100,.63,'#213042',true,104);
 rec(g,0,545,W,270,grad(g,545,H,'#35455a','#192e43'));
 // Two flanking flights. Each tread has a narrow bevel in the light.
 function flight(x,y,dir,z){
  place(g,x,y,dir*z,g=>{
   path(g,'M0 -361L652 0V394H0Z','#162639');
   for(let j=0;j<23;j++){
    const a=j*29,b=j*16-367;
    rec(g,a-2,b,30,110,'#172139');rec(g,a-2,b,31,4,'#a59777');
    rec(g,a+28,b,2,21,'#544741');
    if(j%2===0){
     rec(g,a,b-68,14,68,'#23354a');rec(g,a-3,b-66,20,7,'#70614e');
     dot(g,a+7,b-31,12,'#23354a',18);line(g,a+2,b-60,a+2,b-5,'#aa956f',1.5)
    }
   }
   line(g,-10,-444,659,-74,'#19273b',16);line(g,-10,-454,659,-84,'#c69a61',3)
  },0,z)
 }
 for(let i=0;i<7;i++)arch(g,720+242*(i-3),573,244,145,'#29364b','#7d7b6f');
 for(let x of [150,305,1109,1266]){
  dot(g,x,369,30,'#162a36',66);rec(g,x-6,375,12,53,'#102331')
 }
 flight(1440,753,-1,F?.64:.89);flight(0,796,1,F?.97:.56);
 // A lantern above each column of a small tempietto.
 let X=F?1010:445;
 place(g,X,440,F?.96:1.08,g=>{
  for(let i=-2;i<=2;i++){
   let x=i*57;rec(g,x-10,-198,20,196,'#1e2a3d');
   rec(g,x+6,-181,3,168,'#a89574');
   for(let b of [-198,-184,-15,-5])rec(g,x-16,b,32,9,'#485264')
  }
  rec(g,-148,-213,296,26,'#172538');
  rec(g,-148,-212,296,3,brass);
  path(g,'M-146 -219Q-133 -302 -43 -349L-19 -368H19L43 -349Q133 -302 146 -219Z','#15283b','#8c846f',2);
  for(let x=-3;x<4;x++){
   path(g,'M0 -369Q'+x*37+' -300 '+x*44+' -218',null,'#687375',2)
  }
  dot(g,0,-374,10,'#16283e');line(g,0,-381,0,-425,dark,4);
  rec(g,-156,-221,312,8,'#b79264');
 });
 return [X]
}
function candleWatch(g,F,t,k,beat,X,q){
 const mx=k==3?(F?720:704):F?984:537;
 for(let j=0;j<62;j++){
  let x=mx+sin(8+j*225)*(15+j*.95),u=528+j*3.85+sin(.83*t+j*59)*2,w=6+10*(1+sin(.7*t+j*632));
  line(g,x,u,x+w,u,j%4?'#c6e3ee39':'#fbe6bf51',.5+j*.024)
 }
 if(k==3){
  for(let x of [598,842]){
   lantern(g,x,245,.87,t);glow(g,x,245,61+beat*51,'#ffd5813d')
  }
  const x=F?572+261*sin(PI*sat(q/336)):580+315*ease(q/99);
  place(g,x,589,.91,g=>{
   path(g,'M-85 -14Q-44 -4 81 -14L57 0H-59Z',black);
   line(g,51,-7,51,-45,black,3);lantern(g,51,-39,.61,t)
  },.009*sin(.53*t))
 }else{
  for(let [x,y] of X)if(x%2<.65)glow(g,x,y,20+beat*8,'#ff9e4754')
  // In each eight-quarter measure of the memorial walk one different
  // household answers. Almost all light up together at the end.
  if(!F){
   for(let j=0;j<24;j++){
    const [x,y]=X[(j*7)%X.length],weight=exp(-(((q-j*8-3)/4.5)**2));
    if(weight<.01)continue;
    g.save();g.globalAlpha=weight;glow(g,x,y,54+beat*21,'#ffb23d92');rec(g,x,y,5,7,ivory);g.restore()
   }
  }else if(q>244&&q<252){
   X.slice(0,25).forEach(([x,y],j)=>{
    g.save();g.globalAlpha=ease((q-244-j*.145)/1.1)*(1-ease((q-249)/2.6));
    glow(g,x,y,31,'#ffad4d9d');rec(g,x,y,4,6,ivory);g.restore()
   })
  }
 }
}
function etch(g,seed){
 const r=rng(seed),v=g.createRadialGradient(720,422,324,720,403,832);
 v.addColorStop(0,'#04122900');v.addColorStop(1,'#0208198c');rec(g,0,0,W,H,v);
 for(let j=0;j<16500;j++){
  let x=r()*W,y=r()*H;line(g,x,y,x+1+r()*10,y-1-r()*2,r()<.5?'#fbdb9112':'#04152318',.4+r()*.9)
 }
}
function Night(canvas,piece){
 const g=canvas.getContext('2d'),base=plate(),b=base.getContext('2d'),
   k=Number(piece.code.slice(0,2))-19,F=piece.code.endsWith('f'),notes=piece.notes;
 let focus=-1,X;
 if(k===0)stage(b,F);
 if(k===1)strings(b,F);
 if(k===2)road(b,F);
 if(k===3||k===5)X=water(b,k,F);
 if(k===4)X=stair(b,F);
 etch(b,592+k);
 // A single register can be followed without changing the physical clock.
 function draw(bar,t,playing){
  let lo=0,hi=notes.length,q=(bar-1)*piece.meter,u=sat(q/piece.end);
  while(lo<hi){let m=(lo+hi)>>1;if(notes[m][0]<=t)lo=m+1;else hi=m}
  let beat=0,lift=0;
  for(let i=lo-1;i>=0&&t-notes[i][0]<1.9;i--){
    let [on,off,p,v,c,j]=notes[i],d=t-on;
    if(focus>=0&&j!==focus)continue;
    const amount=v/64*(1-exp(-d*15))*exp(-2.3*d);
    beat+=amount;lift+=amount*sat((p-41)/43)
  }
  beat=1-exp(-beat*.63);lift=1-exp(-lift*.74);
  g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);g.drawImage(base,0,0);
  if(k===0){
   let a=.023*cos(t*.46)+.085*ease(.5+.5*sin(q*PI/6)),z=19*sin(t*.26);
   if(F){
    dancer(g,380,622,.68,-a,false,false,lift,'#2c4a54');
    dancer(g,508,622,.68,a,true,true,lift,'#97432f');
    dancer(g,928,622,.68,-a,true,false,lift,'#97432f');
    dancer(g,1056,622,.68,a,false,true,lift,'#344f54')
   }
   dancer(g,585+z,720,1.33,a,false,false,lift,'#244454');
   dancer(g,858-z,720,1.31,-a,true,true,lift,'#922c26');
   for(let x of [286,1154]){
    line(g,x,0,x,205,black,3);lantern(g,x,230,1.45+.05*beat,t)
   }
  }else if(k===1){
   const x=F?1225:260;flame(g,x,447,1.52+.28*beat,t);
   if(F)for(let j=0;j<4;j++){
    const v=ease((q-48-j*4)/6)*(1-ease((q-196-j*8)/6));
    g.save();g.globalAlpha=v;glow(g,794+98*j,556,104+beat*19,'#ffb6405e');g.restore()
   }
   let bx=F?459:972,by=518+lift*16;
   place(g,bx+37*sin(t*.77)+lift*24,by+(F?-1:1)*10*sin(t*.77),1,g=>{
    path(g,'M-297 0Q0 22 310 -1L310 -10Q0 9 -297 -10Z','#481e18',brass,1.3);
    line(g,-297,21,310,14,'#f7d798',4);
    rec(g,272,-9,54,27,black);dot(g,294,4,4,gold);rec(g,-299,-7,5,30,brass)
   },(F?-.33:.28)+.024*sin(.41*t))
  }else if(k===2){
   const f=ease(F?u:1-u),x=572-181*exp(-((f-.32)**2)/.07)+146*f;
   coach(g,x,568+174*f,(.3+f*.9)*(F?1:-1),t);
   glow(g,x-(F?1:-1)*139*(.3+f*.9),568+174*f-97*(.3+f*.9),50*(.3+f*.9),'#ffa433'+(28+floor(79*beat)).toString(16));
   for(let x of [206,1117]){
    rec(g,x-5,360,10,304,black);rec(g,x-17,625,34,37,black);
    lantern(g,x,345,1.4+.05*beat,t)
   }
  }else if(k===4){
   for(let j=0;j<6;j++){
    let x=F?121+j*84:1319-j*77,y=(F?796-444*.97:753-444*.89)+abs((F?0:W)-x)*.552-60;
    line(g,x,y,x,y+60,'#161a28',6);dot(g,x,y+42,9,brass,4);
    lantern(g,x,y,1+beat*.31*exp(-((q/4-j+6)%6)),t+j)
   }
   glow(g,X[0],346,104+40*lift,'#ffc36973');flame(g,X[0]+27,371,1+lift,t)
  }else candleWatch(g,F,t,k,beat,X,q);
  if(k===5&&F){
   // The choir releases. Keep one distant light in the town.
   const [x,y]=X[floor(X.length*.73)]||[604,492];
   rec(g,0,0,W,H,'rgba(3,11,24,'+.82*ease((q-249)/27)+')');
   glow(g,x,y,41+9*beat,'#ffad5756');rec(g,x,y,4,6,ivory)
  }
  g.restore()
 }
 return {draw,focus(i){focus=i??-1},destroy(){base.width=base.height=1},reset(){focus=-1}}
}
window.Night=Night;
})();
