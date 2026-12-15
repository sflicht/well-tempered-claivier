/* The organist's garden. Coloured impressions for the five forenoon pairs.
   Draw a single ground, a bank of near foliage, and a living water surface.
   Voice parts take turns at the jets and the birds move between the courts. */
(function () {
'use strict';
const W=1280,H=720,TAU=2*Math.PI;
const {sin,cos,PI,abs,sqrt,pow,exp,min,max,floor,atan2}=Math;
const limit=x=>max(0,min(1,x));
function die(n){return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)}
function paper(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c}
function stroke(g,col,weight=1){g.strokeStyle=col;g.lineWidth=weight;g.stroke()}
function put(g,c){g.fillStyle=c;g.fill()}
function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function edge(g,x,y,u,v,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);stroke(g,c,w)}
function poly(g,c,...a){g.beginPath();g.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)g.lineTo(a[i],a[i+1]);g.closePath();put(g,c)}
function oval(g,x,y,w,h,col,a=0){g.beginPath();g.ellipse(x,y,max(0,w),max(0,h),a,0,TAU);put(g,col)}
function wash(g,x,y,r,c){let b=g.createRadialGradient(x,y,0,x,y,r);b.addColorStop(0,c);b.addColorStop(1,'#ffdea700');oval(g,x,y,r,r,b)}
function grad(g,y,h,...steps){let a=g.createLinearGradient(0,y,0,h);steps.forEach((c,i)=>a.addColorStop(i/(steps.length-1),c));return a}
function path(g,c,fn,width=0){g.beginPath();fn(g);if(width)stroke(g,c,width);else put(g,c)}
const shade='#152c32', light='#ffe3ac', stone='#ebbf86';
/* sun x, sun y, pond, church, church size, far wall, far wall height,
   near bank, crown, rose, roof, air, sky, horizon and hills. */
