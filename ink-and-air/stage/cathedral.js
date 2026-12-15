// The two causeways. Written for XVI, An Wasserflüssen Babylon.
// The transverse arches and masonry use a common world coordinate system.
// The two bass voices cast parallel paths out of the waters. The manuals
// illuminate successive lights in the west window. Every shot is seekable.
function cathedral(){
 const canon = no===16&&!pre, quiet = canon ? ease((q-153.78)/.72)*(1-ease((q-155.83)/.88)) : 0;
 const finals = canon ? ease((q-225)/24) : ease((q/m.end-.75)/.16);
 const major = canon ? ease((q-261)/8) : ease((q/m.end-.91)/.08);
 const echo = canon ? ease((q-69)/12)*(1-ease((q-88)/11)) : 0;
 const swell=lim(glow.reduce((a,b,i)=>a+b*pin(i),0)/3.7);
 const passage=lim(q/m.end),air=ed==='air';
 const colors=air?['#fff2aa','#79ecfa','#ff9e71','#8ef6ff','#ffbd64']:['#fff1ce','#a9caff','#ffac98','#c1b6ff','#ffcc9b'];
 const light='#fff4d4', brass='#dbad78', blue='#8fc9eb', dark='#050e1b';
 function paint(c,opacity=1){g.globalAlpha=lim(opacity);g.fillStyle=c;g.fill()}
 function box(x,y,w,h,c,a=1){g.globalAlpha=lim(a);g.fillStyle=c;g.fillRect(x,y,w,h)}
 function grad(x,y,w,h,...stops){const a=g.createLinearGradient(x,y,x+w,y+h);stops.forEach((s,i)=>a.addColorStop(i/(stops.length-1),s));return a}
 function poly(pts,c,a=1){g.beginPath();for(let j=0;j<pts.length;j++){if(j)g.lineTo(...pts[j]);else g.moveTo(...pts[j])}g.closePath();paint(c,a)}
 // Only static textures are cached. The surfaces use the same Canvas API
 // in the browser and in the offline renderer.
 function texture(w,h,draw){
  let surface;
  if(typeof OffscreenCanvas!=='undefined')surface=new OffscreenCanvas(w,h);
  else {
   if(typeof document!=='undefined')surface=document.createElement('canvas');
   if(!surface||!surface.getContext)surface=new g.canvas.constructor(w,h);
   else{surface.width=w;surface.height=h}
  }
  const from=g;
  try{g=surface.getContext('2d');g.lineJoin='round';g.lineCap='round';draw()}
  finally{g=from}
  return surface.transferToImageBitmap ? surface.transferToImageBitmap() : surface
 }
 function makeStone(){
  // One half of the nave, front face. The underside has several recessed
  // layers of stone, each picking up a little of the light from the apse.
  const portal=texture(816,1584,()=>{
   g.scale(66,66);g.translate(0,24);g.scale(1,-1);
   function arch(h,c,w,a=1){
    g.beginPath();g.moveTo(9+h,0);g.lineTo(9+h,11.1);
    g.bezierCurveTo(9+h,15.7+h*.2,6.8+h*.85,19+h,0,21.72+h);stroke(c,w,a)
   }
   arch(.6,'#050c18',2.85);
   for(const [h,c,w] of [[1.8,'#253343',.1],[1.56,'#102239',.35],[1.3,'#090f1c',.2],[1,'#243145',.32],[.86,'#4a4f54',.025],[.69,'#0e1c2c',.28],[.44,'#2f3845',.115],[.18,'#172335',.36],[.11,'#293749',.16],[-.17,'#081320',.39],[-.35,'#655340',.04],[-.41,'#243345',.11],[-.54,'#405367',.11],[-.62,'#1f3955',.045],[-.71,'#6d8490',.045],[-.77,'#c29b6f',.03]])arch(h,c,w);
   // Radial joints between mouldings.
   function arc(u,h){return [(9+h)*(1-3*u*u+2*u*u*u)+(6.8+h*.85)*3*u*u*(1-u),
    11.1*(1-u)**3+(15.7+h*.2)*3*u*(1-u)**2+(19+h)*3*u*u*(1-u)+(21.72+h)*u*u*u]}
   for(let j=1;j<27;j++){let u=j/27;seg(...arc(u,-.45),...arc(u,1.79),dark,.62,.026);diamond(...arc(u,.44),.064,.043,brass,.66)}
   for(let j=0;j<100;j++){let u=j/100;point(...arc(u,.74),.025,blue,.45)}
   for(let s of [0,1,2]){
    let x=[8.22,8.89,10.15][s],w=[.82,1.54,.87][s];
    let col=grad(x,0,w,0,'#303746','#1f2f43','#101e31','#081322','#060d1a','#121d2c','#050c18');
    box(x,0,w,11.15,col);
    box(x,0,.036,11.15,brass,.72);
    box(x+.056,0,.095,11.15,blue,.19);
    box(x+.17,0,.031,11.15,blue,.5);
    for(let j=1;j<14;j++){
     let y=j*.855;
     box(x,y,w,.022,dark,.48);box(x,y+.022,w,.016,blue,.09)
    }
    for(let j=0;j<9;j++){
     let u=x+.05+j*.109*w;
     box(u,.3,.012,10.5,blue,.05+noise(j)*.08)
    }
   }
   // Triple capitals and plinths. Insets and flecks break up the outlines.
   for(let side=0;side<2;side++){
    let y=side?11.2:0;
    for(let j=0;j<11;j++){
     let w=.48*(1-j/10)+.13*C(j*1.87),x=8.16-w;
     box(x,y,3.12+2*w,.095,grad(x,0,3,0,'#3b4150','#162439','#081120','#152034','#081120'));
     box(x,y+.066,3.12+2*w,.033,'#080f1f');
     box(x,y,1.29,.016,j%2?blue:brass,.47);y+=(side?-1:1)*.102
    }
    if(side)for(let j=0;j<19;j++){
     let x=8.17+.154*j;
     diamond(x,10.67,.31,.075,'#424448',.51);seg(x,10.43,x,10.87,brass,j<7?.42:.1,.012)
    }
   }
   for(let j=0;j<2800;j++)box(8.27+noise(j+110)*2.62,noise(j+881)*10.8,.012,.015+noise(j+987)*.06,j%3?dark:light,j%3?.26:.08)
  });
  return portal
 }
 function makeRose(){
  // Individual chips of glass, cut by a twelve-sector compass construction.
  const rose=texture(1260,1260,()=>{
   g.translate(630,630);
   const colours=['#0c214e','#062e88','#009bcc','#29c8fa','#f8efcc','#ffc35a','#ff6734','#d21841','#87073b','#261978','#21378a'];
   point(0,0,611,dark);
   for(let n=0;n<28;n++){
    let r=35+n*19,count=12*(1+F(n/2)),step=T/count;
    for(let j=0;j<count;j++){
     let a=j*step+(.02*(n%2)),b=a+step;
     let phase=C(12*(a+.5*step)),sz=(.52+.48*phase);
     let mid=M(0,1-A((r-329)/244));
     let p=lim((1-mid)*.1+mid*sz+.24*noise(131*j+n*6));
     let k=F((13+11*(1-p)+2.2*C(r*.058)+3*noise(n*167+j))%11);
     let r1=r+18;
     poly([[r*C(a),r*S(a)],[r1*C(a),r1*S(a)],[r1*C(b),r1*S(b)],[r*C(b),r*S(b)]],colours[k],.6+.4*noise(n*46+j))
    }
   }
   function rim(r){ring(0,0,r,dark,1,18);ring(0,0,r,brass,.62,3);ring(0,0,r-7,blue,.66,1.2)}
   for(let j=0;j<12;j++){
    g.save();g.rotate(T*j/12);
    // Lancelike compartment with a trefoil and a little amber rondel.
    for(let k of [-1,1]){
     for(let [w,c,a] of [[20,dark,1],[4,brass,.7],[1,light,.6]])bez(100,0,253,57*k,398,177*k,509,0,c,a,w);
     bez(152,0,243,24*k,392,114*k,473,0,dark,.82,6);
     ring(305,39*k,35,dark,1,11);ring(305,39*k,35,brass,.88,2);
     diamond(195,k*14,5,25,light,.68,k*.24)
    }
    for(let i=0;i<4;i++){let r=40-5*i;ring(394,0,r,i%2?brass:dark,i%2?.91:1,i%2?1.8:11)}
    diamond(394,0,12,21,'#ffe1a2',.9);
    ring(260,0,36,dark,1,8);ring(260,0,36,brass,.73,1.7);point(260,0,10,light,.89);
    g.rotate(PI/12);
    point(458,0,64,dark);
    for(let k=0;k<6;k++){g.save();g.translate(458,0);g.rotate(k*T/6);point(34,0,16,colours[2+k%4]);ring(34,0,16,brass,.66,2);g.restore()}
    ring(458,0,57,brass,.85,3);point(458,0,10,'#f0ce9f');
    g.restore()
   }
   for(let j=0;j<48;j++){
    g.save();g.rotate(j*T/48);
    point(544,0,18,j%2?'#8fc8d4':'#efa46d',.87);ring(544,0,20,dark,1,7);
    diamond(544,0,11,8,light,.68);g.restore()
   }
   for(let r of [86,117,521,571])rim(r);
   for(let j=0;j<7;j++)ring(0,0,580+j*6,j%3==0?brass:blue,j%3?.34:.78,j%3?1:2);
   point(0,0,62,light);haze(0,0,224,'#ffb767',.81)
  });
  return rose
 }
 function makeApse(){
  return texture(1200,1440,()=>{
   g.translate(600,1440);g.scale(60,-60);
   box(-10,0,20,24,grad(-10,0,20,0,'#0d1c2a','#192843','#1a354f','#192843','#0d1c2a'));
   for(let j=0;j<5500;j++){
    let x=noise(57+j)*20-10,y=noise(987+j)*24;
    box(x,y,.075,.03,dark,.22)
   }
   // A screen of turned pipes in front of the apse.
   for(let j=-28;j<=28;j++){
    let x=j*.274,w=.235;
    let h=4.05+1.95*pow(A(C(j*.297)),1.28)+5*pow(A(x/7.7),5);
    box(x-w/2,1.14,w,h-1.14,grad(x-w/2,0,w,0,'#162a3b','#d4b792','#62524a','#1d3042','#080e1d'));
    box(x-w/2,1.14,w,h-1.14,grad(0,1.24,0,h,'#071424cc','#162c4244','#09132277'));
    for(let v of [2.1,2.35,h-.092])box(x-w/2,v,w,.048,'#cca46e',.8);
    box(x-w/2,2.27,w,.13,dark);
    poly([[x-.13,h],[x,h+.26],[x+.13,h]],brass,.77)
   }
   for(let j=0;j<9;j++){box(j*.11-8.45,j*.133,16.9-j*.22,.126,dark);box(j*.11-8.45,j*.133+.09,16.9-j*.22,.028,brass,.38)}
   for(let j=0;j<10;j++)ring(0,13.4,5.67+j*.087,j%3?brass:dark,j%3?.34:1,j%3?.02:.16);
   for(let j=0;j<168;j++){
    let a=T*j/168;
    diamond(6.22*C(a),13.4+6.22*S(a),.07,.12,j%4?blue:brass,j%4?.51:.87,a)
   }
  })
 }
 if(!cathedral.assets)cathedral.assets={stone:makeStone(),rose:makeRose(),apse:makeApse()};
 const {stone,rose:glass,apse}=cathedral.assets;
 const advance=ease((passage-.075)/.79);
 // In the manuals-only echo the pedal paths vanish and we approach the glass.
 // The BWV 542 visit is an accelerated movement through the same nave.
 const visit=canon?ease((q-223)/8)*(1-ease((q-232)/9)):0;
 const flank=43.8-11*advance+3*C(.056*q)-3.3*finals+9*major;
 const distance=flank/M(1,1+echo*2.4+visit*.32);
 const f=878+35*S(.036*q), eye=mix(5.15+1.56*S(q*.059-.48)+finals*.84,13.1,echo);
 const dx=(2.75*S(.043*q)+.8*S(.1*q)+echo*1.6)*(1-.84*finals)*(1-.84*echo);
 const floor=mix(535+28*S(.05*q)+54*finals+67*visit,403+13.4*f/distance,echo), vanX=720+dx*f/distance+.6*dx*10, vanY=floor-eye*f/distance;
 const zmap=(x,y,z)=>[vanX+(x-dx)*f/z,vanY+(eye-y)*f/z];
 const sc=f/distance,[xc,yc]=zmap(0,13.4,distance),radius=5.65*sc;
 function stamp(im,x,y,w,h,opacity=1){g.globalAlpha=lim(opacity);g.drawImage(im,x,y,w,h)}
 g.save();
 box(0,0,W,H,grad(0,0,0,H,'#06111e','#172b3d','#0d182b'));
 stamp(apse,xc-sc*10,floor-sc*24,sc*20,sc*24);
 function portal(z){
   const u=f/z;let [x,y]=zmap(0,0,z);
   for(let s of [-1,1]){
    if(y-11*u<0&&(s<0?x-u*7.6<0:x+u*7.6>W))continue;
    g.save();g.translate(x,y);g.scale(s,1);
    stamp(stone,0,-24*u,u*816/66,24*u);g.restore()
   }
 }
 // Project the space between successive transverse arches, including
 // mullions, ribs, the triforium, rose-coloured clerestories and ledges.
 function bay(z1,z2,s){
  const pt=(u,y,x=9.77)=>zmap(s*x,y,z1-(z1-z2)*u);
  const panel=(u,w,y,h,c,a=1,x=9.77)=>poly([pt(u,y,x),pt(u+w,y,x),pt(u+w,y+h,x),pt(u,y+h,x)],c,a);
  let [xx]=pt(0,0,9);if((xx<0&&s<0)||(xx>W&&s>0))return;
  const wall=grad(0,0,0,H,'#050d19','#142339','#0a1526','#10192c');
  panel(0,1,0,24,wall);
  for(let y of [1.2,2.23,9.46,10.52,11.4]){
    panel(0,1,y,.2,dark,.8);seg(...pt(0,y),...pt(1,y),brass,.24)
  }
  for(let j=0;j<5;j++){
    let u=.020+j*.196,h=.18,bot=3.1;
    const edge=pt(u,0)[0];
    if((edge<0&&s<0)||(edge>W&&s>0))break;
    let owner=(j+(s>0?1:0))%v,act=.18+glow[owner]*pin(owner)*.2+.21*finals;
    let h0=8.13-.46*A(j-2);
    const pts=[pt(u,bot),pt(u,h0),pt(u+.032,h0+.52),pt(u+h*.5,h0+.99),pt(u+h-.032,h0+.52),pt(u+h,h0),pt(u+h,bot)];
    poly(pts,dark);stroke(blue,1,.26);
    for(let k=0;k<3;k++){
     let u1=u+.02+k*.052;
     const a=pt(u1,bot+.13),b=pt(u1,h0),hh=h0-bot;
     let shine=grad(...a,0,b[1]-a[1],...(s>0?['#101749','#1466a5','#65c8eb','#ffe49d']:['#16205b','#974c58','#ff9567','#ffde69']));
     panel(u1,.041,bot+.13,hh-.15,shine,act+.28);
     panel(u1,.041,bot+hh*.71,.31,j%2?blue:brass,.9)
    }
    for(let k=1;k<8;k++)seg(...pt(u,bot+.56*k),...pt(u+h,bot+.56*k),dark,.78,1.3);
    const a=pt(u+h/2,h0+.29);
    point(...a,.105*f/z1,brass,.73);ring(...a,.155*f/z1,blue,.58);
    panel(u,.15,11.68,5.11,blue,.29);
    for(let k=0;k<4;k++)panel(u+.035*k,.01,11.68,5.11,dark,.61)
  }
  for(let j=0;j<8;j++)seg(...pt(0,11.3+j*.39,9.7-j*.075),...pt(1,11.3+j*.39,9.7-j*.075),blue,.14);
 }
 for(let z=distance;z>4;z-=6.6){
   for(let s of [-1,1])bay(z,M(2,z-6.6),s);
   portal(z)
 }
 stamp(glass,xc-radius,yc-radius,radius*2,radius*2);
 g.globalCompositeOperation='lighter';
 haze(xc,yc,radius*1.85,blue,(.22+.18*swell)*(1-echo*.85));haze(xc,yc,1.4*radius,'#ffc683',major*.42+.06);
 g.globalCompositeOperation='source-over';
 // Light is retained in the glowing panes after the fingers move on.
 // Each semitone owns a spoke of the glass. One orbit per manual, stepwise
 // travel follows the actual melody, including which way the melody turns.
 const manuals=N(4,M(1,v-(canon?2:1))),hue=i=>colors[i%colors.length];
 const wake=Array.from({length:v},(_,i)=>m.lines[i].filter(e=>e[0]<=t&&e[1]>t-7));
 const sun=air?'#ffc574':'#ffce89';
 const darken=air?'#070c22':'#171225';
 g.globalCompositeOperation='lighter';
 for(let i=0;i<manuals;i++){
   const c=hue(i),trail=wake[i],r=radius*(.757-.173*i+.06);
   for(let j=0;j<trail.length;j++){
    const e=trail[j],age=t-e[0],f0=pin(i)*X(-M(0,t-e[1])*.94),a=T*(e[2]-7)/12-PI/2;
    if(f0<.009)continue;
    const x=xc+C(a)*r,y=yc+S(a)*r;
    let k=j===trail.length-1?1:.42;
    const pitch=lim(e[2]-lo,0,56);
    let u=xc+(pitch-28)*.274*sc,h=4.05+1.95*pow(A(C((pitch-28)*.297)),1.28)+5*pow(A((pitch-28)*.274/7.7),5);
    const pipe=floor-h*sc;
    box(u-.117*sc,pipe,.234*sc,(h-1.17)*sc,grad(u,pipe,0,sc*h,c,c+'00'),.59*f0);
    haze(u,pipe,.81*sc,c,f0*.51);
    haze(x,y,sc*(1.5+.65*k),c,.48*f0*k);
    ring(xc,yc,r,c,.7*f0,sc*.07,a-.12,a+.12);
    diamond(x,y,.25*sc,.12*sc,c,.64*f0,a);
    if(j+1===trail.length&&f0>.1){
      let prev=trail[j-1],move=ease(age/.156);
      let b=prev?a+(prev[2]-e[2])*T/12*(1-move):a;
      spark(xc+C(b)*r,yc+S(b)*r,sc*(.11+.23*glow[i]),c,f0);
      ring(xc,yc,r,c,.21*f0,1);
      if(echo>.012){
        let q0=[];
        for(let k=0;k<=6;k++){
          let prev=trail[j-k];if(!prev)break;
          let a0=T*(prev[2]-7)/12-PI/2,br=pin(i)*X((prev[0]-t)*.58);
          let x1=xc+C(a0)*(r-k*4),y1=yc+S(a0)*(r-k*4);
          if(k){
            let [x0,y0]=q0;
            seg(x0,y0,x1,y1,c,echo*br,.045*sc);
            ring(x1,y1,.21*sc,c,echo*br,2)
          }
          q0=[x1,y1]
        }
      }
      ring(x,y,sc*(.18+age*.84),c,.46*f0*X(-age*1.32),1.3)
    }
   }
 }
 g.globalCompositeOperation='source-over';
 // Perspective on the flooded nave. Side-wall reflections and the pool
 // of coloured light under the rose are broken into horizontal facets.
 function water(){
  if(floor>=H+4)return;
  const rho=(x,z)=>vanY+eye*(x-vanX)/(z-dx);
  let baseLeft=rho(0,-8.52),baseRight=rho(W,8.52);
  g.save();
  g.beginPath();g.moveTo(0,baseLeft);g.lineTo(xc-sc*8.52,floor);g.lineTo(xc+sc*8.52,floor);g.lineTo(W,baseRight);g.lineTo(W,H);g.lineTo(0,H);g.closePath();g.clip();
  box(0,floor-2,W,H-floor+3,grad(0,floor,0,H-floor,'#11263b','#0c1b2e','#061221'));
  for(let z=distance;z>5;z-=6.6){
   for(let s of [-1,1]){
    let [x,y]=zmap(8.46*s,0,z),[u]=zmap(11.12*s,0,z);
    let [x1,y1]=zmap(8.46*s,0,M(2,z-6.6));
    let shade=grad(0,y,0,220,'#060b15','#050c19cc','#060b1700');
    poly([[x,y],[u,y],[u,H],[x,H]],shade);
    let a=(u+x1)*.5,w=(x1-u)*.55;
    box(a-w*.5,y1-.46*(y1-y),w,H,grad(0,y,0,247,brass+'88',blue+'55',blue+'00'),.41)
   }
  }
  const patch=grad(xc-radius,floor,2*radius,0,'#28476c00','#5a8ba9','#ffbe7d','#5a8ba9','#28476c00');
  box(xc-radius,floor,radius*2,H-floor,patch,.22+finals*.18+.15*major);
  for(let j=0;j<430;j++){
   let u=noise(j*2+130),d=u*u*(H-floor+4),x=1440*noise(j+934);
   let y=floor+d+1.56*u*S(t*1.44+x*.048+j);
   let alpha=.18+.15*S(j+t*1.16+d);
   let col=j%3===0?dark:j%7?blue:sun;
   box(x,y,(8+noise(j+435)*49)*(.3+u),.6+u,col,alpha*(j%3===0?1.3:.39))
  }
  for(let j=0;j<168;j++){
   let jj=j*2.033,dy=(H-floor)*noise(j+231),s=floor+dy,
     x=xc+Math.pow(noise(j+22),2)*radius*S(jj)*(.73+dy/230)+10*S(.89*t+.21*dy),
     d=.11+.22*(1+S(t*1.31+jj));
   box(x,s,3+noise(j+76)*28,1.12,j%3?sun:light,d*(.43+.67*finals))
  }
  g.restore()
 }
 water();
 // Fan of light from the clerestory. Dust stays at a fixed depth as the
 // camera passes, each mote turned bright for an instant by the shaft.
 const shaft=echo+finals*.57+major*.38;
 g.globalCompositeOperation='lighter';
 // As the reed is struck, a thin line of light runs out along the vault.
 // Every arch is lit by its own arrivals, including the delayed second
 // pedal. Breaking the pillars up by depth keeps the side aisles dark.
 function vault(){
  const ghosts=[];
  for(let i=0;i<v;i++){
   const row=wake[i];
   for(let e of row){
    let age=t-e[0];
    if(age>2.1||i<manuals&&!e[7]&&e[6]<.79)continue;
    let loud=pin(i)*lim(e[3]/93);
    if(loud>.03)ghosts.push([age,i,loud])
   }
  }
  for(let z=distance;z>4;z-=6.6){
   const u=f/z,[x,y]=zmap(0,0,z);
   let s0=0,s1=0;
   for(let [age,i,loud] of ghosts){
    let d=age-(distance-z)*.038,amp=loud*X(-d*d*7.2);
    if(i<manuals){s0+=amp*.48;s1+=amp*.48}
    else if(i===4)s0+=amp;else s1+=amp
   }
   for(let sign of [-1,1]){
    let a=lim(sign<0?s0:s1),c=sign<0?sun:blue;
    if(a<.016)continue;
    let col=x+sign*8.32*u;
    if((col<0||col>1440)&&y-11*u<0)continue;
    const path=()=>{
     g.beginPath();g.moveTo(col,y-.7*u);g.lineTo(col,y-11.1*u);
     g.bezierCurveTo(col,y-15.58*u,x+sign*6.24*u,y-18.31*u,x,y-21.04*u)
    };
    path();stroke(c,u*.064,.76*a);stroke(c,u*.39,.158*a);
    if(col>-127&&col<1567){
     let step=u*1.58;
     haze(col,y-10.78*u,step,c,.25*a);haze(col,y-.82*u,step,c,.24*a)
    }
   }
  }
 }
 vault()

 for(let s of [-1,1]){
   let a=720+s*(638+73*S(.022*q)),p=vanX-s*(80+75*C(.035*q)),y0=floor+95;
   let shade=grad(0,0,0,y0,s>0?blue:sun,s>0?'#69c6e9':'#ff8951','#93663900');
   for(let j=0;j<17;j++){
    let e=19*j,w=8+59*noise(j*24+s);
    let x=a+s*e,u=p+s*(e*.85+12*C(t*.05+j));
    poly([[x,0],[x+w,0],[u+w*2.4,y0],[u,y0]],shade,(.019+.034*noise(j))*(.72+shaft)*(1-echo*.93))
   }
   haze(a,170,445,s>0?blue:sun,.14+.06*shaft)
 }
 for(let j=0;j<221;j++){
   let depth= .26+noise(j+171);
   let x=720+((noise(j)*2-1)*920-dx*42+19*S(t*.34+21*j))*depth;
   let y=705-((noise(122+j)*850+t*(3+noise(j)*6))%850)*depth;
   if(y<0||x<0||x>W)continue;
   let twinkle=(.6+.4*S(.84*t+j*34))*(.74+shaft*.23);
   point(x,y,depth*(j%5?.86:1.27),j%3?brass:light,twinkle);
   if(!(j%29))haze(x,y,depth*18,sun,twinkle*.65)
 }
 // Each pair of octave entries makes the same series of stones. Their
 // intermediate gaps are measured in time; when the answer catches up
 // a single bar of light crosses the water between the two paths.
 const spans=canon?[[20,26.5,43],[52,57,73],[106,110.5,125],[134,138,154],[160,163.5,179],[186,189,204],[210,212.5,230],[230,-1,238],[238,239.5,272]]:[];
 const start=canon?spans.find(row=>q>=row[0]&&q<row[2]+(row[2]===230||row[2]===238?0:2)):null;
 const stones=[];
 for(let i=manuals;i<v;i++){
  let s=canon?i===4?-1:1:0,offset=canon&&start?start[i===4?0:1]:0;
  if(canon&&(!start||offset<0))continue;
  if(floor>=H)continue;
  let row=canon?m.lines[i].filter(e=>e[5]>=offset&&e[5]<start[2]):m.lines[i];
  for(let j=0;j<row.length;j++){
   let e=row[j],age=t-e[0];if(age<0)break;
   let u=canon?j/M(1,row.length-1):1-lim((q-e[5])/15);
   let fade=canon?1-ease((q-start[2])*.56):1-ease((q-e[5]-9)*.16);
   let on=X(-M(0,t-e[1])*1.4);
   if(fade<.007)continue;
   let h=M(0,H-floor)*(.67-.57*u),gap=canon?(.57*(H-floor)/row.length):M(2,(H-floor)*.035);
   let tileY=floor+h,scale=(tileY-vanY)/eye;
   let key=e[2]-(i===3&&canon?12:0);
   let spread=canon?2.73-1.55*ease((q-22)/232)-.23*major:0;
   let x=vanX+(s*spread-dx)*scale, width=scale*M(.9,1.61+(key-43)*.047);
   let y=tileY-(age<.24?ease(age/.24):1)*(.65*gap);
   stones.push({x,y,width,gap,c:hue(i),fade:fade*pin(i),age,on,idx:j,i,scale})
  }
 }
 g.globalCompositeOperation='source-over';
 if(canon){
  for(const stone of stones){
   if(stone.i!==3)continue;
   let mate=stones.find(o=>o.i===4&&o.idx===stone.idx);
   if(!mate)continue;
   const z=lim(1-stone.age/2.7)*stone.fade*mate.fade;
   if(z<.01)continue;
   let dx=stone.x-mate.x,y=stone.y;
   g.globalCompositeOperation='lighter';
   for(let i=0;i<4;i++){
    let bow=dx*(.02+i*.019)*S(PI*lim(stone.age/2.7));
    bez(mate.x,y,mate.x+.36*dx,y-bow,stone.x-.36*dx,y-bow,stone.x,y,light,z*.52,1.02)
   }
   g.globalCompositeOperation='source-over'
  }
 }
 stones.sort((a,b)=>a.y-b.y);
 for(let {x,y,width,gap,c,fade,age,on,scale} of stones){
   let a=fade*(.55+.43*on),rise=2+gap*.43;
   let w=width;
   let l=x-w/2,r=x+w/2,d=.62*gap,drift=(x-vanX)*d/(y-vanY);

   let pulse=X(-age*1.85);
   poly([[l,y],[r,y],[r+drift,y+d],[l+drift,y+d]],c,a*.69);
   poly([[l+drift,y+d],[r+drift,y+d],[r+drift,y+d+rise],[l+drift,y+d+rise]],grad(0,y+d,0,rise,c+'66',dark),fade);
   seg(l+drift,y+d,r+drift,y+d,light,a,.62+on*1.2);
   if(on>.042){
    g.globalCompositeOperation='lighter';
    let rise=(.73+1.52*pulse)*scale;
    poly([[l,y],[r,y],[r+14,y-rise],[l-14,y-rise]],grad(0,y,0,-rise,c,c+'00'),fade*on*.35);
    haze(x,y,1.43*w,c,fade*on*.32);spark(x,y-3,3+pulse*6,c,fade*on);
    for(let d=1;d<=2;d++){
     let r=width*(.61+.35*age)+12*d;
     g.beginPath();g.ellipse(x,y+3*d,r,.127*r,0,0,T);stroke(c,.8,a*X(-age*.35))
    }
    g.globalCompositeOperation='source-over'
   }
 }
 // Amber high in the pipes at the change of mode.
 g.globalCompositeOperation='lighter';
 const zenith=.32*finals+.52*major;
 haze(xc,yc,radius*.29,sun,.38+.22*swell);haze(xc,yc,780,sun,zenith*.55);
 if(zenith>.003){
  for(let j=0;j<27;j++){
   let a=T*noise(j)-PI/2,k=radius*(1.7+noise(j+24)*3.5),u=xc+k*C(a),w=yc+k*S(a);
   poly([[xc,yc],[u,w],[u+60*S(a),w-60*C(a)]],grad(xc,yc,u-xc,w-yc,light,sun+'00'),zenith*(.025+.083*noise(j*3)))
  }
 }
 g.globalCompositeOperation='source-over';
 const vignette=g.createRadialGradient(717,393,170,717,393,819);
 vignette.addColorStop(0,darken+'00');vignette.addColorStop(.7,darken+'35');vignette.addColorStop(1,'#030515e2');box(0,0,W,H,vignette);
 if(quiet>.001){box(0,0,W,H,'#030711',quiet*.968);haze(xc,yc,68,brass,quiet*.42)}
 g.restore()
}
