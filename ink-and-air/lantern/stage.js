// A miniature nocturne. Musical time is obtained by inverting the exact
// performance clock. Motion, including the traces, can run backwards.
window.paint=(()=>{
 const {sin,cos,sqrt,PI,exp,pow,abs,max,min,floor,atan2,round}=Math,TAU=PI*2;
 const clamp=v=>min(1,max(0,v)), s=v=>clamp(v)**2*(3-2*clamp(v));
 const span=(x,l,r)=>s((x-l)/(r-l)),mix=(a,b,f)=>a+(b-a)*f;
 const scratch=(w,h)=>{const a=document.createElement('canvas');a.width=w;a.height=h;return a};
 function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,TAU);c.fill()}
 function rule(c,x,y,u,v,col,w=1){c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()}
 function hoop(c,x,y,r,col,w=.6,a=0,b=TAU){c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.arc(x,y,r,a,b);c.stroke()}
 function halo(c,x,y,r,rgb,f){
   if(f<=.002)return;
   const z=c.createRadialGradient(x,y,0,x,y,r);
   for(let [k,m]of[[0,1],[.16,.56],[.46,.18],[.76,.038],[1,0]])z.addColorStop(k,'rgba('+rgb+','+f*m+')');
   c.fillStyle=z;c.fillRect(x-r,y-r,2*r,2*r)
 }
 let seed=815;
 const rand=()=> (seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296;
 const normal=()=>rand()+rand()+rand()+rand()-2;
 let plates,stars=[],embers=[];
 function plate(w,h,fn){const surface=scratch(w,h);fn(surface.getContext('2d'));return surface}
 function sky(c){
   const night=c.createLinearGradient(0,0,0,900);
   ['#030812','#071325','#102b3a','#31515b','#101821'].forEach((k,i)=>night.addColorStop(i/4,k));
   c.fillStyle=night;c.fillRect(0,0,1600,900);
   // A stippled galactic belt, translucent washes under the stipple.
   for(let i=0;i<320;i++){
     const x=rand()*1660,y=730-.37*x+100*sin(x*.006)+normal()*146;
     halo(c,x,y,40+rand()*250,i%3?'54,148,160':'136,96,97',rand()*.092)
   }
   for(let j=0;j<61000;j++){
     const x=rand()*1600,y=j%3?rand()*900:730-.37*x+100*sin(x*.006)+normal()*89;
     c.globalAlpha=.05+rand()**4*.6;
     c.fillStyle=j%5?'#ddffff':'#ffdf93';const r=rand()**12*1.13+.35;
     c.fillRect(x,y,r,r)
   }
   c.globalAlpha=1;
   // The latitudes are small circles of the sphere projected on the plate.
   for(let j=0;j<8;j++)hoop(c,390,190,148+j*46,'#ddc99729',.56);
   for(let j=0;j<36;j++){
     let a=j/36*TAU;
     rule(c,390+65*cos(a),190+65*sin(a),390+640*cos(a),190+640*sin(a),'#abdbea21',.54)
   }
   for(let i=0;i<132;i++){
     let x=rand()*1600,y=rand()*820,r=.3+rand()**3*1.68;
     const ivory=rand()<.75;
     stars.push([x,y,r,rand()*TAU,ivory]);
     halo(c,x,y,14*r,ivory?'180,240,255':'255,174,70',.28)
   }
   for(let a of stars)for(let b of stars){
     if(a[0]>b[0]&&Math.hypot(a[0]-b[0],a[1]-b[1])<108&&rand()<.56)
       rule(c,a[0],a[1],b[0],b[1],'#b5e8eb66',.7)
   }
   // The ecliptic.
   for(const k of [-14,-9,0,14])hoop(c,1230,-950,1470+k,'#edc48466',k===-14?.9:.53);
   for(let i=0;i<900;i++){
     const a=TAU*i/1800;
     rule(c,1230+1456*cos(a),-950+1456*sin(a),1230+(i%5?1461:1474)*cos(a),-950+(i%5?1461:1474)*sin(a),'#ffda9352',.88)
   }
   for(let j=0;j<128;j++)embers.push([rand()*1450,rand()*850,1+rand()*2,rand()*TAU]);
 }
 function horizon(c){
   for(let i=0;i<5;i++){
     const base=571+i*35;
     const col=['#0b233074','#0f2832a3','#091b28d3','#061622','#03101a'][i];
     const h=x=>base+56*sin(i+.005*x)+16*sin(.017*x-i)+5*cos(.053*x+i*7)+1.8*sin(.19*x-i);
     c.fillStyle=col;c.beginPath();c.moveTo(0,960);
     for(let x=0;x<=1600;x++)c.lineTo(x,h(x)+rand()*2);
     c.lineTo(1600,960);c.fill();
     if(i<2)continue;
     for(let j=0;j<1400;j++){
       const x=rand()*1600,y=h(x)+2,k=(rand()**4*26+2)*(i-1)*.74;
       c.beginPath();c.moveTo(x,y-k);
       for(let side of [1,-1]){
         for(let f=1;f<14;f++){
           let u=(side===1?f:14-f)/13;
           c.lineTo(x+side*k*u*(.069+.16*rand()),y-k*(1-u));
           c.lineTo(x+side*k*u*.06,y-k*(1-u+.05))
         }
         if(side===1)c.lineTo(x,y+3)
       }
       c.fill()
     }
   }
 }
 function make(){
   if(plates)return;
   plates=[plate(1600,900,sky),plate(1600,900,horizon),plate(1280,720,c=>{
     const g=c.createRadialGradient(640,345,212,640,345,746);
     g.addColorStop(0,'#02091200');g.addColorStop(.72,'#02081833');g.addColorStop(1,'#010510d9');
     c.fillStyle=g;c.fillRect(0,0,1280,720);
     c.fillStyle='#ffe4bc10';for(let i=0;i<105000;i++)c.fillRect(rand()*1280,rand()*720,.8,.8)
   })]
 }
 // Blocking in bars from the opening downbeat. Each point directs a
 // cubic segment. Camera and animal have independent curves.
 const camera=[
 [0,925,353,270],[4,872,364,308],[8,818,356,311],[11,678,388,331],[15,445,323,261],
 [19,294,388,388],[23,400,434,414],[26,571,362,277],[31,803,366,266],[32.3,850,356,271],
 [36,1084,270,585],[40,940,100,718],[43,538,23,766],[46,474,259,522],
 [48,540,354,363],[51,531,352,335],[53,429,347,300],[56,294,363,231],
 [60,455,385,251],[64,683,342,203],[66,641,329,175],[69,569,345,239],[72,633,352,289],
 [74,655,354,273],[78,822,351,247],[80,862,354,246],[82,862,354,246]];
 const flight=[
 [0,219,505,96,.8],[2.2,129,441,95,.2],[3.8,196,421,114,1],[5,403,282,158,.59],
 [5.9,509,288,139,2],[7,407,427,172,-.45],[8,450,201,191,.52],[9.6,676,136,156,1.4],
 [10.6,820,257,234,1.94],[11.7,898,512,210,2.33],[13,1077,339,296,.26],
 [14.4,964,233,268,-1.05],[15.8,857,368,312,-.53],[16.9,815,307,446,-.36],
 [18.5,794,329,488,.22],[20.5,875,247,384,.38],[22.5,1068,326,169,1.62],
 [24,926,491,185,-1.9],[25,788,423,174,-.77],[26,740,231,140,-.9],[27.5,487,142,108,-1.77],
 [28.7,245,365,155,-2.4],[29.5,357,495,177,1.97],[30.8,484,330,167,.13],[31.8,375,298,234,-.5],
 [32.6,311,217,176,-.46],[34,208,293,205,-.38],[35.4,391,227,230,1.29],
 [36.3,590,363,200,1.74],[37.5,459,455,254,-1.52],[38.8,350,374,306,.14],
 [40.3,188,225,276,-1],[41.7,224,443,200,2.5],[42.5,474,517,164,1.39],
 [44,834,357,116,.88],[44.8,994,385,148,1.73],[46,853,305,190,-1],
 [47,680,366,142,-1.72],[47.9,541,371,96,-.14],[49,539,361,96,0],[50.7,536,357,113,-.06],
 [51.8,560,298,117,.28],[53,786,246,219,1.2],[54.7,963,349,368,.18],[56.5,890,256,319,-.65],
 [57.6,734,372,180,-1.83],[59,483,496,119,-1.33],[61,206,403,165,-.28],
 [62.5,334,194,172,.58],[64.2,638,214,142,1.92],[65.25,642,317,105,0],
 [67,632,310,242,0],[68.8,721,243,211,.56],[70.3,940,264,236,1.07],[71.5,1010,415,205,1.97],
 [73,871,501,130,-1.74],[74,672,466,138,-1.06],[75,502,283,178,-.61],
 [77,314,301,262,.03],[78.7,508,383,186,1.05],[79.85,621,355,109,1.57],[82,621,355,109,1.57]];
 function position(a,t){
   let j=0;while(j+2<a.length&&t>a[j+1][0])j++;
   const p=a[max(0,j-1)],q=a[j],r=a[j+1],v=a[min(j+2,a.length-1)],d=r[0]-q[0],u=clamp((t-q[0])/d);
   return q.slice(1).map((y,h)=>{
     const k=h+1;
     if(h===3)return y+atan2(sin(r[k]-y),cos(r[k]-y))*s(u);
     return mix(y,r[k],s(u))+u*(1-u)*d*((1-u)*(r[k]-p[k])/(r[0]-p[0])-u*(v[k]-y)/(v[0]-q[0]))
   })
 }
 function loc(b){
   let [x,y,w,a]=position(flight,b);
   const lively=span(b,0,4)*(1-span(b,46,48)+span(b,51,53))*(1-span(b,64,65)+span(b,67,69))*(1-span(b,79,80));
   return [x+20*lively*sin(b*4.7),y+18*lively*sin(4*b+.51)+5*lively*sin(8*b),w,a+.21*lively*sin(b*4.1),lively]
 }
 const last=(a,t)=>{let l=-1,r=a.length;while(r-l>1){const j=(l+r)>>1;if(a[j]<=t)l=j;else r=j}return l};
 function bars(t,p){
   const a=p.clock,j=max(0,min(a.length-2,last(a,t)));
   return (j+(t-a[j])/(a[j+1]-a[j]))/6
 }
 const cool='131,243,228',warm='255,176,73';
 function twinkle(c,x,y,r,fade,white){
   c.save();c.globalAlpha*=fade;
   const tint=white?'#b4f3ff':'#ffca78';
   rule(c,x-2.5*r,y,x+2.5*r,y,tint,.45);
   rule(c,x,y-3.1*r,x,y+3.1*r,tint,.54);
   dot(c,x,y,.58*r,'#fffede');c.restore()
 }
 function anatomy(c,x,y,r,b,step,lux){
   c.save();c.translate(x,y);c.scale(r/500,r/500);
   for(const n of [513,519,578,630,638,815])hoop(c,0,0,n,'#ffd38b53',1.1);
   c.rotate(b*.0076);
   for(let j=0;j<12;j++){
     c.rotate(PI/6);
     rule(c,0,491,0,850,'#cfa36968',.8);
     hoop(c,0,578,10,'#f1ac69ac',1.5);dot(c,0,578,2.5,'#ffcb75');
     rule(c,0,638,8,664,'#ffe4a989',.9);rule(c,0,638,-8,664,'#ffe4a989',.9)
   }
   c.rotate(-step*.023);
   for(let j=0;j<72;j++){
     c.rotate(TAU/72);rule(c,0,524,0,j%3?532:551,'#b6d9bd8c',1);
     if(j%6===0)dot(c,0,630,4+3*lux,'#efa146')
   }
   c.restore()
 }
 function sparks(c,t,p,now,pos,r,mode){
   // Each spark belongs to a real onset. The two lower parts go
   // counterclockwise. Radius records elapsed time since the attack.
   for(let k=now;k>=0;k--){
     const [on,off,midi,v,,,,,,i]=p.notes[k],age=t-on;
     if(age>6)break;
     if(i<2&&mode==='clock'||i>1&&mode==='moth')continue;
     const a=midi/12*TAU-PI*.5+(i%2?-1:1)*age*.17;
     const d=r*(.99+.037*age)+age*(17+i*4);
     const x=pos[0]+d*cos(a),y=pos[1]+d*sin(a);
     c.save();c.globalAlpha=exp(-age*.52);
     const colour=i<2?'#b0fff6':'#ffda79';
     hoop(c,pos[0],pos[1],d,colour,.91,a-.016,a+.016);
     halo(c,x,y,27,i<2?cool:warm,.66);
     twinkle(c,x,y,v*.085,.96,i<2);c.restore()
   }
 }
 function trail(c,b,mode){
   if(mode==='clock'||b<3.5)return;
   for(let strand=-1;strand<=1;strand++){
     c.beginPath();
     for(let j=0;j<60;j++){
       const u=j/59,d=u*min(2.3,b-3.5),[x,y,w,a]=loc(b-d);
       const r=u*(12*sin(d*5+strand)+7*strand);
       const X=x+r*cos(a),Y=y+r*sin(a);
       if(!j)c.moveTo(X,Y);else c.lineTo(X,Y)
     }
     c.strokeStyle=strand?'#9efaf531':'#bcfff576';c.lineWidth=strand?.65:1.18;c.stroke()
   }
   c.save();
   for(let j=0;j<78;j++){
     let u=(j/78+b*.78)%1,d=u*min(2.4,b-3.5),[x,y]=loc(b-d),n=embers[j];
     c.globalAlpha=(1-u)*(.67+.28*cos(23*u+n[3]));
     dot(c,x+sin(n[0])*42*u,y+cos(n[1])*41*u+u*24,n[2]*.6,'#b4ffff')
   }
   c.restore()
 }
 function bloom(c,b,t){
   if(b<65.32||b>74)return;
   // On the single highest note, the specks break open into a little swarm.
   for(let j=1;j<=68;j++){
     const n=embers[j],u=(b-65.32-j*.011)/(3.5+2*n[2]);
     if(u<=0||u>=1)continue;
     const d=(146+520*sqrt(u))*u,a=n[3]+.56*sin(n[2]*u+t*.3);
     const x=640+d*cos(a)*1.39,y=320+d*sin(a)-120*u;
     const size=(.62+u)*n[2]*(1.7+1.6*cos(t*8+n[3]));
     c.save();c.translate(x,y);c.rotate(a+PI/2);
     c.globalAlpha=(1-s(u))*.88;
     c.fillStyle=j%2?'#ffffd1':'#dbfff3';
     for(let i of [-1,1]){
       c.scale(-1,1);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(0,-size,2*size,-size,size,.05*size);
       c.quadraticCurveTo(size,1.1*size,0,.13*size);c.fill()
     }
     c.restore()
   }
 }
 function caption(c,b,t){
   if(b>=3.83)return;
   c.save();c.globalAlpha=1-span(b,2.7,3.83);
   halo(c,329,342,515,'0,7,20',.78);
   c.textAlign='center';c.fillStyle='#f8e9c9';
   c.font='77px Book';c.fillText('The Clock',329,300);
   c.font='italic 44px Slant';c.fillStyle='#b2e6dd';c.fillText('and the',327,360);
   c.font='88px Book';c.fillStyle='#fff3d9';c.fillText('Moth',329,445);
   for(let i of [-1,1])rule(c,329+i*90,347,329+i*162,347,'#dab476',1);
   for(let k of [190,495]){
     hoop(c,329,k,5,'#ead59a',1);dot(c,329,k,1.8,'#ffe6ba');
     rule(c,322,k,288,k,'#b99864',.85);rule(c,336,k,370,k,'#b99864',.85)
   }
   c.restore()
 }
 let onset;
 function paint(c,t,p,mode='both'){
   make();
   if(!onset||onset.length!==p.notes.length)onset=p.notes.map(n=>n[0]);
   const b=bars(t,p),phase=t/p.seconds,now=last(onset,t);
   let hp=0,sp=0;
   for(let i=now;i>=0;i--){
     const n=p.notes[i],age=t-n[0];if(age>2)break;
     if(n[9]>=2)hp=max(hp,exp(-6*age)*n[3]/65);else sp=max(sp,exp(-3*age)*n[3]/75)
   }
   if(mode==='clock')sp=0;if(mode==='moth')hp=0;
   const [x,y,r]=position(camera,b),[u,v,w,a,lively]=loc(b);
   const pause=span(b,47,48)-span(b,52,54),night=span(b,32,44)-span(b,52,62);
   const flare=span(b,61,65.4)-span(b,66.5,73),sun=span(b,56,66)-.5*span(b,69,80);
   const beat=2*(min(b,48)+max(0,min(b,80)-52)),light=(.4+.34*sp+.28*hp+.28*flare)*(1-.93*pause);
   c.save();
   const X=-168+94*cos(.09*b),Y=-94+45*sin(.12*b);
   c.drawImage(plates[0],X,Y);
   for(const [sx,sy,r0,k,white]of stars)twinkle(c,sx+X,sy+Y,r0*(1+.2*sin(k+t)),.65+.28*cos(k*10+t*1.65),white);
   c.fillStyle='rgba(6,3,28,'+(.38*night)+')';c.fillRect(0,0,1280,720);
   if(sun>0){
     halo(c,640,558,1170,'255,132,60',.84*sun);
     halo(c,369,580,720,'253,192,119',sun*.56);
     halo(c,1035,400,716,'226,115,80',sun*.64)
   }
   c.drawImage(plates[1],-155+105*sin(.068*b),-39+17*cos(.09*b));
   c.save();c.globalAlpha=mode==='moth'?.19:1;
   halo(c,x,y,1.8*r+170,'253,158,62',.23*light+.18*flare);
   anatomy(c,x,y,r,b,beat,light);
   c.save();c.translate(x,y);c.scale(r/500,r/500);
   Clockwork(c,{t,beat,pulse:hp,light,phase});c.restore();
   c.restore();
   if(pause>.01)halo(c,x,y,r*1.6,'0,13,28',.84*pause);
   sparks(c,t,p,now,[x,y],r,mode);
   for(let j=0;j<embers.length;j++){
     const [a0,b0,k,n]=embers[j],x=(a0+t*k*3)%1450-80,y=(b0+9000-t*5*k+sin(n+t*.7)*7)%850-70;
     c.globalAlpha=.16+.14*cos(t*k+n)+.17*flare;
     dot(c,x,y,.52*k,'#ffdda6')
   }
   c.globalAlpha=1;
   const wing=mode==='clock'?.18:1;
   trail(c,b,mode);
   if(flare>.01){
     c.save();c.globalCompositeOperation='screen';
     halo(c,642,330,950,'255,200,114',flare*.84);
     for(let j=0;j<108;j++){
       let angle=j*TAU/108+.05*t,l=420+221*cos(j*87+t*.51);
       rule(c,641,331,641+l*cos(angle),331+l*sin(angle),'rgba(255,211,139,'+flare*.19+')',.89)
     }
     c.restore();if(mode!=='clock')bloom(c,b,t)
   }
   const start=span(b,2.95,4.15);
   const air=start*wing;
   const proximity=span(b,47,48)-span(b,51,52);
   if(air>0&&mode!=='bare'){
     c.save();c.globalAlpha=air;
     const lamp=.18+.23*sp+.26*proximity;
     halo(c,u,v,w*.84,'94,230,218',lamp);
     if(proximity>.01)halo(c,u,v,241,'141,238,232',.64*proximity);
     c.translate(u,v);c.rotate(a);c.scale(w/400,w/400);
     const flaps=(b*2.5+.21*sin(b*2.5)+.093*sin(b*9))*(1);
     const rest=span(b,47.3,47.99)-span(b,51.4,52.1)+span(b,65,65.5)-span(b,66.2,67.3)+span(b,79,79.95);
     const f=(1-rest)*(.5-.5*cos(flaps*TAU))+rest*(.03+.024*sin(t*2.1));
     Moth(c,{t,bank:lively*.53*sin(b*3.17),flap:Math.acos(1-2*clamp(f))/TAU,glow:.49+.28*flare,pulse:sp,phase});c.restore()
   }
   c.drawImage(plates[2],0,0);caption(c,b,t);
   c.restore()
 }
 paint.prepare=async Image=>{
   make();if(!Image)return;
   plates=await Promise.all(plates.map(async p=>{const img=new Image();img.src=p.toBuffer('image/png');await img.decode();return img}))
 };
 paint.bars=bars;
 return paint
})();
