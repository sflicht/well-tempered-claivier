/* The waterline. A stage in three impressions.
   Separate cut plates for distant air, the town and the near bank. */
(function(){
'use strict';
const {cos,sin,PI,abs,exp,max,min,sqrt,floor}=Math, tau=PI*2;
const sat=x=>max(0,min(1,x)),ease=t=>sat(t)*sat(t)*(3-2*sat(t));
function dice(s){return ()=>((s=Math.imul(1664525,s)+1013904223>>>0)/4294967296)}
function paper(w,h){let a=document.createElement('canvas');a.width=w;a.height=h;return a}
const W=1440,H=810,Y=553, S=2;
function line(g,x,y,u,v,ink,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.lineWidth=w;g.strokeStyle=ink;g.stroke()}
function fill(g,p,c){g.beginPath();g.moveTo(...p[0]);for(let q of p.slice(1))g.lineTo(...q);g.closePath();g.fillStyle=c;g.fill()}
function dot(g,x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,tau);g.fill()}
function grad(g,y,h,stops){let k=g.createLinearGradient(0,y,0,h);for(let [u,c] of stops)k.addColorStop(u,c);return k}
function wash(g,x,y,r,c){let k=g.createRadialGradient(x,y,0,x,y,r);k.addColorStop(0,c);k.addColorStop(1,'#ffd59600');dot(g,x,y,r,k)}
const ink='#101f26',light='#ffdc9e';
function tree(g,x,y,h,seed,colour,sway=0){
 let r=dice(seed),p=[];
 function stem(x,y,len,a,tier,w){
   let b=a+(r()-.5)*.3, u=x+sin(b)*len,v=y-cos(b)*len;
   line(g,x,y,u,v,colour,max(.46,w));
   if(tier>0){
     stem(u,v,len*(.68+r()*.22),b+.2*(r()-.5),tier-1,w*.69);
     let d=r()<.5?-1:1;
     stem(u,v,len*(.48+r()*.36),b+d*(.25+.75*r()),tier-1,w*.54);
     if(r()>.57)stem(u,v,len*(.5+r()*.2),b-d*(.3+.64*r()),tier-1,w*.46)
   }else p.push([u,v,b]);
 }
 stem(x,y,h*.235,sway,h>170?7:5,h*.026);
 for(let [x,y,b] of p){
   for(let j=0;j<9;j++){
     let a=r()*tau,dx=r()*h*.044,u=x+cos(a)*dx,v=y+sin(a)*dx;
     g.fillStyle=colour;g.beginPath();g.ellipse(u,v,h*(.002+r()*.0036),h*(.008+r()*.013),b-.7+r()*1.4,0,tau);g.fill()
   }
 }
}
function town(){
 let c=paper(W*S,Y*S),g=c.getContext('2d');g.scale(S,S);let r=dice(884);
 function roof(x,y,w,h,spire){
   let left=x-w/2,right=x+w/2,b=y-h;
   g.fillStyle=spire?'#33474a':'#34474a';g.fillRect(left,b,w,h);
   g.fillStyle='#60706b';g.fillRect(x+.18*w,b,.32*w,h);
   fill(g,[[left-3,b+2],[x+w*.1,b-w*.43],[right+4,b+2]],'#273b40');
   for(let a=b+4;a<y;a+=2.5)line(g,left+r()*w*.23,a,left+w*(.17+.48*r()),a,'#152c3577',.65);
   for(let a=b+7;a<y-5;a+=11)for(let u=left+4;u<right-3;u+=7){
     g.fillStyle=r()>.87?'#ffcc7d':'#253a41';g.fillRect(u,a-3,2.6,4)
   }
   if(spire){
     g.fillStyle='#293f43';g.fillRect(left,b-93,w,96);g.fillStyle='#536461';g.fillRect(x+5,b-93,w/2-5,95);
     for(let a of [b-89,b-59,b-56,b-13,b-11])line(g,left-3,a,right+3,a,ink,2);
     for(let j=0;j<3;j++){
       let u=left+7+j*9;g.fillStyle=ink;g.fillRect(u-2.6,b-81,5.2,17);dot(g,u,b-81,2.6,ink);
       for(let a=0;a<5;a++)line(g,u-2,b-79+a*3,u+2,b-79+a*3,'#a58962',.7)
     }
     dot(g,x-6,b-36,10,'#d8bc85');dot(g,x-6,b-36,8.9,'#213339');line(g,x-6,b-36,x-11,b-39,light,1);line(g,x-6,b-36,x-6,b-43,light,1);
     fill(g,[[left-5,b-90],[left+3,b-108],[x-6,b-122],[x,b-202],[x+7,b-122],[right-2,b-109],[right+6,b-90]],ink);
     fill(g,[[x,b-182],[x+6,b-119],[right+3,b-91],[x+6,b-92]],'#445451');
     line(g,x,b-198,x,b-220,ink,1.4);line(g,x-6,b-213,x+7,b-213,ink,1.45);dot(g,x,b-202,3.5,'#d19951')
   }
 }
 for(let k=0;k<4;k++){
   let col=['#968878','#777975','#4c6466','#344e54'][k],a=[];
   for(let x=-1;x<W+2;x+=2){
     let y=Y-114+31*k+19*cos(.007*x+k)+11*cos(.013*x+k*4)+4*sin(.03*x)+3*r()+24*sin(x*.004+.7*k)-.000064*(x-820)**2;
     a.push([x,y]);
     for(let j=0;j<3;j++){let u=x+r()*3;line(g,u,y+2,u,y-(2+6*k)*r(),col,.7+r())}
   }
   fill(g,[...a,[W,Y],[0,Y]],col);
   for(let j=0;j<1000;j++){
     let [x,y]=a[floor(r()*a.length)];y+=r()*24;
     line(g,x,y,x+r()*41,y+.6*r(),'#fce6be29',r()*1.1)
   }
 }
 for(let i=0;i<65;i++)roof(45+r()*517,537+r()*20,16+r()*55,15+r()*46,false);
 roof(402,539,128,57);roof(337,535,44,62,true);roof(299,542,44,54);
 for(let i=0;i<34;i++)tree(g,115+r()*500,554,22+r()*48,61+i,'#1d373f');
 for(let i=0;i<20;i++)tree(g,1090+r()*350,554,38+r()*95,763+i,'#20383e');
 // Three worn bridge arches leave paths for the reflected light.
 for(let i=0;i<4;i++){
   const x=457+i*92,y=Y-1;
   g.beginPath();g.moveTo(x,y);g.lineTo(x,y-29);g.lineTo(x+93,y-29);g.lineTo(x+93,y);
   g.lineTo(x+83,y);g.bezierCurveTo(x+81,y-30,x+13,y-30,x+9,y);g.fillStyle='#223942';g.fill();
   for(let j=0;j<10;j++)g.fillRect(x+j*9.3,y-34,1.2,6);
   line(g,x,y-34,x+93,y-34,'#223942',1.3);line(g,x,y-27,x+93,y-27,'#c2946355',1)
 }
 for(let i=0;i<950;i++){const x=r()*W; if(x<465||x>826)line(g,x,Y-r()*6,x+34*r(),Y-r()*3,'#172f36',1.7)}
 return c
}
function frame(){
 let c=paper(W*S,H*S),g=c.getContext('2d');g.scale(S,S);let r=dice(356);
 fill(g,[[0,592],[235,685],[304,743],[630,810],[0,810]],ink);
 for(let i=0;i<310;i++){const x=r()*659,y=650+x*.305+r()*30;line(g,0,y,x,y-4*r(),ink,r()*6)}
 for(let j=0;j<48;j++)tree(g,10+r()*340,746,24+r()*131,j+32,ink);
 tree(g,-39,687,600,432,ink,.27);tree(g,41,720,407,436,ink,.05);
 tree(g,1530,798,514,182,ink,-.6);
 for(let i=0;i<1200;i++){
   let x=r()<.5?r()*530:1130+r()*310,y=x>800?810:661+x*.32;
   let h=(x>800?(.3+(x-1100)/380):1)*r()*92;
   g.strokeStyle=ink;g.lineWidth=.4+1.9*r();
   g.beginPath();g.moveTo(x,y+62);g.quadraticCurveTo(x-6,y,x+32*r()-15,y-h);g.stroke();
   if(i%3===0)line(g,x+5,y-h,x+10,y-h-14,ink,2)
 }
 return c
}
function air(){
 let c=paper(W*S,H*S),g=c.getContext('2d'),r=dice(1901);g.scale(S,S);
 g.fillStyle=grad(g,0,Y,[[0,'#203947'],[.42,'#65848b'],[.72,'#dbb78d'],[1,'#f4c076']]);g.fillRect(0,0,W,H);
 for(let j=0;j<35;j++){
   let x=r()*W,y=30+r()*425,dx=40+300*r(),dy=20*r()+4;
   for(let i=0;i<84;i++){
     let a=r()*2-1,z=y+dy*a,off=(r()-.5)*dx*(1-a*a);
     line(g,x+off,z,x+off+(.1+.51*r())*dx*(1-a*a),z+.5,a>.2?'#ffdeb13b':'#36455317',r()*1.55)
   }
 }
 for(let j=0;j<16000;j++){
   let x=r()*W,y=r()*H;
   line(g,x,y,x+3+r()*93,y,r()<.46?'#08162412':'#ffd68c1c',.55)
 }
 for(let j=0;j<45000;j++)dot(g,r()*W,r()*H,r()*.89,r()<.5?'#0008071a':'#fff7db1e');
 return c
}
function wing(g,x,y,size,heading,t,bank,col){
 g.save();g.translate(x,y);g.rotate(heading);g.scale(size,size);g.fillStyle=col;
 let phase=sin(t*26+sin(t*3))*(.15+.72*sat(cos(t*1.61)+.34));
 for(let j of [-1,1]){
   g.save();g.scale(1,j*(.89+bank*j*.36)+phase*.86);
   g.beginPath();g.moveTo(.27,0);g.quadraticCurveTo(.06,-.65,-.89,-1.19);
   g.quadraticCurveTo(-.47,-.62,-.35,-.29);g.lineTo(-.17,.05);g.closePath();g.fill();g.restore()
 }
 fill(g,[[.62,.02],[.39,-.055],[.24,-.153],[-.26,-.124],[-1.07,-.34],[-.58,0],[-1.1,.31],[-.19,.11],[.27,.14]],col);
 dot(g,.26,0,.149,col);g.restore()
}
window.Bank=function(canvas,score,name){
 const g=canvas.getContext('2d'),sky=air(),cut=town(),edge=frame(),airbox=paper(W,Y);
 const h=airbox.getContext('2d'),r=dice(870),wake=[],stars=[],tags=[],silent=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 const meter=name==='prelude'?6:name==='fugue'?4:3;
 let tilt=0,pick=-1;
 const last=[25,59,28][['prelude','fugue','after'].indexOf(name)];
 for(let i=0;i<460;i++)wake.push([r()*W,r(),r(),r()*tau]);
 for(let i=0;i<141;i++)stars.push([r()*W,r()*310,r()]);
 const traces=score.voices.map((voice,i)=>{
   let lo=min(...voice.events.map(n=>n.p)),hi=max(...voice.events.map(n=>n.p));
   return voice.events.map(n=>[n.t,n.t+n.d,(n.p-lo)/max(1,hi-lo),n.p])
 });
 function flight(i,q){
   let a=traces[i],k=0;
   while(k<a.length-1&&a[k+1][0]<=q)k++;
   let [on,off,p]=a[k],n=a[k+1],l=a[k-1];
   if(n&&n[0]-off<1.65)p+=(n[2]-p)*ease((q-n[0]+min(.72,(off-on)*.65))/min(.72,(off-on)*.65));
   let alpha=ease((q-a[0][0]+1.4)/1.6)*ease((a[a.length-1][1]+2-q)/2);
   if(q>off&&n&&n[0]-off>2)alpha*=max(1-ease((q-off)/1.3),ease(1+(q-n[0])/1.5));
   return [p,alpha]
 }
 function draw(bar,sec,playing){
   let w=canvas.width,h0=canvas.height,b=bar-1,q=b*meter,phase=b/(last-1),f=name==='fugue',end=name==='after';
   let darkness=end?.79+.13*phase:f?.42+.37*phase:.42*phase;
   let day=end?1:f?.70+.30*phase:.7*phase;
   let drift=0;
   for(let start of [2,10,14,18])drift+=ease((bar-start)/3);
   let sy=237+drift*51+ease((bar-21)/4)*32;
   if(f||end)sy=473+90*(day-.70)/.30;
   if(canvas.dataset?.fixed==='true'&&!f&&!end)sy=237+ease((bar-21)/4)*238;
   let t=silent?0:sec+(end?221.9053:f?86.2266:0);
   h.drawImage(sky,0,0,W,H);wash(h,970,sy,342,'#ffc787c9');dot(h,970,sy,52,'#ffe2a4');
   h.fillStyle='rgba(14,32,52,'+darkness+')';h.fillRect(0,0,W,Y);
   for(let [x,y,a] of stars)dot(h,x,y,.45+a*.92,'rgba(255,239,188,'+sat((darkness-.18)*a*1.6)*(1+.17*sin(t*.98+x))+')');
   h.drawImage(cut,0,0,W,Y);
   h.fillStyle='rgba(8,23,33,'+darkness*.64+')';h.fillRect(0,0,W,Y);
   for(let j=0;j<19;j++){
     let x=250+(j*173%228),y=503-(j*31%22);
     if(darkness>.048*j)h.fillStyle='#ffc578',h.fillRect(x,y,2.2,3.2);
   }
   if(end||f&&bar>47){
     h.save();h.globalAlpha=end?1:ease((bar-47)/11);
     let yy=149+(end?-48*phase:84*(1-ease((bar-47)/11)));
     wash(h,927,yy,129,'#fff0c724');dot(h,927,yy,29,'#ffebc8');h.restore()
   }
   const gold=ease((darkness-.425)/.096);
   const birdInk='rgb('+[24+231*gold,40+183*gold,50+106*gold].map(Math.round).join(',')+')';
   for(let i=0;i<min(4,traces.length);i++){
     let [p,alpha]=flight(i,q);
     if(end&&i===2)continue;
     if(end)alpha*=ease((traces[i].at(-1)[1]+.42-q)/1.35);
     if(alpha<.001)continue;
     let a=(end&&i<2?b-i*2:b)*(end?.46:.275)+((end&&i<2)?0:i*1.51)+tilt;
     let x=752+374*sin(a),y=204+i*57-(p-.5)*91+24*cos(a*2+.9);
     if(end&&i<2)y=187+i*47-(p-.5)*100+44*cos(a*2+.9);
     let heading=Math.atan2(-.30*sin(a*2+.9),cos(a)),size=(10+5*cos(a))*(1-i*.076);
     h.save();h.globalAlpha=alpha*(pick<0||i===pick?1:.28);
     wing(h,x,y,size,heading,t+i*.18,sin(a),pick===i?'#ffdf9c':birdInk);h.restore()
   }
   g.save();g.scale(w/W,h0/H);g.drawImage(airbox,0,0);
   g.fillStyle='#243c43';g.fillRect(0,Y,W,H-Y);
   g.save();g.translate(0,2*Y);g.scale(1,-1);
   for(let j=0;j<H-Y;){
     let v=j/(H-Y),ht=1+floor(v*4),u=j*1.42;
     const d=3+v*20,off=d*(.36*sin(u*3+.49*t)+.26*sin(u*.32+t*.55)+.3*cos(u*.22-t*.59));
     let k=Y-j-ht;g.drawImage(airbox,0,k-v*(4+3*sin(u+t*.63)),W,ht+1,-24+off,k,W+48,ht+1);j+=ht
   }g.restore();
   g.fillStyle=grad(g,Y,H,[[0,'#13273237'],[1,'#0d1c28e6']]);g.fillRect(0,Y,W,H-Y);
   for(let [x,a,z,k] of wake){
     let drift=sin(k+t*.91+a*8),y=Y+1+a*a*(H-Y),u=x+drift*(12+6*a);
     let light=sat(1-abs(u-970)/135);
     g.globalAlpha=.15+z*.32;line(g,u,y,u+(9+z*22)*(1+.27*drift),y,light>.4?'#f4d295':'#7b9c9d',.55+z*.85)
   }
   g.globalAlpha=1;
   for(let i=0;i<4;i++){
     let previous=[1,9,13,17][i],rr=bar-previous;
     if(rr>=0&&rr<2&&!f&&!end){
       for(let j=0;j<4;j++){
         let r=rr*70-j*17;if(r<0)continue;
         g.beginPath();g.ellipse(347,655,r,.18*r,0,0,tau);
         g.strokeStyle='rgba(254,220,157,'+.64*sat(1-r/128)+')';g.lineWidth=1.1;g.stroke()
       }
     }
   }
   g.drawImage(edge,0,0,W,H);g.restore()
 }
 return {draw,reset(){tilt=0},focus(i){pick=i},destroy(){for(let a of [sky,cut,edge,airbox])a.width=a.height=1}}
};
})();