const courts=[
 [767,304,500,350,.79,104,108,'#203c3c','#b6aa68','#de9b6e','#76453f','#436982','#ccab8e','#ffd898','#a88574'],
 [420,233,476,979,.54,790,86,'#1a383e','#738979','#dfa7c2','#81535a','#536387','#a29ab1','#ffcea5','#917f8d'],
 [905,204,495,691,.94,315,124,'#163c3b','#8eab76','#edcf98','#89594b','#366f83','#79aba3','#f5dead','#77918d'],
 [415,158,484,920,.69,552,120,'#15413d','#a3b465','#f2ad3f','#a95236','#39799a','#86bdc3','#ffe7ad','#769696'],
 [760,102,511,459,1.12,81,145,'#1b3937','#90a06c','#cd6655','#734636','#254e71','#6996a7','#f4d49f','#6f8480']
];
function sky(g,r,P,f){
 const [x,y,Y]=P;
 rect(g,0,0,W,Y,grad(g,0,Y,P[11],P[12],P[13]));
 for(let k=0;k<24;k++){
   let x=r()*W, y=37+r()*311,w=56+r()*240,h=18+r()*40;
   for(let j=0;j<8;j++){
     let s=r()*.63+.34, a=(r()-.5)*w,b=h*(.15+.53*r())*(1-abs(a)/w);
     for(let z=0;z<30;z++){
       let u=(r()-.5)*w*s;
       let q=y-b*sqrt(max(0,1-pow(2*u/(w*s),2)))+z*b/27;
       edge(g,x+a+u,q,x+a+u+w*s*(.05+.15*r()),q+.2,z<8?'#ffecd83b':z<18?'#f5e5cd1e':'#4456770c',.5+r()*1.8)
     }
   }
 }
 for(let j=0;j<3750;j++){
   let a=r()*W,b=r()*Y;
   edge(g,a,b,a+3+55*r(),b,r()<.6?'#173e5f14':'#fffed91d',.55)
 }
 wash(g,x,y,320,'#ffe8ada6');wash(g,x,y,103,'#fff6bdad');
 oval(g,x,y,32-f*1.7,32-f*1.7,'#fff7d5');
 for(let k=0;k<5;k++){
   let base=Y-141+29*k, a=[],col=[P[14],'#71858b','#61777a','#496862','#315654'][k];
   g.globalAlpha=.58+.09*k;
   for(let u=-4;u<W+6;u+=2){
     let v=base+31*cos(u*.006+k*3+f)+13*sin(u*.024+k+f*.8)+6*cos(u*.035+k*2)+2*sin(u*.078+f)+2*r();
     a.push(u,v);
     let h=(2+k*3)*r();edge(g,u,v,u-1,v-h,col,1+r());
     if(k>1&&r()>.85)oval(g,u,v-3,4+r()*4,h,col)
   }
   poly(g,col,...a,W+8,Y+5,-5,Y+5);
   for(let j=0;j<820;j++){
     let i=2*floor(r()*a.length/2),u=a[i],v=a[i+1]+4+40*r();
     edge(g,u,v,u+4+22*r(),v-.8,'#f3e0b52b',.5+r())
   }
 }
 g.globalAlpha=1;
}
function mould(g,x,y,w,b=5){
 rect(g,x-2,y,w+4,b,shade);rect(g,x-4,y-1,w+8,b*.46,light);
 edge(g,x,y+b*.36,x+w,y+b*.36,'#b98351',.9)
}
function arch(g,x,y,w,h,c){
 g.beginPath();g.moveTo(x,y+h);g.lineTo(x,y+w/2);g.arc(x+w/2,y+w/2,w/2,PI,TAU);g.lineTo(x+w,y+h);put(g,c)
}
function cross(g,x,y){
 edge(g,x,y,x,y-27,shade,1.8);edge(g,x-8,y-20,x+8,y-20,shade,1.8);
 oval(g,x,y-5,4,4,'#c39a54');oval(g,x+1,y-6,1.8,1.7,light)
}
function church(g,r,x,y,s,domed,P){
 g.save();g.translate(x,y);g.scale(s,s);
 const wall=grad(g,-250,0,'#d09163','#945f51','#564a45');
 rect(g,-90,-136,203,142,wall);
 poly(g,'#5f4141',-108,-132, -65,-210, 77,-210,125,-132);
 poly(g,P[10],-110,-132,-68,-209,15,-210,69,-132);
 for(let i=0;i<18;i++)edge(g,-67-i*2.2,-208+4.2*i,74+2.6*i,-208+4.2*i,'#edb87b6b',.86);
 mould(g,-93,-138,210,8);
 for(let j=-3;j<4;j++){
   let x=j*28+11;arch(g,x-7,-121,14,38,'#3a3d3b');edge(g,x-1,-120,x-1,-82,light,.65);
   edge(g,x-7,-103,x+7,-103,light,.7)
 }
 if(domed){
   rect(g,-66,-252,136,62,wall);mould(g,-68,-248,135);
   for(let j=-2;j<=2;j++){let x=j*26;arch(g,x-6,-235,12,35,'#363737');edge(g,x-9,-232,x-9,-205,light,2)}
   const c=g.createLinearGradient(-73,0,73,0);
   ['#273e47','#3c6367','#75978a','#bdbea4','#42615d'].forEach((x,i)=>c.addColorStop(i/4,x));
   function rib(k){
     g.bezierCurveTo(76*k,-314,39*k,-316,15*k,-347)
   }
   path(g,c,b=>{b.moveTo(-75,-248);rib(-1);b.lineTo(15,-347);b.bezierCurveTo(39,-316,76,-314,75,-248)});
   for(let j=-5;j<6;j++){let k=sin(PI*j/10);path(g,'#172f36ad',b=>{b.moveTo(75*k,-248);rib(k)},1.7)}
   rect(g,-12,-374,25,29,shade);rect(g,-3,-371,8,19,light);mould(g,-15,-348,30);
   oval(g,0,-373,16,11,'#27434b');cross(g,0,-384);
 }else{
   rect(g,-35,-283,80,200,wall);rect(g,16,-283,29,196,'#f2c28a');
   for(let a of [-283,-270,-209,-202])mould(g,-37,a,84);
   for(let j=0;j<3;j++){
     let u=-30+j*18;arch(g,u,-261,12,45,'#27343a');
     for(let k=0;k<7;k++)edge(g,u,-229+k*2,u+12,-229+k*2,'#8a7264',1)
   }
   oval(g,-10,-176,20,20,light);oval(g,-10,-176,18,18,shade);
   for(let i=0;i<12;i++)oval(g,-10+15*sin(i*PI/6),-176-15*cos(i*PI/6),1,1,light);
   edge(g,-10,-176,-10,-189,light,1.5);edge(g,-10,-176,-15,-167,light,1.5);
   poly(g,'#234049',-46,-282,-17,-324,-10,-349,6,-458,20,-349,28,-324,55,-282);
   poly(g,'#80a197',6,-458,19,-352,49,-283,12,-283);cross(g,6,-453)
 }
 for(let j=0;j<900;j++){let u=r()*70-35,v=-200+r()*165;edge(g,u,v,u+8*r(),v,'#221f252f',.8)}
 g.restore()
}
function cloister(g,r,x,b,h,P,n){
 let w=h*.54,all=w*n,t=b-h;
 rect(g,x,t,all,h+2,grad(g,t,b,'#f3cf95','#b79165','#916e53'));
 poly(g,P[10],x-15,t,x+8,t-h*.24,x+all-8,t-h*.24,x+all+13,t);
 for(let j=0;j<9;j++)edge(g,x+6-j*2.1,t-h*.23+j*h*.026,x+all-6+j*2,t-h*.23+j*h*.026,'#ffd78969',.86);
 for(let i=0;i<n;i++){
   let u=x+w*i;
   arch(g,u+.073*w,t+24,w*.86,h-24,'#714f42');
   arch(g,u+.11*w,t+26,w*.78,h-26,grad(g,t+25,b,'#322a2d','#514034','#927249'));
   arch(g,u+.26*w,t+60,w*.42,h-60,'#283634');
   rect(g,u-6,t+45,7,h-45,'#927151');
   rect(g,u,t+44,5,h-44,'#f6d9a3');
   for(let j=0;j<18;j++){
     let a=PI+j*PI/17,y=t+24+w*.43;
     edge(g,u+w*(.5+.43*cos(a)),y+.43*w*sin(a),u+w*(.5+.51*cos(a)),y+.51*w*sin(a),'#65534596',.7)
   }
   mould(g,u-7,t+43,14,4);mould(g,u-9,b-11,16);
   rect(g,u+8,t+7,w-16,6,'#885f45');
   for(let j=0;j<7;j++)edge(g,u+12+(w-24)*j/6,t+7,u+12+(w-24)*j/6,t+14,light,1.7)
 }
 mould(g,x-4,t,all+8,5);mould(g,x-4,t+15,all+8,3);
 for(let i=0;i<770;i++){
   let u=x+all*r(),v=t+r()*h;
   edge(g,u,v,u+1+r()*6,v-.4,'#170e201d',.76)
 }
}
function cypress(g,r,x,y,h,P){
 let w=h*(.043+r()*.03);
 rect(g,x-1,y-h*.22,2,h*.22,shade);
 g.beginPath();g.moveTo(x,y-h);
 g.bezierCurveTo(x-w*2,y-h*.37,x-w,y-h*.09,x,y-h*.09);
 g.bezierCurveTo(x+w,y-h*.09,x+w*1.6,y-h*.64,x,y-h);put(g,'#254541');
 for(let i=0;i<190;i++){
  let t=r(),u=sin(PI*pow(t,.75)),v=r()*2-1,b=x+w*u*v;
  edge(g,b,y-h*(.11+.87*t),b+r()*3-1.5,y-h*(.11+.87*t)-r()*9,v>.26?P[8]+'84':'#10282899',.9+r()*1.4)
 }
}
function leaf(g,x,y,s,a,col,rib){
 g.save();g.translate(x,y);g.rotate(a);g.scale(s,s);
 path(g,col,b=>{b.moveTo(0,0);b.quadraticCurveTo(.28,-.42,1,0);b.quadraticCurveTo(.42,.45,0,0)});
 if(rib)edge(g,0,0,.91,0,rib,.037);
 g.restore()
}
function blossom(g,x,y,s,P,r){
 for(let i=0;i<7;i++){
   let a=i*2.4,b=(7-i)*s*.065;
   oval(g,x+cos(a)*b,y+sin(a)*b,s*.34,s*.27,[P[9],P[9],'#f7cdc1',P[9],'#ffe6af','#9b5845',P[9]][i],a)
 }
 oval(g,x+.1*s,y-.1*s,s*.14,s*.11,'#ffe2a1');
}
function bough(g,r,x,y,d,l,P,back=false,willow=false){
 let tips=[];
 function stem(u,v,a,len,k){
   let b=a+(.5-r())*.42,p=u+cos(b)*len,q=v+sin(b)*len,w=(1+k*k)*len*.009;
   edge(g,u,v,p,q,P[7],w+.7);
   if(k>1)edge(g,u,v-w*.33,p,q-w*.33,'#9c936365',w*.12);
   if(k>0){
     stem(p,q,b+(r()-.5)*.57,len*.79,k-1);
     stem(u+(p-u)*.68,v+(q-v)*.68,b+(.27+r()*.8)*(r()<.5?1:-1),len*.66,k-1);
     if(r()<.6)stem(p,q,b-.26-r()*.53,len*.72,k-1);
   }else tips.push([p,q,b])
 }
 stem(x,y,d,l,5);
 for(let [u,v,a] of tips){
   if(willow&&r()<.74){
     let d=40+r()*144;
     for(let j=0;j<d;j+=5){
       let m=sin(j/42+u)*8;
       leaf(g,u+m,v+j,8+12*r(),PI/2+.43*(j%2?1:-1),['#365746','#54704e','#4c725c',P[8]][floor(4*r())])
     }
   }
   let dim=back?7:15;
   for(let i=0;i<(back?18:29);i++){
     let t=tauRand(r),b=r()*dim*1.9,j=u+cos(t)*b,z=v+sin(t)*b;
     let c=i<10?P[7]:i%7===0?P[8]:i%3===0?'#315241':'#436148';
     leaf(g,j,z,dim*(.37+r()),t+.4,c,!back&&i>10?'#f7ce8169':null);
   }
   if(!back&&!willow&&r()<.17)blossom(g,u,v,4+r()*9,P,r)
 }
}
const tauRand=r=>r()*TAU;
// Print the hills only once. The water is seen through a rippled surface,
// so it borrows the copperplate's lines at a slightly varying depth.
function reflection(c,P){
 const [sun,,Y]=P,w=c.width,h=c.height,l=w/W,d=Math.floor(Y*l),out=paper(w,h),g=out.getContext('2d');
 const page=c.getContext('2d').getImageData(0,0,w,h),a=page.data,b=g.createImageData(w,h-d);
 for(let i=0;i<h-d;i++){
   let r=i/(h-d),a1=i/l,dx=(6+24*r)*(.28*sin(a1*.72)+.39*cos(a1*.23)+.17*sin(a1*1.9)),t=i*w;
   for(let x=0;x<w;x++){
     let z=x/l,u=z*.033+a1*.85;
     let j=z+dx+(2+12*r)*sin(a1*.43+z*.047),v=a1*1.18+(1+9*r)*(sin(u)+.48*sin(u*.31+a1*1.7));
     let k=(Math.min(d-2,d-1-floor(l*v))*w+max(0,min(w-1,floor(l*j))))*4,o=(t+x)*4;
     let g=.82-.29*r,s=max(0,1-abs(z-sun+dx*2)/(56+r*116)),p=s*s*(.54+.38*cos(a1*2.12));
     b.data[o]=a[k]*g+68*(1-g)+131*p;
     b.data[o+1]=a[k+1]*g+104*(1-g)+98*p;
     b.data[o+2]=a[k+2]*g+103*(1-g)+49*p;
     b.data[o+3]=255
   }
 }
 g.putImageData(page,0,0);
 g.putImageData(b,0,d);c.width=c.height=1;return out
}
function ground(f,P,w){
 let c=paper(w,w*9/16),g=c.getContext('2d'),r=die(23001+f*7891);
 let [sx,sy,Y,tx,s,wall,h]=P;g.scale(w/W,w/W);
 sky(g,r,P,f);
 for(let i=0;i<27;i++){
   let x=W*r(),y=Y-36,w=15+r()*75,h=30+r()*36;
   rect(g,x,y-h,w,h,'#a58d6e');poly(g,'#735651',x-3,y-h,x+12,y-h-15,x+w-12,y-h-15,x+w+3,y-h);
   for(let u=4;u<w-5;u+=10)rect(g,x+u,y-h+6,3,6,'#483f35')
 }
 church(g,r,tx,Y-(f===0?62:34),s,f===2||f===4,P);
 for(let i=0;i<15;i++){
   let x=r()*W;
   if(abs(x-sx)>120&&abs(x-tx)>98)cypress(g,r,x,Y-42,94+r()*181,P)
 }
 cloister(g,r,wall,Y-43,h,P,f===1?10:f===3?8:9);
 if(f!==1)cloister(g,r,wall>300?-210:900,Y-34,max(h*.62,77),P,15);
 for(let i=0;i<26;i++){
   let x=50+i*47;
   if(abs(x-tx)>97&&abs(x-sx)>152&&r()<.42)cypress(g,r,x,Y-19,88+r()*107,P)
 }
 rect(g,0,Y-56,W,58,grad(g,Y-56,Y,'#547053','#203f38','#8f934d'));
 for(let i=0;i<7100;i++){
   let a=W*r(),z=Y-56+r()*49,b=1+r()*5;
   edge(g,a,z,a+b,z-r()*6,[P[8]+'a8','#224438','#88a165','#294535','#d9c479'][floor(5*r())],r()+.44);
   if(i%28===0)blossom(g,a,z,1.4+r()*2.3,P,r)
 }
 for(let j=0;j<2;j++){
   let x=j?W+45:-24;
   bough(g,r,x,Y-35,j?-2.06:-1,95,P,true,f===1)
 }
 rect(g,0,Y-12,W,14,'#695a45');mould(g,0,Y-16,W,6);
 for(let i=0;i<130;i++){
   let a=W*r();edge(g,a,Y-14+r()*5,a+24*r(),Y-13,'#fdd49360',.9)
 }
 for(let j=0;j<15000;j++){
   let x=r()*W,y=r()*Y;
   edge(g,x,y,x+r()*3,y+.8,r()>.5?'#f8e2aa2a':'#161b2819',.76)
 }
 return reflection(c,P)
}
function waterline(g,r,Y,P){
 const edgeShade='#112b28';
 for(let side=0;side<2;side++){
   g.save();if(side){g.translate(W,0);g.scale(-1,1)}
   let reach=side?370:470;
   poly(g,edgeShade,0,Y+120,reach*.36,Y+171,reach*.7,H-16,reach,H,0,H);
   for(let i=0;i<430;i++){
     let x=r()*reach,v=.8*(1-x/reach),y=H+9-159*pow(v,1.8)+r()*44,h=(15+119*pow(v,1.9))*r();
     edge(g,x,y,x+r()*35-15,y-h,edgeShade,1+.8*r());
     leaf(g,x,y-h*.4,14+h*.7,r()*1.2-2.24,i%3===0?'#42634b':i%11===0?P[8]:edgeShade,'#d2b87984');
     if(i%17===1)blossom(g,x,y-h,4+10*r(),P,r)
   }
   g.restore();
 }
}
function pad(g,x,y,s,P,r){
 oval(g,x,y+1,2.1*s,s*.56,'#132e2dba');oval(g,x,y,2*s,s*.48,'#577043');
 oval(g,x+s*.5,y-.4,s,.31*s,P[8]);edge(g,x,y,x+s*2,y+1,'#203830',.7)
 if(r()<.18)for(let i=-3;i<=3;i++){
   let w=1-abs(i)/5;
   oval(g,x+i*s*.27,y-s*(.15+w*.3),s*.24,s*w*.68,'#f8dbad',i*.42)
 }
}
function near(f,P,w){
 let c=paper(w,w*9/16),g=c.getContext('2d'),r=die(7608+f*738);
 let Y=P[2];g.scale(w/W,w/W);
 let left=f!==1&&f!==3;
 g.save();
 if(left){g.translate(W,0);g.scale(-1,1)}
 // A piece of the adjacent arcade. It shelters one side of the pool.
 let a=f===2?81:126,b=a+438;
 path(g,'#1f2c2b',k=>{
   k.moveTo(0,0);k.lineTo(b,0);k.bezierCurveTo(b-340,7,a,138,a,352);k.lineTo(a,Y+68);k.lineTo(0,Y+135)
 });
 for(let j=0;j<26;j++){
   path(g,j%5===0?'#c7906180':j%2?'#735d4894':'#442f2688',k=>{
     k.moveTo(b-j*2,-1-j*2);k.bezierCurveTo(b-337-j*2,7-j*2,a-j*2,138-j*2,a-j*2,352)
   },1+r())
 }
 for(let j=0;j<7;j++){
   let p=j/7;
   edge(g,a+385*p*p,287-501*p+210*p*p,a-49+355*p*p,287-536*p+210*p*p,'#0f1919c6',2);
 }
 rect(g,0,266,a,342,'#2a302c');
 for(let j=0;j<100;j++){
   let x=r()*a-12,t=260+r()*370;
   edge(g,x,t,x,t+r()*78,'#1d1e1d66',r()*4)
 }
 for(let j=0;j<6;j++){
   let x=a-j*23;
   edge(g,x,304,x,Y+78,j<2?'#a17a53':'#615443',4);
   edge(g,x-5,304,x-5,Y+76,'#1b2625',6)
 }
 for(let j of [247,261,281,297,Y+23,Y+38]){let w=a+8+9*cos(j);rect(g,0,j,w,14,'#162321');edge(g,0,j,w,j,'#665947',2)}
 bough(g,r,-9,-72,1.02,109,P,false,f===1);
 if(f===1||f===2||f===4)bough(g,r,61,68,-.065,123,P,false,f===1);
 else bough(g,r,27,-9,.15,114,P);
 bough(g,r,W+60,-88,2.24,85,P,false,f===1);
 if(f===1||f===3)bough(g,r,W+47,25,2.55,69,P,false,f===1);
 g.restore();
 for(let i=0;i<28;i++){
   let x=(i%2?1:-1)*(220+310*r())+640,y=Y+38+r()*(H-Y-32);
   pad(g,x,y,5+r()*15,P,r)
 }
 waterline(g,r,Y,P);
 return c
}
// The fountain stands on an island. Every moulding is turned about
// the same vertical. Slight asymmetry in the worn rim catches the sun.
function font(g,x,y,k,f){
 g.save();g.translate(x,y);g.scale(k,k);
 function bowl(w,h,v,brass){
   let top=brass?'#a98551':'#d2a477';
   let wash=g.createLinearGradient(-w,0,w,0);
   [shade,'#355149','#87724c',top,light,'#b98854'].forEach((c,i)=>wash.addColorStop(i/5,c));
   path(g,wash,a=>{a.moveTo(-w,v);a.bezierCurveTo(-w*.85,v+h*.9,-w*.15,v+h,-w*.11,v+h);a.lineTo(w*.11,v+h);a.bezierCurveTo(w*.15,v+h,w*.85,v+h*.9,w,v)});
   for(let j=-7;j<=7;j++){
     let t=j/8;
     path(g,'#37312585',a=>{a.moveTo(w*t,v);a.quadraticCurveTo(w*t*.76,v+.68*h,w*t*.13,v+h)},1.1);
   }
   oval(g,0,v,w*1.04,w*.095,'#5a4d37');
   oval(g,0,v-2,w*1.04,w*.089,light);
   oval(g,0,v-2,w*.963,w*.066,'#4d6259')
 }
 function stem(b,y,w){
   let p=g.createLinearGradient(-w,0,w,0);p.addColorStop(0,shade);p.addColorStop(.55,'#79714d');p.addColorStop(1,light);
   rect(g,-w,y,2*w,b-y,p);oval(g,0,b,1.6*w,.45*w,p);oval(g,0,y,1.3*w,.5*w,p)
 }
 oval(g,0,6,106,9,shade);
 stem(1,-47,27);bowl(109,37,-58,false);
 stem(-61,-123,12);oval(g,0,-94,21,24,'#596143');oval(g,6,-100,11,17,'#bcb47c');
 bowl(64,33,-143,true);
 if(f===4){
   stem(-144,-194,7);bowl(31,21,-201,true);
   oval(g,0,-204,10,10,'#927642');oval(g,3,-206,5,6,light)
 }else{
   stem(-143,-164,8);oval(g,0,-166,11,10,'#8b6947');oval(g,4,-169,5,6,light)
 }
 g.restore()
}
function swan(g,x,y,s,turn,h,t){
 g.save();g.translate(x,y);g.scale(s*turn,s);
 const ivory='#fff5ce',tan='#dfc693';
 oval(g,-5,5,36,4,'#193236b9');
 path(g,tan,b=>{b.moveTo(-42,-13);b.bezierCurveTo(-23,-10,-16,-22,7,-15);b.bezierCurveTo(27,-12,23,7,5,5);b.bezierCurveTo(-30,6,-28,-3,-42,-13)});
 path(g,ivory,b=>{b.moveTo(-39,-18);b.bezierCurveTo(-28,-13,-3,-27,4,-9);b.quadraticCurveTo(-8,3,-39,-18)});
 let d=7*h+sin(t*.8);
 path(g,ivory,b=>{b.moveTo(6,0);b.bezierCurveTo(28,0,6,-22,11,-33+d);b.bezierCurveTo(14,-46+d,30,-42+d,29,-33+d);b.lineTo(24,-32+d);b.bezierCurveTo(19,-41+d,11,-35+d,18,-24+d);b.bezierCurveTo(32,-2,17,3,6,3)});
 oval(g,25,-36+d,5,4,ivory);oval(g,26,-36+d,1.15,1,shade);
 poly(g,'#d87c35',29,-35+d,37,-29+d,28,-32+d);
 for(let i=0;i<6;i++)edge(g,-32+3*i,-14+i*1.3,-17+2*i,-10+i*1.3,'#b09e7877',.71)
 g.restore()
}
function swift(g,x,y,size,a,t,colour){
 g.save();g.translate(x,y);g.rotate(a);g.scale(size,size);
 let v=.29+.67*sin(12*t+sin(t*2.3))*(.52+.47*cos(t*2));
 for(let i of [1,-1]){
   let w=i+v;
   path(g,colour,b=>{b.moveTo(.35,0);b.bezierCurveTo(.26,-.5*w,-.41,-.97*w,-.9,-1.03*w);b.quadraticCurveTo(-.24,-.6*w,-.2,.04)})
 }
 poly(g,colour,.74,0,.32,-.17,-.37,-.1,-1.1,-.3,-.76,0,-1.1,.28,-.35,.1,.36,.14);g.restore()
}
const K={'07p':0,'07f':0,'08p':1,'08f':1,eight:1,'10p':2,'10f':2,'11p':3,'11f':3,'12p':4,'12f':4};
window.Day=function(canvas,piece){
 const f=K[piece.code],P=courts[f],Y=P[2],sx=P[0],r=die(517+f);
 const g=canvas.getContext('2d'),w=canvas.width>940?1536:1024;
 const land=ground(f,P,w),veil=near(f,P,w);
 const ripples=Array.from({length:345},()=>[r()*W,r(),r(),tauRand(r)]);
 const solo=piece.code.endsWith('p'),rest=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 const places=[[[844,Y+65,.74]],[],[[370,Y+62,.52],[958,Y+62,.52]],[[680,Y+86,.86]],[[832,Y+53,.91]]][f];
 const lines=piece.voices.map((v,i)=>piece.notes.filter(n=>n[5]===i).sort((a,b)=>a[0]-b[0]));
 const bounds=lines.map(line=>[min(...line.map(n=>n[2])),max(...line.map(n=>n[2]))]);
 let focus=-1,pond=[],last=null;
 function current(i,t){
   let line=lines[i],l=0,h=line.length;
   while(l<h){let m=(l+h)>>1;if(t<line[m][0])h=m;else l=m+1}
   if(!l)return [0,.5,10];
   let n=line[l-1],lo=bounds[i][0],range=max(1,bounds[i][1]-lo);
   let dt=t-n[0],p=.5;
   for(let j=0;j<min(l,3);j++){
     let k=l-1-j,a=line[k];
     p+=((a[2]-lo)/range-.5)*[.46,.31,.23][j]*limit((t-a[0])*4+.03)
   }
   let lift=exp(-max(0,t-n[1])*1.55)*(1-(l>1?1-exp(-max(0,n[0]-line[l-2][1])*1.55):1)*exp(-dt*12));
   return [lift*(.63+.15*dt*24*exp(-dt*9)+.22*limit((n[3]-27)/55)),.5+(p-.5)*lift,dt]
 }
 function draw(bar,time,playing){
   if(last&&time<last[1]-.05)pond=[];
   last=[bar,time,playing];
   let t=rest?0:time;
   let vals=lines.map((_,i)=>current(i,time));
   g.save();g.scale(canvas.width/W,canvas.height/H);
   g.drawImage(land,0,0,W,H);
   for(let j=0;j<18;j++){
     let y=Y+7+j*10,b=sin(j*5.3+t*.56),x=sx+13*b+5*sin(j*43);
     edge(g,x-14,y,x+16+b*21,y,'#ffe6aa69',.45+b*.32)
   }
   for(let [x,a,z,b] of ripples){
     let y=Y+2+a*a*(H-Y-2),c=sin(t*.9+b),u=x+8*a*c;
     g.globalAlpha=.15+.29*z;
     edge(g,u,y,u+(9+26*z)*(1+.32*c),y,abs(x-sx)<80+87*a?'#ffe7ab':'#badad1',z*.97+.51)
   }g.globalAlpha=1;
   function wake(x,y,size,b,strength){
     for(let j=0;j<4;j++){
       let c=(t*.35+j*.25+b)%1;
       g.beginPath();g.ellipse(x,y,size*(c+.09),size*(.122*c+.02),0,.02,TAU-.1);
       g.globalAlpha=.51*(1-c)*strength;stroke(g,'#ffefd2',1.2)
     }g.globalAlpha=1
   }
   // A white pair on the reedy pond, or a single bird in the next court.
   if(f!==3){
     for(let i=0;i<(f===1?2:1);i++){
       // The two swans in VIII pass each other exactly at the listening cue.
       let length=piece.clock[piece.clock.length-1],phase=rest?.33:limit(t/length),sg=(solo?1:-1)*(i?-1:1);
       let cue=piece.clock[Math.round(2*piece.cue)]/length||.62;
       let u=f===1?612+sg*(phase-cue)*440:[477,0,648,0,476][f]+sg*(phase-.5)*(f===2?245:306);
       let a=t*.056+f*.96+i*2.45,v=Y+105+i*52+7*cos(a),s=(.71+i*.18+.06*sin(a));
       let val=vals[i%vals.length];wake(u-17*sg,v+6,59,a+10,1);
       swan(g,u,v+sin(t*2.15)*1.3,s,sg,1-val[0],t)
     }
   }
   for(let [x,y,k] of places){
     oval(g,x,y+8,99*k,8*k,'#192f2bd4');font(g,x,y,k,f);wake(x,y+9,132*k,0,1)
   }
   for(let i=0;i<lines.length;i++){
     let [lift,p]=vals[i],chosen=focus<0||focus===i;
     if(f!==1){
       // The high line in X belongs to both galleries at once.
       let duet=f===2&&i===0;
       for(let side=0;side<=(duet?1:0);side++){
       let [x,y,k]=places[duet?side:i%places.length],direction=i%2===0?-1:1;
       let spread=(1+floor(i/2)*.64),j=direction*(46+78*spread)*k;
       let v=y-(f===4?209:171)*k,hi=k*(34+34*spread+41*p+lift*14);
       if(f===2){j=(duet?(side?-1:1)*222:direction*136)*k;hi+=(duet?92:16)*k}
       if(i===4)j=0;
       let drops=(.26+.42*lift)*(chosen?1:.23);
       if(rest)hi=71*k;
       for(let z=0;z<3;z++){
         g.globalAlpha=drops/(1+.6*z);
         g.setLineDash(z?[1.4+z,2.7+z*2]:[]);
         g.lineDashOffset=-t*(z===1?44:71)-i*12;
         path(g,z?'#fff7d8':'#c8eff2',b=>{b.moveTo(x,v);b.quadraticCurveTo(x+j*.5,v-hi*2,x+j+z*3,y+4)},z===1?2.6:1.1)
       }
       g.setLineDash([]);g.globalAlpha=1;
       wake(x+j,y+4,47,.15*i,drops+.26)
       }
     }
     let a=t*(f===3?.19:.094)+i*1.34+(solo?0:.67)+f;
     let x=636+(326-i*22)*sin(a),y=114+39*i-66*(p-.5)+cos(2*a)*36+30*cos(a);
     let dir=atan2(-72*sin(2*a)-30*sin(a),(326-i*22)*cos(a));
     g.globalAlpha=(chosen?1:.19)*(.23+.77*lift);
     if(!rest||lift>.02)swift(g,x,y,(focus===i?16:11)+5*cos(a),dir,t+i,focus===i?'#fff5bb':'#162d3b');
     g.globalAlpha=1;
     if(f===1)wake(396+i*142,Y+31+22*i,34+43*p,.16*i,chosen?lift:.15)
   }
   for(let p of pond){
     let a=max(0,time-p.t);if(a<4)wake(p.x,p.y,60+a*24,.37,1-a*.25)
   }
   g.drawImage(veil,0,0,W,H);g.restore()
 }
 function touch(ev){
   if(!last||rest)return;
   const b=canvas.getBoundingClientRect(),x=(ev.clientX-b.left)*W/b.width,y=(ev.clientY-b.top)*H/b.height;
   if(y<=Y)return;
   pond=pond.slice(-2);pond.push({t:last[1],x,y});draw(...last)
 }
 canvas.addEventListener?.('pointerdown',touch,{passive:true});
 return {draw,focus(i){focus=i??-1;if(last&&!last[2])draw(...last)},reset(){pond=[]},destroy(){canvas.removeEventListener?.('pointerdown',touch);land.width=veil.width=1;land.height=veil.height=1}}
};
})();
