// Scala • The last stair. A 36-step impossible walk, an octave canon in
// two unbroken flights, and a wheel with exactly one spoke for each player.
function scala(){
 const air=ed==='air',cream='#ffefd1',sun='#ffba6e',ice='#82e6ea',night='#080f21';
 const pools=[['#ffe7a3','#ffc774','#ff9761','#ff7371','#ffd0a1'],
              ['#87eaf3','#76c8de','#e4fffe','#64e0bf','#97c8ff'],
              ['#efa5ff','#f9b19b','#f0749b','#ffdfb5','#ebccff'],
              ['#87b4fd','#86eef4','#b8baff','#abdbf9','#b9c8ff'],
              ['#ffd281','#f2b574','#eaa473','#fff5c7','#ffcc68']];
 const hue=i=>pools[F(i/5)%5][i%5];
 const up=(a,d=1)=>ease((q-a)/d),span=(a,b,c,d)=>up(a,b-a)*(1-up(c,d-c));
 const mir=span(64,70,78,84)+span(98,103,110,115),storm=span(180,185,190,194);
 const climb=span(203,211.5,235.5,244),dawn=up(230,16),vanish=air?up(248.84,.76):0;
 const flightOut=vanish*lim((t-when(249,m.b))/(m.duration-when(249,m.b)));
 const flash=X(-3*A(q-208)),arrival=X(-2*A(q-244)),pulse=lim(glow.reduce((u,b,i)=>u+pin(i)*b,0)/8);
 const choir=m.lines.map(row=>row.filter(e=>e[0]<=t&&e[1]>t-6.6));
 function rect(x,y,w,h,c,a=1){g.globalAlpha=lim(a);g.fillStyle=c;g.fillRect(x,y,w,h)}
 function poly(p,c,a=1){if(a<.002)return;g.beginPath();g.moveTo(...p[0]);for(let j=1;j<p.length;j++)g.lineTo(...p[j]);g.closePath();g.globalAlpha=lim(a);g.fillStyle=c;g.fill()}
 function gr(x,y,u,w,...c){let a=g.createLinearGradient(x,y,u,w);c.forEach((col,i)=>a.addColorStop(i/(c.length-1),col));return a}
 const shift=(p,x,y)=>[p[0]+x,p[1]+y];
 const pos=(a,b,u)=>[mix(a[0],b[0],u),mix(a[1],b[1],u)];
 function glowDot(x,y,r,c,a=1){
   if(r<.1||a<.009)return;
   haze(x,y,r*7,c,a*.41);haze(x,y,r*2.3,c,a*.95);point(x,y,r,c,a);point(x,y,r*.66,cream,a);
   seg(x-r*4,y,x+r*4,y,cream,a*.45,.9);seg(x,y-r*1.8,x,y+r*1.8,cream,a*.55,.9)
 }
 function backdrop(){
  g.save();
  let mx=720+255*C(.031*q)*(1-climb)*(1-dawn);
  const cy=212+43*S(.031*q)+140*climb+160*dawn-100*vanish;
  rect(0,0,W,H,gr(0,0,0,H,'#0a112a','#224363','#497a8d','#f0ab71','#533658'));
  rect(0,0,W,H,gr(0,0,0,H,'#190d35','#58355d','#cc6a73','#ffbe69'),.6*mir+.36*up(120,34));
  rect(0,0,W,H,gr(0,0,0,H,'#040917','#10182d','#335d7a','#1b294f'),.77*climb+.75*storm);
  rect(0,0,W,H,gr(0,0,0,H,'#10213a','#454476','#f99474','#ffe099','#713b5c'),.79*dawn);
  haze(mx,cy,750,'#f5ba77',.64-.53*climb);haze(mx,cy,360,'#ffb669',.53-.24*climb);
  let R=87+39*C(q*.045)+55*up(123,28)+92*climb+34*vanish;
  for(let j=0;j<11;j++)ring(mx,cy,R+12+j*8,sun,.32-j*.023,.92,-1.4+j*.056+t*.023,2.97+j*.13+t*.023);
  g.beginPath();g.arc(mx,cy,R,0,T);g.save();g.clip();
  rect(mx-R,cy-R,R*2,R*2,gr(0,cy-R,0,cy+R,'#ffffdf','#ffe293','#ff9358'),.96);
  for(let i=0;i<48;i++)rect(mx-R,cy-R+2*R*i/48,2*R,.55+1.24*i/48,'#9c5860',.28*i/48);
  let shade=span(65,72,77,82)+span(121,146,182,207)+span(208,212,242,247);
  point(mx+R*2.12*(1-shade),cy-R*.065,R*.982,'#111933',.91);
  if(shade>.02){
   let a=shade*(.42+.26*pulse);
   for(let i=0;i<25;i++){
    let phase=T*i/25+t*.013,c=hue(i),level=pin(i)*(glow[i]+.13);
    let p=r=>[mx+r*C(phase),cy+r*S(phase)],h=R*.82;
    for(let k of [-1,1]){
     let x=mx+.66*h*C(phase+.19*k),y=cy+.66*h*S(phase+.19*k);
     bez(...p(.2*h),x,y,x,y,...p(h),c,a*level,1.32)
    }
    diamond(...p(.74*h),6,2,c,a*level,phase+PI/2);
    point(...p(h),1.3+glow[i]*2,c,a*level)
   }
   for(let j=0;j<4;j++)ring(mx,cy,R*(.18+.22*j),cream,.45*a,.89);
  }
  g.restore();
  ring(mx,cy,R,cream,.77,1.28);
  for(let i=0;i<490;i++){
   let x=noise(i+23)*1680-120+47*C(t*.064+i*.38),yy=489*noise(i+2453)-27;
   let b=.31+.28*C(t*.59+i);
   if((mx-x)**2+(cy-yy)**2<R*R)continue;
   rect(x,yy,1.16,1.16,cream,b);
   if(i%47===0){seg(x-5,yy,x+5,yy,cream,b,.76);seg(x,yy-4,x,yy+4,cream,b,.76)}
  }
  // Wind over successive ridges. The nearest mountains move fastest.
  for(let n=0;n<5;n++){
   let scroll=n*13*C(.035*q)+climb*n*48,base=585+n*55+climb*174-vanish*76;
   let width=13,knots=[];
   for(let j=-38;j<138;j++){
    let x=j*width+scroll,yy=base-245*pow(A((x-720)/720),1.44);
    yy+=35*C(.007*x+n*19)+40*S(j*.203+n*2.8)+13*S(.38*j+n)+21*noise(j+67+n*44);
    knots.push([x,yy])
   }
   let tint=['#655568','#443e55','#203750','#0f293f','#081b32'][n];
   poly([...knots,[2000,1100],[-700,1100]],tint,.43+n*.12);
   for(let j=0;j<knots.length;j+=3){
    let [x,yy]=knots[j],u=knots[j+1];if(x<-60||x>1440||!u)continue;
    poly([[x,yy],u,[x+(x>720?-1:1)*(17+34*noise(j)),yy+83*noise(j+334)]],ice,.035+.07*noise(j+2))
   }
   if(n<3)haze(mx,base-54,630,sun,.34-.28*climb);
  }
  for(let j=0;j<62;j++){
   let x=(noise(j+134)*1980+t*(1+3*noise(j+31)))%1980-290;
   let h=2+13*noise(348+j),u=510*noise(867+j)+104,w=44+207*noise(54+j);
   poly([[x,u],[x+w*.21,u-h*.31],[x+w*.38,u-h],[x+w,u],[x+w*.24,u+h*.15]],cream,.02+.053*noise(j+12))
  }
  g.restore()
 }
 function citadel(){
   // Tapered buttresses and narrow windows of the ruined galleries.
   for(let sign of [-1,1]){
    for(let j=0;j<12;j++){
     let h=noise(j*90+sign*18),scale=.45+.44*h;
     let x=720+sign*(270+36*j+37*S(.037*q+j)),y=527-18*j-176*h+160*climb+207*dawn;
     let w=scale*(24+36*h),c=j<5?'#263750':'#11223c';
     if(y>806)continue;
     poly([[x-w*.49,y],[x-w*.41,y-4],[x-w*.15,y-29],[x,y-100*scale],[x+w*.14,y-23],[x+w*.39,y-9],[x+w*.42,y],[x+w*.76,850],[x-w*.67,850]],gr(0,y,0,y+452,c,'#101932',night),.92);
     poly([[x-w*.41,y-4],[x,y-100*scale],[x,y]],brass,.31);
     rect(x-w*.41,y,w*.28,380,gr(0,y,0,y+352,'#92706c','#383551','#112439'),.55);
     for(let k=0;k<6;k++){
      rect(x-w*.59,y+7*k,w*1.16,k%2?2:1,k%2?night:sun,k%2?.7:.28)
     }
     let i=(j+(sign>0?12:0))%v,b=pin(i),e=last[i],light=e?X(-.39*M(0,t-e[1])):0;
     for(let k=0;k<4;k++){
      for(let z=0;z<4;z++){
       let yy=y+48+k*30,x1=x+w*(z*.232-.33);
       rect(x1,yy,w*.078,18,noise(j*13+z+k)>.42?hue(i):night,noise(j*31+z+k)>.42?.22+.56*light*b:.66)
      }
     }
     let a=light*b*(1-vanish);
     if(a>.03)glowDot(x,y-100*scale,2.8+glow[i]*4,hue(i),a);
     if(j===11)haze(x,y+292,302,'#415a6f',.4);
    }
   }
 }
 const brass='#e5b06f';
 // A walk that closes only in projection. The far corner is displaced by
 // exactly the depth necessary to cancel thirty-six risers in the image.
 // Tread edges miter at each corner so the seam has no privileged location.
 function paradox(){
  const seed=.78+.32*S(q*.044)+.16*C(q*.087),zt=.46+.076*S(.023*q)+.21*mir;
  const L=6.6,D=36*L/zt,xx=C(seed),zz=S(seed),width=64;
  const axis=[[xx,zz*zt],[-zz,xx*zt],[-xx,-zz*zt],[zz,-xx*zt]];
  const lens=[467+D*zz,444+D*xx,467,444],count=[11,11,7,7];
  let p=[0,0],steps=[],all=[];
  const norm=(j)=>axis[(j+1)%4];
  for(let j=0;j<4;j++){
   let [dx,dy]=axis[j],u=norm(j),w=norm((j+3)%4),l=lens[j]/(count[j]+.68);
   for(let k=0;k<count[j];k++){
    let n=k?u:[u[0]+w[0],u[1]+w[1]],a=shift(p,-width*n[0],-width*n[1]),b=shift(p,width*n[0],width*n[1]);
    all.push(a,b);steps.push({p,a,b,j,k});
    let run=(k===0||k===count[j]-1)?1.34*l:l;
    p=shift(p,dx*run,dy*run-L);
   }
  }
  let xs=all.map(p=>p[0]),ys=all.map(p=>p[1]);
  let scale=N(1004/(M(...xs)-N(...xs)),460/(M(...ys)-N(...ys)))*(1-.30*mir+.067*climb);
  let bx=720-(M(...xs)+N(...xs))*.5*scale,by=397-(M(...ys)+N(...ys))*.5*scale-91*mir;
  let proj=p=>[bx+p[0]*scale,by+p[1]*scale],vert=L*scale;
  const landing=(k,l=.5)=>{
   let j=(k+360)%36,a=steps[j],b=steps[(j+1)%36];
   return proj(pos(pos(a.a,a.b,l),pos(b.a,b.b,l),.5))
  };
  let power=Array(36).fill(0),lights=Array(36).fill(null);
  function key(k){return (k+36*2-71+4)%36}
  for(let i=0;i<v;i++){
   let a=pin(i);
   for(let e of choir[i]){
    let j=key(e[2]),on=a*(.52+.59*X(-2*(t-e[0])))*X(-1.41*M(0,t-e[1]));
    if(on>power[j]){power[j]=on;lights[j]=i}
   }
  }
  function stairs(j,face){
   let o=steps[j],n=steps[(j+1)%36],a=proj(o.a),b=proj(o.b),c=shift(proj(n.b),0,vert),d=shift(proj(n.a),0,vert);
   let k=o.j,energy=power[j],c1=lights[j]===null?sun:hue(lights[j]);
   let reverse=k===0||k===3,top=reverse?b:a,end=reverse?c:d;
   let height=42+7*S(j*.66)+.04*(800-top[1]);
   if(!face){
    let u=shift(top,0,height),z=shift(end,0,height);
    poly([top,end,z,u],gr(...top,...u,k%2?'#543b49':'#5f5c6a','#212b41','#10132a'));
    seg(...u,...z,brass,.74,1.31);
    seg(...shift(u,0,-6),...shift(z,0,-6),brass,.39,1);
    seg(...u,...top,night,.65,1.1);
    if(j%3!==0){
     let width=3.8+5.3*noise(743+j),p=pos(u,z,.5),h=25+noise(j+103)*61;
     poly([shift(p,-width,0),shift(p,width,0),shift(p,width*.32,h*.84),shift(p,0,h),shift(p,-width*.32,h*.84)],'#0b1d36');
     seg(...p,...shift(p,0,h-14),brass,.26);
     diamond(p[0],p[1]+h,4,2.1,c1,.63)
    }
    return
   }
   poly([a,b,c,d],gr(...a,...b,...(k%2?['#727989','#deb28a','#ffe1b6']:['#9fb4c2','#ebe4c6','#cc9274'])),.95);
   poly([c,d,proj(n.a),proj(n.b)],k<2?'#755354':'#203654');
   seg(...a,...b,night,.71,1.16);
   for(let f of [.05,.084,.92,.95])seg(...pos(a,b,f),...pos(d,c,f),night,.51,1);
   seg(...a,...d,cream,.82,1.56);seg(...b,...c,cream,.58,1.1);
   let h=landing(j);
   if((j+8)%12===0)diamond(...h,8,4,night,.72,PI/4);
   if(energy>.01){
    poly([a,b,c,d],c1,.75*energy);
    seg(...top,...end,c1,.99*energy,4);
    g.globalCompositeOperation='lighter';haze(...h,73,c1,.57*energy);g.globalCompositeOperation='source-over'
   }
  }
  function walkway(){
  for(let j of [3,0,2,1]){
    let a=steps.map((p,i)=>p.j===j?i:-1).filter(i=>i>=0);
    for(let i of a)stairs(i,false);
    for(let i of a)stairs(i,true)
  }
  }
  if(mir>.004){
    g.save();g.translate(720,611);g.scale(mir*.74,-mir*.54);g.translate(-720,-308);
    walkway();g.restore();
    for(let k=0;k<6;k++){
     let [x,y]=landing(k*6,.52);
     let x1=720+(x-720)*mir*.74,y1=611-(y-308)*mir*.54;
     seg(x,y,x1,y1,ice,mir*.44,1.18)
    }
  }
  walkway();
  // Each entering line travels from its own spire to the staircase.
  // The last player has no spire and sings through its open centre.
  const antiphon=span(167,168.7,207.9,209);
  const orbit=[720,383-92*mir];
  if(antiphon>.01){
   const n=last[24],color=brass,b=pin(24)*antiphon;
   if(n){
    let phase=(n[2]-47)*T/12-PI/2;
    haze(...orbit,133,night,b*.84);
    for(let k=0;k<12;k++){
     const a=T*k/12-PI/2,on=(k+11)%12===n[2]%12;
     const x=orbit[0]+58*C(a),y=orbit[1]+58*S(a);
     diamond(x,y,on?10:4,on?5:2,cream,b*(on?.92:.48),a+PI/2);
     if(on)glowDot(x,y,5+glow[24]*7,color,b)
    }
    for(let k=0;k<5;k++)ring(...orbit,45+k*4,cream,b*(.6-.09*k),1);
    let p=landing(key(n[2]),.5);
    const [x,y]=orbit;
    for(let j=-1;j<=1;j++){
     let start=[x+58*C(phase),y+58*S(phase)];
     bez(...start,x+182*C(phase),y+125*S(phase)+40*j,p[0]-79,p[1]+j*25,...p,hue(24),b*.39,1.14)
    }
   }
  }
  for(let i=0;i<24;i++){
   let e=m.lines[i][0],b=e?pin(i)*X(-A(t-e[0]-1.11)*1.39):0;
   if(b<.02)continue;
   let j=i%12,sign=i<12?-1:1,h=noise(j*90+sign*18),size=.45+.44*h;
   let x=720+sign*(270+36*j+37*S(.037*q+j)),y=527-18*j-176*h+160*climb+207*dawn-100*size;
   const p=landing(key(e[2]),(i%5)*.14+.22),c=hue(i);
   for(let z=-1;z<=1;z++){
    let knots=[x,y,x+61*sign,y-164-14*z,p[0]-87*sign,p[1]-95+15*z,p[0],p[1]-22];
    bez(...knots,c,b*(z?.43:.83),z?.84:1.71)
   }
  }

  for(let i=v-1;i>=0;i--){
   let col=hue(i),row=choir[i],prev=null,off=(i%5)*.14+.22;
   for(let e of row){
    let age=t-e[0],alive=pin(i)*X(-.58*M(0,t-e[1])),u=landing(key(e[2]),off),p=shift(u,0,-15-(4-F(i/5))*7);
    if(prev&&alive>.02){
     let a=prev[0],b=prev[1],bump=N(94,13+A(a[0]-p[0])*.18);
     for(let j=0;j<=2;j++)bez(...a,a[0]*.66+p[0]*.34,a[1]-bump-j*6,a[0]*.34+p[0]*.66,p[1]-bump+j*4,...p,col,alive*b*(j?.47:.92),j?1:1.72);
     if(last[i]===e){
      let u=ease(age/.32),[x,y]=pos(a,p,u);
      y-=bump*3*u*(1-u);
      if(age<.34)glowDot(x,y,2.5,col,alive*b);
      if(air&&((i===0&&q>191.5&&q<198.2)||(i===9&&q>=193&&q<199.1))){
        bird(x,y,p[0]>=a[0]?1:-1,-.19,.69,i===0?sun:ice,i,alive)
      }
     }
    }
    if(alive>.11){
     seg(...u,...p,col,alive,.92);point(...p,e[7]?3.1:2.1,col,alive);
     if(last[i]===e){
      haze(...p,31,night,.97*alive);
      glowDot(...p,5.1+glow[i]*5.46,col,alive);
      ring(...p,14+23*age,col,alive*X(-age),1.22)
     }
    }
    prev=[p,alive]
   }
  }
 }
 // The cut-paper pair remembers the first fugue. Each little bird consists
 // of two folding planes and a keel. In the canon they change hands twice.
 function bird(x,y,dir,bend,k,c,flap,a=1){
   if(a<.01||k<.02)return;
   g.save();g.translate(x,y);g.rotate(bend);g.scale(k*dir,k);
   const f=S(4.73*t+flap)*56;
   haze(1,0,110,c,a*.42);
   const facet=(pts,color,b)=>{poly(pts,color,a*b);stroke(night,.95,a*.47)};
   facet([[-15,-2],[-62,-31-f],[24,0]],c,.91);
   facet([[-15,-2],[-62,-31-f],[-25,-9]],cream,.97);
   facet([[-89,27],[-20,-9],[37,-2],[0,16]],c,1);
   facet([[-52,14],[-4,-8],[11,9]],cream,.91);
   facet([[4,9],[36,-28],[48,-28],[21,8]],cream,.98);
   facet([[36,-27],[65,-17],[44,-19]],c,1);
   facet([[26,0],[-72,f-30],[-19,19]],c,1);
   facet([[-3,7],[-72,f-30],[-22,15]],cream,.87);
   for(let i=0;i<4;i++)seg(-9+i*5,4,-66+i*2,f-26+i,c,a*.81,.87);
   point(43,-24,2,night,a);g.restore()
 }
 // A camera rides a pair of stairways. Every tread in each spiral is
 // one attack of the theme, including the 1½-beat delay of its answer.
 // The low pedal and moving middle voices occupy the two side galleries.
 function ladderScene(){
   const ride=lim((q-211.5)/25.5);
   const tt=lim((q-211.5)/25.5,-.12,1.3);
   const cc=span(208,211.5,237,240);
   let xx=720+67*S(ride*T-.71);
   let focus=52*tt;
   const curve=(i,side,w=0,drop=0)=>{
    let a=.244*i-.066*(q-211.5)+1.84+side*PI;
    let z=S(a),r=294+w+19*C(i*.174),scale=1+.123*z;
    return [xx+(i-focus)*6.8+r*C(a)*scale,530+17.2*(focus-i)+z*(57+.17*w)+drop,z]
   };
   let deck=[],riders=[],occupied=new Set();
   for(let side of [0,1]){
    let list=[];
    for(let [i,b] of (side?[[15,213],[14,221],[0,229]]:[[23,211.5],[16,219.5],[6,227.5]])){
     for(let e of m.lines[i])if(e[5]>=b&&e[5]<b+8){list.push(e);occupied.add(e)}
    }
    let c=side?ice:sun;
    let cu=-1;
    for(let [j,e] of list.entries()){
     const age=t-e[0],eta=e[0]-t;
     if(age>=0)cu=j;
     let z=curve(j,side)[2],y=curve(j,side)[1];
     if(y<-112||y>960)continue;
     let b=pin(e[4]),shine=X(-M(0,t-e[1])*.59)*ease((age+.22)/.22);
     let alpha=(.79+.18*shine+.11*z)*cc*lim(1-eta/10)*lim(1-age/15)*(.41+.59*b);
     if(alpha<.008)continue;
     const drop=-84*lim(eta/9)**3+91*lim(age/11)**4;
     const step=(a,w)=>curve(a,side,w,17.2*(a-j)+drop).slice(0,2);
     let a=step(j-.5,-74),u=step(j+.5,-74),w=step(j+.5,74),d=step(j-.5,74);
     let center=step(j,0);
     deck.push({z,a,u,w,d,center,alpha,shade:shine*b,side,c,age,tone:e[2],j})
    }
    if(cu>=0){
     let cur=list[cu],p=list[cu-1]||cur,b=pin(cur[4]);
     let f0=(1-ease((t-cur[1])/1.47))*ease((t-list[0][0]+.04)/.34),z=ease((t-cur[0])/.189);
     let j0=cu-1+z,[x,y,d]=curve(j0,side);
     let pitch=mix(p[2]-12*F(M(0,cu-1)/19),cur[2]-12*F(cu/19),z)-12*side-42;
     let future=curve(j0+.86,side);
     riders.push({side,j0,x,y:y-51-3.31*pitch,z:d,dir:Math.tanh((future[0]-x)/25),c,a:f0*cc*b})
    }
   }
   deck.sort((a,b)=>a.z-b.z);
   for(let {z,a,u,w,d,center:p,alpha:b,shade:l,side,c,age,j} of deck){
    let deep=side?'#124866':'#7c3832',surface=side?'#62def1':'#ffd47b',h=17.1;
    let pts=[a,u,w,d];
    for(let k=0;k<4;k++){
     let x=pts[k],y=pts[(k+1)%4];if(y[0]<x[0])continue;
     poly([x,y,shift(y,0,h),shift(x,0,h)],gr(...x,...shift(x,0,h),deep,night),b*.9);
     seg(...shift(x,0,h*.77),...shift(y,0,h*.77),c,b*.44,.86)
    }
    poly(pts,gr(...u,...w,deep,surface,cream),b);
    stroke(c,.98,lim(b*1.2));
    if(age<1.78&&age>=0)haze(...p,93,c,.53*l);
    for(let r of [.071,.13,.94])seg(...pos(a,d,r),...pos(u,w,r),night,b*.48,1);
    if(age>=0&&age<.58){
     let s=age/.58;
     diamond(p[0],p[1]-46*s,11-7*s,5-3*s,cream,b*(1-s),s*PI)
    }
    seg(...d,...w,cream,b,.87);
    if(j%19===0){diamond(...p,7,4,night,b);ring(...p,11,c,b)}
   }
   // Independent lines retain the same windows as before the stair opened.
   for(let i=0;i<v;i++){
    const e=last[i];if(!e)continue;
    if(occupied.has(e))continue;
    let a=pin(i)*cc*X(-M(0,t-e[1])*1.36);if(a<.02)continue;
    let x=i%2?105+15*i:1335-15*i,y=703-(e[2]-31)*8.22;
    let c=hue(i);
    for(let j=-1;j<=1;j++)seg(x+7*j,y,x+7*j,774,c,a*(j?.17:.56),j?.77:1.36);
    glowDot(x,y,2.6+4*glow[i],c,a);diamond(x,y-20,7.4,2.3,c,a*.64)
   }
   for(let {side,j0,x,y,z,dir,c,a} of riders.sort((u,w)=>u.z-w.z)){
    for(let h=-2;h<=2;h++){
     path(64,u=>{let j=j0-(1-u)*7.8,[xx,yy]=curve(j,side,h*11*(1-u));return [xx,yy-36+h*9*(1-u)+21*S(u*7+t+h*.24)]},c,h?.97:1.52,a*(h?.34:.66));
    }
    haze(x,y,75,night,.57*a);
    bird(x,y,dir,-dir*(.29+.12*C(.61*t)),.9+z*.18,c,side*1.68,a);
    glowDot(x,y,4,c,a);
   }
 }
 // The two chromatic tails head in opposite directions but meet at B.
 // Four sounds in each line leave four steps hanging behind them.
 function wedge(){
   const a=span(235,237,243.98,244.86);
   if(a<.006)return;
   let angle=up(236,7.9);
   haze(720,390,417,night,a*.8);
   for(let k=0;k<10;k++){
    let r=108+k*23;
    for(let s of [-1,1]){
     let v=.14*k+angle*1.1+s*PI/2;
     ring(720,390,r,s<0?ice:cream,.44*a,1.12,v,v+1.8);
     point(720+r*C(v),390+r*S(v),2.2,cream,a*.59)
    }
   }
   for(let side of [-1,1]){
    let i=side<0?10:7,c=side<0?ice:sun,cs=pin(i);
    let u=lim((q-236)/2,0,4),p=F(u)+ease((u%1-.77)/.23);
    const pointAt=k=>[720+side*(4-k)*116,390-side*(4-k)*49];
    
    for(let k=0;k<4;k++){
     let [x,y]=pointAt(k),alpha=a*cs*(.32+.68*ease((u-k+.11)/.11));
     let left=x-58,right=x+58,top=[[left-24,y-8],[right-24,y-8],[right+24,y+16],[left+24,y+16]];
     let fl=(pts,h)=>[pts[0],pts[1],shift(pts[1],0,h),shift(pts[0],0,h)];
     let front=fl([top[2],top[3]],47),wall=fl([top[0],top[3]],47);
     poly(front,gr(...front[0],...front[2],side<0?'#196784':'#9c4e42',night),alpha);
     poly(wall,night,alpha*.87);
     poly(top,gr(...top[0],...top[1],c,cream,c),alpha);
     for(let k=0;k<3;k++)seg(...pos(front[0],front[3],.19+k*.29),...pos(front[1],front[2],.19+k*.29),cream,alpha*.32);
     let H=138+52*S(k+.52*t+side);
     for(let j=0;j<7;j++){
      let x0=x+j*14-42,y0=side<0?y+63:y-8;
      seg(x0,y0,x0,y0-side*H,c,alpha*.16);
      if(j%3===0)diamond(x0,y0-side*H,4.5,1.6,c,alpha*.71)
     }
     let glowOn=X(-A(u-k)*1.77);
     if(glowOn>.02){
      let z=pos(top[0],top[1],.5);
      poly([top[0],top[1],shift(top[1],30,-120),shift(top[0],-30,-120)],gr(...z,...shift(z,0,-120),c,c+'00'),alpha*glowOn*.47)
     }
    }
    const [x,y]=pointAt(p),n=glow[i],level=cs*a;
    for(let j=-2;j<=2;j++){
     bez(...pointAt(0),720+side*330,390-side*(282+j*28),x+side*90,y-61-12*j,x,y-20,c,level*(j?.22:.74))
    }
    haze(x,y-20,89,night,.95*level);
    glowDot(x,y-20,8+n*9,c,level);
    ring(x,y-20,25+n*28,c,level,.94);
   }
 }
 function corona(){
  // One sector per sounding player. A neighbour's filigree is kept on
  // the outside of the wheel until the neighbouring note resolves.
  let center=[720,390],a=up(241,3)*(1-vanish),rot=.10*(t-when(244,m.b));
  if(a<.001)return;
  let count=0;
  const at=(u,r)=>[720+r*C(u),390+r*S(u)];
  for(let h=0;h<6;h++)ring(720,390,185+h*22,cream,a*.46,1);
  haze(720,390,628,night,.97*a);
  point(720,390,280,night,.57*a);
  for(let k=0;k<3;k++)ring(720,390,275+k*4,cream,.24*a);
  for(let i=0;i<25;i++){
   let n=last[i],pitch=n?n[2]:60,phase=rot+T*(24-i)/25-PI/2;
   let level=n&&(n[5]>=244||n[1]>when(244,m.b)+.18)?X(-M(0,t-n[1])*1.36):0;
   let age=n?t-n[0]:1e4;
   if(level&&n[1]>t)count++;
   let c=hue(i),b=pin(i)*a,p=b*level;
   let kick=level*X(-age*3.5);
   const r=212+40*lim((pitch-35)/55)+36*kick;
   let k=phase+.09*S(q*.4+i),endpoint=at(phase,r),start=at(k,38);
   let ornament=![11,3,6].includes(pitch%12);
   if(ornament&&p){
    for(let j=-2;j<=2;j++)bez(...at(phase,141),...at(phase+j*.074,251),...at(phase-j*.065,297),...at(phase,335),cream,p*.62,1.23)
   }
   diamond(...at(phase,302),11,4.2,c,b*.57+p*.43,phase+PI/2);
   seg(...at(phase,283),...at(phase,294),cream,a*.54);
   if(!level)continue;
   for(let s of [-1,1]){
    let u=at(phase+s*.22,r*.48),z=at(phase+s*.13,r*.87);
    g.beginPath();g.moveTo(...start);g.bezierCurveTo(...u,...z,...endpoint);g.lineTo(...at(phase,r*.51));g.closePath();
    g.fillStyle=gr(...start,...endpoint,night,c,cream);g.globalAlpha=lim(p*(s<0?.42:.81));g.fill();
    stroke(cream,.93,p*.69);
    bez(...at(phase,.87*r),...at(phase+s*.16,.77*r),...at(phase+s*.03,.65*r),...at(phase,.55*r),cream,p*.76)
   }
   ring(...at(phase,.74*r),13,night,.67*p,2);ring(...at(phase,.74*r),11,cream,.8*p,1);diamond(...at(phase,.74*r),10,4,cream,p,phase+PI/2);
   glowDot(...endpoint,4.6+kick*8.8,c,p);
   for(let k=-1;k<=1;k++)seg(...at(phase+k*.009,r+9),...at(phase+k*.022,287+102*kick),c,p*.72,1.07)
  }
  let level=count/25;
  haze(...center,267,cream,a*level*.81);
  for(let j=0;j<12;j++)ring(...center,17+j*3.1,j%2?cream:sun,.91*a,1.2);
  glowDot(...center,7+level*24,cream,a);
 }
 function release(){
   if(!vanish)return;
   let step=flightOut;
   for(let i of [7,24]){
    let dir=i===7?-1:1,hold=last[i],b=pin(i),c=i===7?ice:sun;
    let p=hold?hold[2]:59;
    let x=720+dir*(352*S(PI*.91*step)+40*vanish);
    let notes=m.lines[i],prev=notes[notes.length-1];
    for(let n of notes){if(n===hold)break;prev=n}
    let tone=hold?mix(prev[2],p,ease((t-hold[0])/.26)):p;
    let y=398-131*step+dir*68*S(PI*step)-(tone-(i===7?71:47))*8;
    haze(x,y,116,night,b*vanish*(1-step)*.29)
    for(let j=-2;j<3;j++)bez(720,395,720+dir*220,410+58*dir+12*j,x-dir*93,y+j*8,x,y,c,b*vanish*(1-step)*(j?.31:.57),j?1:1.79);
    bird(x,y,dir*Math.tanh((.54-step)*15),-.23*dir,vanish*(1.41-1.17*step),c,i,b*vanish)
   }
 }
 g.save();backdrop();citadel();
 if(storm>.003){
  for(let e of m.lines[3]){
   let age=t-e[0];if(age<0||age>5)continue;
   let x=140+1170*lim((e[2]-61)/25),col=hue(3),r=age*65,b=storm*pin(3)*X(-.29*age);
   for(let u=-2;u<=2;u++)bez(x+u*6+74*S(.4*age),53,x+32+u*11,257,x+u*6,489,x+u*7,571,col,b*.47,1.1);
   g.beginPath();g.ellipse(x,582,r+10,6+.17*r,0,0,T);stroke(ice,1,b)
  }
 }
 if(q<211.43){
   let collapse=up(207.75,3.65);
   g.save();g.translate(720,391+collapse*513);g.scale(1-.59*collapse,1-.68*collapse);g.translate(-720,-391);
   paradox();g.restore()
 }
 if(q>=208&&q<240)ladderScene();
 if(q>=235&&q<245)wedge();
 if(q>=241)corona();release();
 if(flash>.002)haze(720,429,840,cream,flash*.85);
 if(arrival>.002)haze(720,390,640,cream,arrival*.67);
 const shade=g.createRadialGradient(720,400,221,720,400,807);
 shade.addColorStop(0,'#080f2100');shade.addColorStop(.7,'#080f2137');shade.addColorStop(1,'#06071cc9');
 rect(0,0,W,H,shade);g.restore()
}
