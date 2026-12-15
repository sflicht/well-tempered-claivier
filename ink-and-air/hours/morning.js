/* The first watch. Six pairs of impressions from the same copper plates.
   The movement of each machine follows written time. The town listens to
   played time. All marks are drawn here, including the burr on the plate. */
(function(){
'use strict';
const {PI,cos,sin,sqrt,floor,exp,min,max,abs,pow}=Math,T=2*PI,W=1440,H=810,B=45;
function rand(s){return ()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296)}
const sat=x=>max(0,min(x,1)),smooth=x=>sat(x)*sat(x)*(3-2*sat(x));
function dye(a,b,v){
 let m='#'; for(let k=1;k<7;k+=2)m+=Math.round(parseInt(a.slice(k,k+2),16)*(1-v)+parseInt(b.slice(k,k+2),16)*v).toString(16).padStart(2,'0');return m
}
const flat=(g,x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
function stroke(g,x,y,u,v,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
function oval(g,x,y,w,h,c,a=0){g.beginPath();g.ellipse(x,y,w,h,a,0,T);g.fillStyle=c;g.fill()}
function polygon(g,c,...v){g.beginPath();g.moveTo(v[0],v[1]);for(let i=2;i<v.length;i+=2)g.lineTo(v[i],v[i+1]);g.closePath();g.fillStyle=c;g.fill()}
function curve(g,c,w,x,y,...pts){g.beginPath();g.moveTo(x,y);for(let i=0;i<pts.length;i+=4)g.quadraticCurveTo(...pts.slice(i,i+4));g.lineWidth=w;g.strokeStyle=c;g.stroke()}
function ring(g,x,y,r,c,k){g.beginPath();g.arc(x,y,r,0,T);g.strokeStyle=c;g.lineWidth=k;g.stroke()}
function stain(g,x,y,r,c,f=0){let h=g.createRadialGradient(x,y,f*r,x,y,r);h.addColorStop(0,c);h.addColorStop(1,c.slice(0,7)+'00');oval(g,x,y,r,r,h)}
function band(g,y,h,...cols){let d=g.createLinearGradient(0,y,0,h);for(let [v,c] of cols)d.addColorStop(v,c);return d}
function plate(scale){let c=document.createElement('canvas');c.width=Math.ceil((W+B*2)*scale);c.height=Math.ceil((H+B*2)*scale);let g=c.getContext('2d');g.scale(scale,scale);g.translate(B,B);return [c,g]}
const stages=[
 // zenith, sky near hill, ink, hill, brick, brass, light
 ['#101c37','#de8773','#091729','#56546a','#8b635f','#bf8860','#ffcd87'],
 ['#172940','#da9672','#101e2c','#605f71','#996755','#c88e65','#ffd68e'],
 ['#24384d','#f9b584','#12202b','#777178','#ab7664','#ce9163','#ffe1a3'],
 ['#344f5c','#ffc98b','#11212e','#79767a','#c18365','#cca471','#ffe3a0'],
 ['#437084','#ffd791','#0e2532','#827f78','#c67d51','#dd9f55','#fff5bf'],
 ['#527e91','#fee4a9','#132838','#86877d','#be805e','#d7ab70','#fffbd4'],
 ['#6296a3','#fff0bc','#1d2f36','#949185','#ba8658','#e5b268','#ffffd1']];
window.Morning=function(canvas,piece){
 const f=piece.code.endsWith('f'),n=+piece.code.slice(0,2),seed=3919+n*1061+Number(f),g=canvas.getContext('2d'),
   [top,sky,ink,hill,tile,brass,sun]=stages[n-1].map((c,j)=>dye(c,stages[n][j],f?.74:.12)),
   gold='#ffc775',bright='#fff6cf',dark=dye(ink,'#020509',.46),slate=dye(ink,hill,.35),
   side=[0,1,-1,-1,1,-1,1][n],x0=[0,924,490,528,852,640,969][n]+(f?side*91:0),
   y0=[0,465,472,440,394,343,307][n]-(f?22:0),lamp=[],chimney=[],parts=piece.voices.length,
   score=piece.notes;
 let plates=[],scale=0,voice=-1,mx=0,my=0,time=0,lastBar=1,run=false,disposed=false;
 function leaf(g,x,y,s,a,c){oval(g,x+.5*s*sin(a),y-.5*s*cos(a),s*.118,s*.51,c,a)}
 function wood(g,x,y,h,k,angle,col,willow=false){
   let r=rand(k),ck=dye(col,hill,.13);
   function branch(x,y,d,a,l,w){
     let b=a+.3*(r()-.5),u=x+sin(b)*d,v=y-cos(b)*d;
     curve(g,col,max(.7,w),x,y,x+sin(a)*d*.54,y-cos(a)*d*.54,u,v);
     if(l>0){
       branch(u,v,d*(.65+r()*.25),b+r()*.44-.22,l-1,w*.73);
       let q=r()<.5?1:-1;
       branch(x*.18+u*.82,y*.18+v*.82,d*(.55+r()*.35),b+q*(.32+r()*.66),l-1,w*.56);
       if(r()<.61)branch(u,v,d*(.55+r()*.27),b-q*(.4+r()*.71),l-1,w*.5);
     }else{
       if(willow){
         let t=h*(.17+r()*.46);curve(g,col,.85,u,v,u-13,v+t*.45,u-1,v+t);
         for(let i=0;i<25;i++){let k=r();leaf(g,u-22*k*(1-k)+4*r(),v+t*k,h*.04*r()+3,PI+.4-r()*.8,r()>.4?col:ck)}
       }else{
         for(let j=0;j<(h>135?6:4);j++){
           let aa=b+2.42*r()-1.21,ds=h*r()*.074;leaf(g,u+ds*sin(aa),v-ds*cos(aa),h*(.015+r()*.058)+1,aa,r()>.32?col:ck)
         }
       }
     }
   }
   g.save();g.lineCap='round';branch(x,y,.285*h,angle,h>135?(willow?5:6):3,h*.042);g.restore()
 }
 function skyPlate(g){
   let r=rand(seed),horizon=dye(sky,sun,.52);
   flat(g,-B,-B,W+2*B,H+2*B,band(g,-20,570,[0,top],[.34,dye(top,hill,.52)],[.64,sky],[.83,horizon],[1,hill]));
   stain(g,x0,y0,564,sun+'5c');stain(g,x0,y0,335,sun+'97');stain(g,x0,y0,111,sun+'9a');
   if(n<3){
     for(let i=0;i<240/n;i++){
       let x=r()*1530-45,y=r()*310-33,e=(1-sat(y/277))*(n===1?1:.45);
       g.globalAlpha=e*(.55+r()*.45);oval(g,x,y,r()+.3,.85,bright);
       if(i%16===0){stroke(g,x-2.5,y,x+2.5,y,bright,.72);stroke(g,x,y-3,x,y+3,bright,.72)}
     }
     g.globalAlpha=1;
     // A waning moon, its dark limb just visible.
     let x=n===1?(f?1080:985):422,y=n===1?141:191;
     stain(g,x,y,108,bright+'22');g.fillStyle=bright;g.beginPath();g.arc(x,y,23,.85,PI+1.12);
     g.bezierCurveTo(x-20,y+4,x-10,y+19,x+23*cos(.85),y+23*sin(.85));g.fill();
   }else{
     stain(g,x0,y0,160,bright+'6f');oval(g,x0,y0,32,32,'#fffee2');
   }
   for(let i=0;i<64;i++){
     let u=r()*W,v=29+366*sqrt(r()),w=40+r()*284,d=3+pow(r(),2)*37;
     if(abs(u-x0)<190&&v<y0+10)d*=.29;
     let light=dye(tile,bright,.3+.58*sat(v/415));
     g.globalAlpha=.13+r()*.33;
     let h=band(g,v-d,v+2,[0,dye(hill,top,.19)],[.7,dye(hill,tile,.32)],[1,light]);
     let pts=[];
     for(let j=-1;j<=1;j+=.04){
       let y=v-d*(1-j*j)*(.48+.12*r()+.31*sin(i+5*j)+.11*cos(i+17*j))+.02*w*j;
       pts.push(u+j*w,y)
     }
     polygon(g,h,...pts);
     for(let k=0;k<24;k++){
       let x=u+(r()-.54)*2*w,y=v+(x-u)*.02-1+3*r(),z=r()*w*.43;
       stroke(g,x,y,x+z,y+z*.02,k%3===1?light:sky,r()*.94+.29)
     }
   }
   g.globalAlpha=1;
   for(let j=0;j<4;j++){
     let col=dye(hill,ink,j*.15),pts=[],off=n*4.63+j*1.96;
     for(let x=-B;x<=W+B;x+=2){
       let y=442+j*29-80*pow((x-x0)/940,2)+27*sin(.008*x+off)+9*cos(.018*x+off)+4*sin(.036*x)+r()*(1+j);
       pts.push(x,y);
       if(j>0)stroke(g,x,y,x-r()*2,y-(4+j*2)*r(),col,2.6);
     }
     polygon(g,band(g,387,556+j*22,[0,col],[1,dye(col,sky,.46)]),...pts,W+B,H,-B,H);
     for(let k=0;k<1230;k++){
       let ix=2*floor(pts.length*.5*r()),x=pts[ix],y=pts[ix+1]+r()*70;
       stroke(g,x,y,x+32*r(),y+.7*r(),k%3?bright+'21':ink+'18',r()+.3);
     }
   }
 }
 function wall(g,x,y,w,h,c,r){
   flat(g,x,y,w,h,c);
   for(let i=0;i<h/3;i++){
     let u=x+r()*w*.8,v=y+2.8*i;
     stroke(g,u,v,u+min(r()*.5*w,x+w-u),v+r()*.5,ink+'4c',.6+r()*.8)
   }
 }
 function district(g){
   let r=rand(seed+22),shade=(x,d=0)=>dye(ink,hill,sat(.85-d+.12*cos(x*.01)));
   function steeple(x,y,w,h,q,depth){
     g.save();g.translate(x,y);g.scale(w/50,h/250);if(x>x0)g.scale(-1,1);
     let c=shade(x,depth),shine=dye(c,brass,.63);
     wall(g,-25,-129,50,135,c,r);wall(g,9,-129,16,135,shine,r);
     for(let z of [-127,-122,-77,-73,-29]){flat(g,-28,z,56,3,ink);flat(g,7,z,21,1.7,sun)}
     for(let j=-19;j<9;j+=10){flat(g,j-2,-110,6,23,ink);oval(g,j+1,-110,3,5,ink);for(let a=-106;a<-87;a+=4)flat(g,j-1,a,4,1,brass)}
     oval(g,-8,-52,14,14,brass);oval(g,-8,-52,12.6,12.6,ink);
     for(let j=0;j<12;j++)oval(g,-8+10*sin(T*j/12),-52+10*cos(T*j/12),.89,.89,sun);
     stroke(g,-8,-52,-13,-58,sun,1.2);stroke(g,-8,-52,0,-57,sun,1.2);
     if(q){
       polygon(g,c,-34,-128,-14,-151,-15,-174,15,-174,14,-151,34,-128);
       polygon(g,shine,8,-129,4,-154,7,-174,14,-174,13,-151,31,-129);
       for(let j=-10;j<10;j+=8){flat(g,j,-168,5,18,ink);oval(g,j+2.5,-168,2.5,4,ink)}
       g.fillStyle=c;g.beginPath();g.moveTo(-20,-174);g.bezierCurveTo(-26,-202,-2,-190,0,-232);g.bezierCurveTo(2,-190,26,-202,20,-174);g.fill();
       polygon(g,shine,6,-175,5,-192,1,-211,14,-194,19,-188,20,-175);
       flat(g,-22,-177,44,4,ink);
     }else{
       polygon(g,c,-33,-128,-13,-150,0,-237,14,-150,33,-128);
       polygon(g,shine,6,-129,0,-230,13,-149,30,-129);
       for(let j=-149;j<-129;j+=3)stroke(g,-12-(j+149)*.92,j,0,j,ink,.9)
     }
     stroke(g,0,-219,0,-258,ink,1.5);stroke(g,-7,-248,7,-248,ink,1.4);oval(g,0,-231,3.2,3.2,brass);g.restore();
   }
   function house(x,y,w,a){
     const z=x>x0?-1:1,h=w*(.5+r()*.44),k=w*(.31+r()*.47),top=y-h,
        wallInk=shade(x,a),edge=dye(wallInk,brass,.46+.28*r()),roof=dye(wallInk,r()<.4?tile:ink,.32+r()*.45),cut=.17*w;
     g.save();g.translate(x,top);g.scale(z,1);
     wall(g,-.5*w,0,w,h+6,wallInk,r);flat(g,cut,0,.33*w,h+6,edge);
     if(w>39&&r()>.51){
       let u=-.32*w,v=-.67*k-h*r()*.44;
       flat(g,u,v,w*.067,-v,wallInk);flat(g,u-.016*w,v,w*.1,2,ink);
       if(w>54&&r()>.24)chimney.push([x+z*(u+.033*w),top+v,w,r()*T]);
     }
     polygon(g,roof,-w*.54,1,-w*.35,-k,w*.31,-k,cut,1);
     polygon(g,edge,cut-1,2,w*.31,-k,w*.52,1);stroke(g,-w*.36,-k,w*.315,-k,brass,1.2);
     stroke(g,cut,-1,w*.31,-k,ink,1.5);stroke(g,w*.31,-k,w*.53,1,ink,1.7);stroke(g,-.54*w,0,cut,0,ink,2);
     for(let v=-k;v<0;v+=2.6){
       let u=-w*.35-.18*w*(1+v/k),u2=cut-.14*w*v/k;
       stroke(g,u,v,u+(u2-u)*(.37+r()*.61),v+1,ink+'86',.8);
       if(w>65)for(let b=u;b<u2;b+=7)stroke(g,b,v,b-.58,v+2,ink+'69',.62)
     }
     if(w>52){
       flat(g,.29*w,-.29*k,w*.066,k*.17,ink);
       for(let j=-.33*w;j<.08*w;j+=w*.19){
         flat(g,j,-.44*k,w*.084,k*.22,ink);
         polygon(g,wallInk,j-3,-.44*k,j+w*.042,-.62*k,j+w*.084+3,-.44*k);
         flat(g,j+2,-.43*k,.045*w,.15*k,brass)
       }
     }
     let spacing=max(8,w*.142),ch=spacing*.72;
     for(let u=-.4*w;u<.47*w;u+=spacing)for(let v=spacing*.43;v<h-ch;v+=spacing*1.3){
       let lit=r()<.33-.04*n;
       flat(g,u,v,spacing*.4,ch,lit?gold:ink);
       if(lit&&w>45&&r()>.43)lamp.push([x+z*(u+.2*spacing),top+v+ch/2,ch,floor(r()*parts)])
       flat(g,u-1,v+ch,spacing*.4+2,.76,edge);
       if(w>58){flat(g,u+.17*spacing,v,.85,ch,wallInk);flat(g,u,v+ch*.41,spacing*.4,.94,wallInk)}
     }
     g.restore()
   }
   for(let k=0;k<3;k++){
     let y=531+k*71;
     flat(g,-B,y-7,W+2*B,H-y+90,dye(ink,hill,.85-k*.22));
     for(let x=-50;x<1540;){
       const w=(.7+r()*.67)*(33+k*26);house(x,y+r()*11,w,.05+.24*k);x+=w*.8;
     }
     if(k===0)for(let j=0;j<6;j++)steeple(55+240*j+r()*100,530,15+r()*10,107+r()*62,j%2,.17);
     if(k===1){
       let u=side===1?(f?1109:1010):(f?273:344);
       house(u+(side*83),578,173,.38);steeple(u,575,59,295+(f?18:0),n%2,.41);steeple(u+side*157,567,34,196,!(n%2),.36)
     }
     if(k<2)for(let j=0;j<22;j++)wood(g,W*r(),y+22,21+r()*68,j*n+911,.15-r()*.31,dye(ink,hill,.5-.27*k));
   }
   for(let j=0;j<50;j++)wood(g,1500*r()-30,696,28+r()*117,j+311,.37-r()*.74,dye(ink,hill,.08+r()*.22));
   // Field wall at the foot of the town, caught by the first grazing light.
   for(let j=0;j<3;j++){
     let col=dye(ink,hill,.26-j*.12),h=645+j*22;
     for(let x=-B;x<W+B;x+=3){
       let y=h+12*sin(x*.024+j)+7*cos(x*.074)+r()*9;
       flat(g,x,y,4,123,col);
       if(r()>.65)stroke(g,x,y+1,x+7+r()*24,y-.4,brass+'40',.82)
     }
   }
   flat(g,-B,415,W+B*2,244,band(g,415,659,[0,sun+'00'],[.42,sun+'29'],[1,ink+'4c']));
   stain(g,x0,y0,282,sun+'30');
 }
 const beam=dye(ink,brass,.23),ash=dye(ink,brass,.46),gleam=dye(ink,brass,.86);
 function ledge(g,x,y,w,h,col=ink){
   flat(g,x,y,w,h,col);flat(g,x,y,w,1.8,ash);flat(g,x,y+h*.6,w,h*.4,dark);flat(g,x,y+h*.46,w,1,beam)
 }
 function stone(g,x,y,w,h,r){
   flat(g,x,y,w,h,ink);
   for(let j=0;j<h;j+=17){
     let k=x+r()*24;
     while(k<x+w){
       let len=min(35+r()*47,x+w-k);
       flat(g,k,y+j,len-1,16,r()<.65?slate:beam);flat(g,k,y+j+2,len-1,14,ink+'c0');
       for(let b=0;b<5;b++)stroke(g,k,y+j+2+b*2.7,k+r()*len,y+j+2+b*2.7,dark,.82);
       k+=len
     }
   }
 }
 function turret(g,x,y,w,h,r){
   stone(g,x,y,w,h,r);flat(g,x+w*.83,y,w*.17,h,beam);
   for(let i=y;i<y+h;i+=18){stroke(g,x+w*.84,i,x+w,i,dark,1.6);stroke(g,x+w-4,i,x+w-4,i+15,ash,2)}
   for(let j=0;j<=h;j+=h/4)ledge(g,x-9,y+j,w+19,12);
   for(let j=0;j<3;j++)for(let u=x+w*.18;u<x+w*.8;u+=w*.25){
     let k=y+j*h/4+43;
     oval(g,u,k,8,15,dark);flat(g,u-8,k,16,47,dark);flat(g,u+5,k,2,45,ash);
     for(let v=k+7;v<k+45;v+=7)stroke(g,u-7,v,u+6,v,beam,1.3);
   }
 }
 function corn(g,x,y,h,r){
   let a=r()-.5,u=x+h*a,v=y-h;
   curve(g,ink,1.5,x,y,x-.28*h*a,y-h*.74,u,v);
   for(let i=0;i<13;i++){
     const dir=i%2?1:-1;leaf(g,u+i*a*1.4,v-1.7*i,h*.12,dir*.38+a,ink);
     stroke(g,u+i*a,v-1.7*i,u+i*a+h*(dir*.079+a*.2),v-1.7*i-h*.168,ink,.78)
   }
 }
 function walker(g,x,y,s,t){
   g.save();g.translate(x,y);g.scale(s,abs(s));
   for(let i of [-1,1]){let d=sin(t*5+abs(s)*32)*i;curve(g,dark,3,0,-16,3*d+2,-9,d*6,-max(0,2*i*cos(5*t+abs(s)*32)))}
   stroke(g,6,-21,13,0,dark,1);stroke(g,0,-27,6,-21,dark,4);
   polygon(g,dark,-4,-32,4,-32,8,-11,-10,-11);
   oval(g,0,-35,4,5,dark);flat(g,-7,-39,15,2,dark);flat(g,-4,-43,7,5,dark);
   stroke(g,3,-29,-8,-13,beam,2);g.restore()
 }
 function frame(g){
   let r=rand(502*n),c=ink;
   flat(g,-B,687,W+2*B,180,ink);
   if(n===1){
     let x=373;
     polygon(g,c,183,711,277,306,478,306,551,711);
     polygon(g,beam,417,304,478,306,551,711,457,711);
     for(let j=320;j<700;j+=5){
       let k=(j-320)*.18;
       stroke(g,476+k,j,438+k*.5+r()*23,j-1,ink,r()*2+.6);
       stroke(g,279-k,j,x+61+r()*34,j,slate,1);
     }
     polygon(g,c,246,317,264,274,378,213,485,271,502,312);
     polygon(g,beam,390,222,479,272,501,310,439,310);
     ledge(g,244,309,263,14);ledge(g,164,501,403,14);
     for(let j=184;j<=550;j+=36){
       stroke(g,j,501,j,462,dark,4);stroke(g,j,503,j+32,468,ink,2.5)
     }
     ledge(g,175,461,389,6);
     for(let i of [1,-1])stroke(g,364+i*118,624,364+i*179,513,ink,12);
     for(let i=0;i<2;i++){
       let y=369+i*181;flat(g,316,y,33,45,gold);flat(g,331,y,3,45,ink);flat(g,316,y+16,33,3,ink);
       ledge(g,311,y+45,45,6);stain(g,332,y+22,54,gold+'4b')
     }
     for(let j=0;j<2;j++)stroke(g,88+j*32,693,159+j*32,505,dark,5);
     for(let j=0;j<15;j++)stroke(g,91+4.8*j,688-j*12.5,123+4.8*j,688-j*12.5,ink,3.6);
     wood(g,14,769,372,717,.1,dark);wood(g,1459,683,253,61,-.45,ink);
   }else if(n===2){
     // The raised street cuts five holes in the town.
     for(let j=-1;j<6;j++){
       let x=152+j*286;
       g.beginPath();g.moveTo(x-145,726);g.lineTo(x-145,506);g.lineTo(x+145,506);g.lineTo(x+145,726);g.lineTo(x+125,726);g.lineTo(x+125,662);g.arc(x,662,125,0,-PI,true);g.lineTo(x-125,726);g.fillStyle=c;g.fill();
       for(let j=0;j<28;j++){
         g.save();g.translate(x,662);g.rotate((j+.5)*PI/28+PI/2);
         polygon(g,beam,-6,126,6,126,7,141,-7,141);flat(g,-5,129,9,12,ink);g.restore()
       }
     }
     ledge(g,-B,496,W+2*B,17);
     for(let j=-25;j<1510;j+=36)flat(g,j,471,7,28,c);
     flat(g,-B,470,W+2*B,5,c);
     for(let j=0;j<5;j++){
       let x=288*j+131;
       stroke(g,x-23,492,x-23,382,ink,4);oval(g,x-23,383,4,4,brass);
       curve(g,ink,2.6,x-23,413,x-4,409,x+1,391);curve(g,ink,3.5,x-30,391,x,382,x,399)
     }

     wood(g,8,742,618,66,.09,dark);wood(g,1438,782,349,617,-.2,c);
   }else if(n===3){
     // Through the open sides of the belfry.
     stone(g,-48,-64,141,812,r);stone(g,482,-64,93,812,r);
     flat(g,83,0,13,642,ash);flat(g,560,-19,19,712,beam);
     for(let x of [23,508])for(let y=0;y<665;y+=143)ledge(g,x-41,y,121,19);
     for(let j of [0,1]){
       g.save();if(j){g.translate(575,0);g.scale(-1,1)}
       polygon(g,ink,60,190,60,-50,294,-50,294,14,211,42,155,89,129,126,104,191);
       curve(g,beam,12,88,213,137,51,294,11);curve(g,ink,5,96,227,133,68,294,18);g.restore()
     }
     ledge(g,66,174,450,22);stroke(g,94,278,194,187,ink,15);stroke(g,482,274,396,187,ink,14);
     ledge(g,79,462,421,15);ledge(g,68,637,425,32);stone(g,-40,653,621,88,r);
     for(let j=0;j<8;j++)flat(g,116+49*j,467,11,181,ink);
     wood(g,1358,791,314,113,-.2,c)
   }else if(n===4){
     // The face of the cloister is cut from a single plate.
     for(let x of [23,1258]){
       turret(g,x,-45,143,774,r);
       ledge(g,x-15,312,174,41);ledge(g,x-18,352,179,8);
       flat(g,x+98,347,8,344,beam);
     }
     for(let j=0;j<2;j++){
       g.save();if(j){g.translate(1426,0);g.scale(-1,1)}
       g.beginPath();g.moveTo(121,-57);g.lineTo(715,-57);g.lineTo(715,69);
       g.quadraticCurveTo(221,171,166,465);g.lineTo(125,465);g.fillStyle=ink;g.fill();
       for(let k of [0,13,19,54,61])curve(g,k===13?beam:ink,k===0?23:6,163,458+k,215,166+k,720,65+k);
       function point(t){return [163+104*t+401*t*t,519-584*t+191*t*t]}
       for(let a=0;a<9;a++){
         let u=.09+a*.086,z=u+.086,[x,y]=point(u),[X,Y]=point(z),[p,q]=point(u+.043);
         curve(g,ink,5,x,y,p+12,q+6,p+19,q+39,p+17,q+9,X,Y);
         stroke(g,p,q-34,p+12,q+15,ink,3)
       }
       g.restore()
     }
     g.save();g.translate(713,73);
     for(let r of [118,126,136])ring(g,0,0,r,ink,r===126?10:5);
     for(let j=0;j<12;j++){
       g.rotate(T/12);
       for(let d of [-1,1])curve(g,ink,6,0,29,d*45,78,0,118);
       ring(g,0,93,12,ink,3)
     }
     ring(g,0,0,28,ink,7);g.restore();
     ledge(g,-B,618,W+B*2,21);
     for(let j=-8;j<1490;j+=64){flat(g,j,629,16,91,ink);oval(g,j+8,660,16,26,ink);flat(g,j-2,641,4,58,beam)}
     wood(g,156,716,310,132,.23,c);wood(g,1377,738,221,191,-.27,c);
   }else if(n===5){
     turret(g,-44,345,301,410,r);turret(g,1251,367,258,366,r);
     for(let i of [0,1]){
       g.save();if(i){g.translate(1503,22);g.scale(-1,1)}
       polygon(g,ink,-72,350,41,210,102,63,156,200,287,350);
       polygon(g,beam,103,87,151,229,281,351,158,351);
       for(let j=173;j<334;j+=6)stroke(g,113+(j-173)*.24,j,129+(j-173)*.66,j,ink,1);
       ledge(g,-30,329,321,20);stroke(g,102,51,102,96,c,5);oval(g,102,76,10,10,brass);
       g.restore()
     }
     for(let j=0;j<3;j++){
       let x=317+261*j,h=[106,204,286][j];stroke(g,x,h,x,706,ink,6-j);stroke(g,x+2,h,x+2,706,ash,1.5);
       oval(g,x,h,8-j,11-j,brass);polygon(g,ink,x-5,h-9,x,h-38,x+5,h-9);flat(g,x-8,h+4,16,7,c)
     }
     stone(g,-49,643,1534,98,r);ledge(g,-49,637,1534,13);
     for(let j=-44;j<1500;j+=53){flat(g,j,615,31,24,c);flat(g,j,615,30,3,ash)}
     wood(g,1249,785,293,122,-.17,dark);
   }else{
     stone(g,-48,214,189,502,r);ledge(g,-52,213,244,19);ledge(g,-37,426,192,14);
     polygon(g,ink,-46,-45,12,-44,213,213,-46,221);
     for(let j=228;j<697;j+=22)stroke(g,96,j,139,j-1,beam,2);
     for(let i of [-1,1])stroke(g,389,518,389+i*164,737,ink,25);
     ledge(g,-45,346,242,37);
     wood(g,1482,711,729,110,-.51,c,true);wood(g,1405,733,471,710,-.4,c,true);
     flat(g,-B,738,W+B*2,132,band(g,738,826,[0,ash],[.2,slate],[1,ink]));
     for(let i=0;i<2100;i++){let x=r()*1540-55,y=742+r()*108;stroke(g,x,y,x+7+r()*46,y+1,r()<.08?brass:ink+'b8',r()+.4)}
   }
   if(n!==6){
     for(let j=0;j<11;j++)wood(g,r()*1570-65,833,97+r()*143,j+918,.55-r()*1.1,r()>.38?ink:dark);
   }
   for(let j=0;j<334;j++){
     let x=r()*1600-70,s=.54+.6*cos(x/223);
     if(n===6&&x>227&&x<873)continue;
     if(r()<.32)corn(g,x,836,38+98*r()*s,r);
     else {
       let h=r()*100;curve(g,dark,1+r()*2,x,824,x-r()*25,802-h*.61,x+(r()-.5)*47,810-h)
     }
   }
 }
 function burr(g,c){
   let r=rand(seed+12),v=g.getImageData(0,0,c.width,c.height),p=v.data;
   for(let j=0;j<p.length;j+=4)if(p[j+3]){let b=(r()+r()-1)*13;p[j]+=b;p[j+1]+=b;p[j+2]+=b}
   g.save();g.resetTransform();g.putImageData(v,0,0);g.restore()
 }
 function print(){
   for(let c of plates)c.width=c.height=1;plates=[];
   scale=min(1.5,max(.68,canvas.width/W));
   lamp.length=chimney.length=0;
   let [a,ga]=plate(scale),[b,gb]=plate(scale);
   skyPlate(ga);district(ga);
   gb.save();if(side<0){gb.translate(W,0);gb.scale(-1,1)}frame(gb);gb.restore();
   burr(ga,a);burr(gb,b);plates=[a,b]
 }
 function sail(g,rise,glint){
   g.save();g.translate(373,314);g.rotate(-.42+rise);
   for(let j=0;j<4;j++){
     g.rotate(PI*.5);
     flat(g,-8,0,15,303,dark);stroke(g,6,19,6,302,ash,2);
     polygon(g,dye(beam,ash,.24+glint[j%parts]*.33),8,74,58,93,64,291,8,299);
     for(let x=18;x<66;x+=14)stroke(g,x-4,89,x,294,dark,2);
     for(let k=0;k<17;k++){let y=78+13.7*k;stroke(g,-17,y,68,y+11-k*.9,ink,2.1)}
     stroke(g,-15,76,-15,296,ink,3);
     polygon(g,'#dc9f69c0',8,90,40,99,46,274,9,292);
     for(let i=0;i<14;i++)stroke(g,8,100+13*i,45,107+12*i,beam,1.7)
   }
   oval(g,0,0,25,25,ink);ring(g,0,0,17,beam,5);oval(g,0,0,8,8,brass);g.restore()
 }
 function bell(g,x,d,a,w){
   g.save();g.translate(x,193);g.scale(d,d);g.rotate(a);
   stroke(g,0,0,0,101,ink,24);ledge(g,-47,15,94,19);
   for(let i of [-1,1])curve(g,ink,6,0,72,i*34,36,i*40,86);
   g.beginPath();g.moveTo(-100,216);g.bezierCurveTo(-38,187,-83,66,0,66);g.bezierCurveTo(83,66,38,187,100,216);
   g.closePath();let metal=g.createLinearGradient(-89,0,89,0);
   for(let [u,c] of [[0,brass],[.175,dye(ash,gold,.25*w)],[.345,beam],[.69,dark],[1,ash]])metal.addColorStop(u,c);
   g.fillStyle=metal;g.fill();
   for(let k of [88,95,108,174,184,192,198,205]){let u=k<112?40+(k-86)*.6:65+.7*(k-174);curve(g,k===95||k===184?ash:ink,2.6,-u,k,0,k-9,u,k)}
   oval(g,0,217,103,15,ash);oval(g,0,218,99,13,dark);
   g.rotate(-a*.36);stroke(g,0,215,0,237,dark,9);oval(g,0,233,14,14,dark);g.restore()
 }
 function banner(g,x,y,s,j,t,b){
   g.save();g.translate(x,y);g.scale(s,s);
   let c=['#9b3c30','#dac181','#326377'][j],h=j===0?94:82;
   for(let k=0;k<156;k++){
     const wave=z=>z*.038+(4+10*z/156)*sin(z*.06-t*2-j)+b*z*.035+2*cos(z*.035+t*.66),
       u=wave(k),v=wave(k+1),l=max(0,k-107)*1.42,m=max(0,k-106)*1.42;
     let col=dye(c,cos(.06*k-t*2-j)>.2?dark:bright,.27*abs(cos(.06*k-t*2-j)));
     polygon(g,col,k,u,k+1.4,v,k+1.4,h+v-m,k,h+u-l);polygon(g,col,k,u+l,k+1.4,v+m,k+1.4,h+v,k,h+u);
     if(k<116){flat(g,k,u+5,1.36,2,gold);flat(g,k,h+u-7,1.36,2,gold)}
     if(k%3===0){flat(g,k,u,.77,h-m,ink+'36');flat(g,k,h+u-l,.78,l,ink+'36')}
     if(k>=27&&k<73){let p=sqrt(529-(k-50)**2);flat(g,k,u+h*.5-p,1.4,2*p,gold);if(k>34&&k<66)flat(g,k,u+h*.5-p*.74,1.4,1.48*p,col)}
   }
   g.restore()
 }
 function wheel(g,u,t,e){
   g.save();g.translate(389,521);g.rotate(-u);
   for(let j=0;j<32;j++){
     g.rotate(T/32);
     if(j%4===0){flat(g,-9,0,18,197,ink);flat(g,4,20,3,161,beam);stroke(g,4,64,105,138,ink,8)}
     polygon(g,ink,-14,193,16,183,16,223,-15,223);flat(g,-16,222,34,4,ash);flat(g,-7,198,17,18,beam)
   }
   for(let s of [28,180,199,220]){ring(g,0,0,s,ink,s===220?7:14);ring(g,0,0,s-5,ash,2)}
   oval(g,0,0,27,27,dark);oval(g,0,0,9,9,brass);g.restore();
   polygon(g,slate,149,382,194,382,184,451,166,540,165,720,140,747,142,523);
   for(let k=0;k<74;k++){
     let z=((.93*t+.617*k)%1),x=151+24*cos(k*49);
     let y=382+346*z*z,w=1.1+1.1*sin(k);
     let col=k%4===0?bright+'b8':k%2?ash+'e0':sky+'72';
     curve(g,col,w,x+13-11*z,y,x+10-19*z,y+18,x+9-16*z,y+29+11*z)
   }
   for(let k=0;k<58;k++){
     let x=147+k*9,a=(t*(.2+k%7*.04)+k*.132)%1;
     stroke(g,x-49*a,746+28*a+7*cos(k),x+29-14*a,746+28*a+7*cos(k),k%4?sky+'80':bright,1+e*1.6)
   }
 }
 // A voice sends a draught through one set of windows.
 function light(t){
   const v=Array(parts).fill(0);
   let lo=0,hi=score.length;
   while(lo<hi){let m=(lo+hi)>>1;if(score[m][0]>t)hi=m;else lo=m+1}
   for(let k=lo-1;k>=0;k--){
     let [on,off,,vel,,i]=score[k];if(on<t-13)break;
     let q=min(1,(vel+27)*.011)*smooth((t-on+.065)/.22)*exp(-max(0,t-off)*1.7);
     v[i]=max(v[i],q)
   }
   return v.map((e,i)=>voice==null||voice<0||voice===i?e:e*.13)
 }
 function swifts(g,t,e,v){
   for(let j=0;j<parts;j++){
     let k=j+(f?3:0),u=(t*.026+.132*k+.36)%1,x=side===1?W+232-1904*u:-232+1904*u,y=261+51*sin(7*u+2*k)-21*k+27*cos(4*u+3*k);
     if(n===2)y=303+48*sin(u*4+k);
     g.save();g.translate(x,y);let a=.62+.23*cos(j)+.24*e[j];g.scale(-side*a,a);
     g.rotate(.13*sin(t*.78+j));let b=14*sin(7*t+k*4)+2;
     for(let d of [-1,1]){
       g.beginPath();g.moveTo(3,0);g.quadraticCurveTo(-7+d*10,-10-b*.3,-21+d*16,-7-d*b);g.quadraticCurveTo(-7+d*10,-2,-4,2);g.fillStyle=ink;g.fill()
     }
     polygon(g,ink,12,-1,2,-3,-18,6,-9,1,-20,-2,5,2);
     if(v===j){stroke(g,-7,1,6,0,sun,2.4);stroke(g,-9,0,-12,-5,brass,1.24)};
     g.restore()
   }
 }
 function paint(bar,t,playing){
   if(disposed||!canvas.width||!canvas.height)return;
   if(!scale||abs(min(1.5,max(.68,canvas.width/W))-scale)>.18)print();
   time=t;lastBar=bar;run=playing;
   const q=(bar-1)*piece.meter,p=sat(q/piece.end),e=light(t),flick=max(...e),
         dx=mx*24+sin(PI*(p-.5))*11,dy=my*16+4*cos(PI*p),cue=exp(-(((q-(piece.cue??0)-5)/8)**2));
   g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
   g.translate(dx*.26,dy*.26);g.drawImage(plates[0],-B,-B,W+2*B,H+2*B);
   for(let [x,y,w,j] of lamp){
     if(e[j]<.1||y>628)continue;
     g.globalAlpha=e[j]*.6;stain(g,x,y,w*2.8,gold+'a9');oval(g,x,y,w*.19,w*.4,bright)
   }
   g.globalAlpha=1;
   for(let [x,y,w,r] of chimney.slice(0,9)){
     let u=sin(t*.39+r),c=band(g,y-116,y,[0,sky+'00'],[1,sky+'4f']);
     curve(g,c,4,x,y,x-8*u,y-32,x+8+11*u,y-54,x+48+9*u,y-89,x+40+13*u,y-121)
   }
   swifts(g,t,e,voice);
   if(n>=3)stain(g,x0,y0,158+244*cue,sun+'2c');
   g.translate(dx*.74,dy*.74);
   if(f){
     // For the response the spectator has taken a step closer.
     const z=[0,1.21,1.10,1.17,1.18,1.09,1.12][n],x=side===1?163:1261;
     let u=n===4?720:x,v=n===4?63:397;
     g.translate(u*(1-z),v*(1-z));g.scale(z,z)
   }
   g.drawImage(plates[1],-B,-B,W+2*B,H+2*B);
   if(side<0){g.translate(W,0);g.scale(-1,1)}
   if(n===1)sail(g,(f?.63:.09)+q*T/(f?60:80),e);
   if(n===2){
     let x=247+1.16*p*1100,y=1182-1.13*p*1275;
     for(let a of [[x,1],[x-26,.85],[y,-.98],[y+41,-.74]])if(a[0]>-40&&a[0]<1480)walker(g,a[0],496,a[1],t);
     for(let j=-25;j<1510;j+=36)flat(g,j,471,7,28,ink);
     flat(g,-B,470,W+2*B,5,ink)
   }
   if(n===2)for(let i=0;i<5;i++){
     let x=288*i+131,j=i%parts,v=e[j];
     g.save();g.translate(x,397);g.rotate(.089*sin(1.62*t+i));flat(g,-9,2,18,24,ink);
     polygon(g,ink,-13,3,0,-7,13,3);stain(g,0,15,33+v*27,gold+'78');flat(g,-6,4,12,19,brass);flat(g,-4,8,8,12,sun);
     g.globalAlpha=v;stain(g,0,15,28,gold+'bb');oval(g,0,16,3,6,bright);g.restore()
   }
   if(n===3){
     for(let j=0;j<2;j++){
       let a=q*PI/(f?3:1.5),z=(.075+.069*e[3-j]+.071*cue)*sin(a+j*2);
       bell(g,201+190*j,j?.68:.86,z,e[3-j]);
       curve(g,ink,2,198+j*196,235,180+j*207+z*66,393,202+j*199,639)
     }
   }
   if(n===4){
     let r=120+52*cue;
     for(let k=0;k<parts;k++){
       g.globalAlpha=.12+.09*e[k];polygon(g,band(g,139,636,[0,sun+'ab'],[1,sun+'00']),642+k*39,141,673+k*39,139,429+k*111,624,277+k*116,624)
     }
     g.globalAlpha=1;stain(g,713,75,r,sun+'32')
   }
   if(n===5)for(let j=0;j<3;j++)banner(g,317+j*261,[128,224,305][j],1.24-.18*j,j,t,e[j%parts]);
   if(n===6)wheel(g,q*T/(f?56:44),t,flick);
   g.restore()
 }
 function move(evt){
   if(!canvas.getBoundingClientRect)return;
   const b=canvas.getBoundingClientRect();
   mx=1-2*sat((evt.clientX-b.left)/b.width);my=1-2*sat((evt.clientY-b.top)/b.height);if(!run)paint(lastBar,time,false)
 }
 function reset(){mx=my=0;if(!run&&scale)paint(lastBar,time,false)}
 canvas.addEventListener?.('pointermove',move);canvas.addEventListener?.('pointerdown',move);
 return {draw:paint,focus(i){voice=i;if(!run&&scale)paint(lastBar,time,false)},reset,destroy(){
   disposed=true;canvas.removeEventListener?.('pointermove',move);canvas.removeEventListener?.('pointerdown',move);
   for(let c of plates)c.width=c.height=1;plates=[]
 }}
};
})();
