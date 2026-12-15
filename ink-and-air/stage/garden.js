/**
 * The garden of forking paths. An illuminated roll, read from left to right.
 * The bird knows the fork only after it sounds. The score leaves each note
 * on the living branch. The camera reads the entire page in the final bars.
 */
function garden(){
 const L=779,delta=[0,426,213,106.5],
       fruit=['#ffb568','#7ce7da','#fc8675','#9fb7ff'],
       ivory='#fff6c9',gold='#f8c55b',seed='#e49345',night='#051b2c',
       silver='#afe5f4',verdigris='#45ba9d',sea='#0a4852';
 const routes=Array.from(m.forks||[0,0,0],Number),end=ease((q-96)/18),
       arrive=ease((q-93)/8);
 function tint(a,b,z){
  let x=parseInt(a.slice(1),16),y=parseInt(b.slice(1),16);
  return '#'+[16,8,0].map(k=>Math.round(mix((x>>k)&255,(y>>k)&255,lim(z))).toString(16).padStart(2,'0')).join('')
 }
 function wash(x,y,u,w,...colors){
  let a=g.createLinearGradient(x,y,u,w);colors.forEach((c,j)=>a.addColorStop(j/(colors.length-1),c));return a
 }
 function rect(x,y,w,h,c,a=1){g.fillStyle=c;g.globalAlpha=lim(a);g.fillRect(x,y,w,h)}
 function oval(x,y,w,h,c,a=1,r=0){
  if(w<=0||h<=0||a<=0)return;
  g.globalAlpha=lim(a);g.fillStyle=c;g.beginPath();g.ellipse(x,y,w,h,r,0,T);g.fill()
 }
 function start(x,y,r=0,z=1,v=z){g.save();g.translate(x,y);g.rotate(r);g.scale(z,v)}
 function stop(){g.restore()}
 function form(c,p,a=1,outline=null,w=1){
  g.beginPath();g.moveTo(...p[0]);
  for(let i=1;i<p.length;i++){
   let s=p[i];if(s.length===2)g.lineTo(...s);else if(s.length===4)g.quadraticCurveTo(...s);else g.bezierCurveTo(...s)
  }
  g.closePath();g.fillStyle=c;g.globalAlpha=lim(a);g.fill();if(outline)stroke(outline,w,a)
 }
 function petal(x,y,h,r,angle,c,d,a=1){
  let dx=h*C(angle),dy=h*S(angle),u=-r*S(angle),j=r*C(angle);
  form(c,[[x,y],[x+.24*dx+u,y+.24*dy+j,x+.55*dx+u,y+.55*dy+j,x+dx,y+dy],
     [x+.71*dx-u,y+.71*dy-j,x+.21*dx-u,y+.21*dy-j,x,y]],a)
  if(d)seg(x,y,x+.88*dx,y+.88*dy,d,.7*a,1.05)
 }
 function rosette(x,y,r,n,c,b,a,rot=0){
  if(r<1)return;
  for(let j=0;j<n;j++){
   let l=T*j/n+rot;
   oval(x+C(l)*r*.55,y+S(l)*r*.55,r*.55,r*.225,c,a,l)
  }
  point(x,y,r*.42,night,a);point(x,y,r*.25,b,a)
 }
 function crescent(x,y,r,c,a){
  start(x,y,-.29,r/46)
  form(c,[[-16,-43],[-64,-25,-44,50,5,45],[28,42,42,24,44,12],[4,44,-36,-5,-16,-43]],a)
  diamond(13,-16,14,5,c,a);diamond(28,-4,6,2,c,a);stop()
 }
 function star(x,y,r,c,a){
  point(x,y,r*.52,c,a)
  for(let j=0;j<9;j++){
   let u=T*j/9+.21;diamond(x+C(u)*r*.81,y+S(u)*r*.81,.28*r,.083*r,c,a,u+PI/2)
  }
 }
 // Miniatures on each gate, then again as the three figures are remembered.
 function imageOf(x,y,station,bit,r,a=1){
  if(a<=.002)return
  start(x,y,0,r/31);
  if(station===1){
   if(bit){
    oval(-5,4,14,16,'#ee6647',a,.22);oval(7,4,13,16,'#ee6647',a,-.22)
    oval(-10,0,5,8,ivory,.7*a,.47)
    bez(-1,-6,0,-12,0,-24,11,-26,gold,a,2.2)
    petal(1,-13,22,9,-2.72,'#7be3a7',null,a)
   }else{
    bez(-14,20,-18,-13,19,-8,13,-24,silver,a,3.1)
    form('#ff8271',[[-12,9],[-27,-7],[-8,1]],a)
    form('#ff8271',[[-8,2],[8,18],[-1,-3]],a)
    form('#ff8271',[[7,-8],[-11,-20],[12,-15]],a)
    form('#ff8271',[[12,-14],[24,0],[8,-7]],a)
   }
  }
  if(station===2){
   if(bit){
    for(let j=0;j<3;j++)petal(-7,16,j===1?46:32,9,-1.69+j*.57,j===1?'#93eb8d':'#44b988',ivory,a)
    seg(-13,22,-4,9,gold,a,2.1)
   }else{
    seg(-4,-22,0,-7,ivory,a,4)
    for(let k=-2;k<=2;k++){
     let xx=k*11,yy=25-4*A(k)
     bez(0,-9,k*2,4,xx-8,0,xx,yy,silver,a,2.3)
     point(xx,yy,2.3,gold,a)
    }
   }
  }
  if(station===3){
   if(bit)crescent(0,0,23,ivory,a)
   else {
    point(-11,-11,9,silver,a);point(0,-16,13,silver,a);point(12,-10,10,silver,a);
    rect(-12,-10,25,10,silver,a)
    form(gold,[[1,-8],[10,-8],[2,7],[12,7],[-7,27],[-3,12],[-11,12]],a)
    for(let j of [-1,1])seg(19*j,6,19*j-3,13,silver,a,2.3)
   }
  }
  stop()
 }
 function growth(b,x,y,j,u,a){
  let k=b.i,key=b.i*71+b.k*1.98+j*93.23;
  if(a<=.005||!k)return
  let wag=.11*S(t*1.62+key),s=a*(.74+.32*noise(key+13));
  start(x,y,wag,s)
  if(k===1){
   if(b.bit){
    seg(0,-4,0,34,night,.9,3)
    point(0,39,19,night);point(0,39,17,j%2?'#fb7540':gold)
    petal(0,24,32,11,-.38,'#228667',ivory)
    oval(-8,34,4,7,ivory,.91,.37)
    diamond(0,55,5,3,night,.95)
   }else{
    let d=j%2?1:-1;
    form('#b53d46',[[0,0],[9,d*23,0,d*48],[-1,d*26,-18,-1]],1,'#ff9876',1.29)
    seg(-8,0,-1,d*34,ivory,.73,1)
   }
  }
  if(k===2){
   if(b.bit){
    for(let i=0;i<4;i++)petal(1,0,51+14*S(i*1.82),13,-2.17+.56*i,i%2?'#25b5a1':'#8dbe4c',ivory)
   }else{
    for(let i=-1;i<=1;i++){
     let u=i*25,dy=75+42*noise(key+i),f=13*S(t*.42+i*1.6);
     bez(0,0,-26,19,u-29,dy*.71,u+f,dy,night,.89,9.6)
     bez(0,0,-26,19,u-29,dy*.71,u+f,dy,'#73c4c7',.93,2.12)
     point(u+f,dy,4,ivory,.83);diamond(u+f,dy+5,12,3.2,silver,.86)
    }
   }
  }
  stop()
 }
 // Exactly one trunk, then two, four and eight branches. Bit 1 is the sun.
 let levels=[[{x:0,y:56,k:0}]],branches=[],row=[0,0,0,0,0],light=.34,preference=0;
 for(let i=0;i<4;i++){
  let children=[],choice=i&&routes[i-1]===1?1:0;
  row[i+1]=row[i]*2+choice;
  for(let from of levels[i]){
   for(let k=0;k<(i?2:1);k++){
    let child={x:(i+1)*L,y:from.y+(k?-1:1)*delta[i],k:children.length}
    child.i=i;child.bit=k;child.from=from;
    child.lit=child.k===row[i+1]&&q>=24*i;
    children.push(child);branches.push(child)
   }
  }
  levels.push(children)
  if(i){
   let z=ease((q-24*i)/6);
   light=mix(light,.08+.84*choice,z);
   preference+=(choice-.5)*z*.32
  }
 }
 light=mix(light,.43+preference,end)
 const close=lim(q,0,96),page=N(3,F(close/24)),p=lim((close-page*24)/24),
       birdStep=flight(p),card=levels[page+1][row[page+1]];
 function flight(x){
  // Short rests on the finials leave room to consider both exits.
  return ease((x-.015)/.895)
 }
 function trunk(s,u){
  let violet=s.i?-1+2*s.bit:.5;
  return mix(s.from.y,s.y,u*u*(3-2*u))+S(u*T)*37*violet+S(u*PI)*34*(s.i===0?-1:0)
 }
 function atBranch(quarter){
  let k=N(3,F(quarter/24)),u=(quarter-k*24)/24,a=levels[k+1][row[k+1]];
  u=mix(flight(u),u,.23);
  return [L*(k+u),trunk(a,u)]
 }
 let birdX=L*(page+birdStep),birdY=trunk(card,birdStep);
 let camX=mix(birdX+134+41*S(q*.145),L*2+2,end),
     camY=mix(birdY-88-32*S(PI*birdStep),33,end),
     scale=mix(.978+.061*C(q*PI/12+.43),.359,end);
 let minX=camX-740/scale,maxX=camX+740/scale;
 let climber=lim(.5-birdY/2000),pulse=lim(glow[3]||0),
     lunar=(routes[2]||0)*ease((q-72)/5)*(1-ease((q-94)/10)),
     goldHour=(.87*light+.13*climber)*(1-.81*lunar);
 const skyTop=tint(tint('#08142f','#502157',light),'#061c38',lunar),skyMid=tint(tint('#163e61','#d15c67',goldHour),'#385689',lunar),skyLo=tint(tint('#389397','#ffc162',goldHour),'#bde3ea',lunar);
 rect(0,0,W,H,wash(0,-9,0,643,skyTop,skyMid,skyLo));
 const sunX=mix(1040-249*S(q*.043+1.2),858,lunar),sunY=158+93*(1-light)+.031*camY-2*end;
 // A single medallion changes from a crescent to a sun.
 haze(sunX,sunY,511,tint('#9bffd7','#ffc357',goldHour),.18+.22*light)
 for(let i=0;i<184;i++){
  let x=(noise(i+63)*1630-.038*camX+2100)%1630-95,y=noise(i+1472)*450,
      z=(.46+.29*C(.81*t+i))*(1-.65*light);
  if(i%18)point(x,y,.42+1.13*noise(i+12),ivory,z)
  else diamond(x,y,4.9,1.7,ivory,z,.16)
 }
 let rr=103-23*end;
 for(let j=0;j<68;j++){
  let ang=T*j/68+.005*t,l=(j%4?1.13:1.71)*rr;
  seg(sunX+rr*C(ang),sunY+rr*S(ang),sunX+C(ang)*l,sunY+S(ang)*l,ivory,.33+.25*light,j%4?.82:1.39)
 }
 ring(sunX,sunY,rr-7,ivory,.66,1.5);ring(sunX,sunY,rr-11,ivory,.31,1.1)
 point(sunX,sunY,rr-17,tint(ivory,'#deffff',lunar),.10+.87*light)
 if(lunar>0){
  haze(sunX,sunY,228,'#ccffff',lunar*.48)
  for(let i=0;i<24;i++){
   let r=72*noise(92+i),x=sunX+r*C(3.14*i*.93),y=sunY+r*S(3.14*i*.93);
   point(x,y,3+8*noise(37*i+5),skyMid,.068*lunar)
  }
 }
 crescent(sunX,sunY,rr*.75,ivory,1-.94*light)
 for(let i=0;i<19;i++){
  let x=(noise(808+i)*2200+.8*t+2210-.051*camX)%2200-320,y=124+noise(14+i)*295
  oval(x,y,101+73*noise(i+148),1.5+noise(807+i)*3,ivory,.17)
  oval(x-34,y-9,67,1.1,ivory,.22)
 }
 // Distant, slow-moving terraces. Their paths are cut out of the hillside.
 let horizon=519-.105*camY;
 function topiary(x,y,r,c,d,n,accent){
  let who=n%3;
  seg(x,y,x,y-r*.65,night,.94,r*.054)
  if(who===1){
   form(c,[[x,y-r*1.86],[x-r*.12,y-1.41*r,x-r*.26,y-.97*r,x-r*.22,y-.75*r],
    [x-r*.15,y-.33*r,x+r*.29,y-.54*r,x+r*.22,y-.83*r],
    [x+r*.26,y-1.19*r,x+.16*r,y-1.37*r,x,y-r*1.86]])
  }else if(who===2){
   oval(x,y-r*.91,r*.51,r*.54,c);
   oval(x,y-r*1.43,r*.33,r*.31,c);
  }else oval(x,y-r,r*.42,r*.92,c);
  if(accent){
   seg(x,y-r*.52,x,y-r*1.67,d,.76,1.2)
   for(let j=0;j<7;j++){
    let dx=r*.165*(j%2?1:-1),p=y-r*(.56+j*.124);
    seg(x,p,x+dx,p-r*.19,d,.71,1);point(x+dx,p-r*.19,2.4,d,.91)
   }
  }
 }
 for(let k=0;k<2;k++){
  let pc=tint(k?'#123b52':'#305673',k?'#783356':'#a9495b',goldHour),fc=tint('#469e98','#ed9951',goldHour),h=horizon-95+89*k,
      px=camX*(.10+k*.09),hill=x=>h+51*C((x+px)*.007+k*.4)+19*S((x+px)*.013);
  let outline=[[-60,903]];
  for(let i=-1;i<36;i++){let x=i*45;outline.push([x,hill(x)])}
  outline.push([1540,923]);form(pc,outline,.83)
  for(let i=-1;i<28;i++){
   let x=((i+3)*73-px+2117)%2117-171,y=hill(x),d=noise(i+k*29+126)*83+42;
   topiary(x,y+5,d,pc,fc,i+9,k===1&&i%3===0)
   if(i%3===1){
    let u=x+38,y2=hill(u),w=23;
    rect(u-w,y2-57,w*2,70,pc)
    form(pc,[[u-w-6,y2-55],[u-28,y2-100,u-4,y2-63,u,y2-122],[u+5,y2-75,u+32,y2-91,u+w+6,y2-55]])
    diamond(u,y2-122,8,2.8,ivory,.83);
    for(let j=-1;j<=1;j++){rect(u+11*j-2,y2-44,4,16,ivory,.46);point(u+11*j,y2-44,2,ivory,.45)}
   }
  }
  for(let k=0;k<4;k++)path(58,u=>[u*1460,hill(u*1460)+k*14+2],fc,k%2?1:2,.52)
 }
 rect(0,horizon+58,1440,425,wash(0,horizon+58,0,820,skyLo,sea,night),.84)
 for(let i=0;i<62;i++){
  let u=noise(578+i),y=horizon+61+271*u,x=sunX+(noise(19+i)-.5)*(214+u*601)+29*S(t*.87+17*i)
  oval(x,y,noise(940+i)*66+3,.92+u*2,ivory,(1-u)*(.15+.51*noise(i+75)))
 }
 // Distant labyrinth, projected onto the lake. The audible bass disturbs the rings.
 let rx=697-.08*camX,ry=horizon+147;
 start(rx,ry,0,1,.206);
 for(let j=0;j<19;j++){
  let r=65+j*34+3*pulse;
  for(let i=0;i<5;i++){
   let a=T*i/5+.063*j+.002*q+((j%2)*.13);
   ring(0,0,r,ivory,.22+.11*pulse,7,a,a+T/5-.095);
   if(j&&i%2===j%2)seg((r-34)*C(a),(r-34)*S(a),r*C(a),r*S(a),ivory,.31,7)
  }
 }
 stop()
 let stage2=ease((q-48)/2)*(1-ease((q-70)/4)),
     stage3=ease((q-72)/4)*(1-ease((q-94)/8));
 // The quick inversion scatters little leaves above the canopy.
 if(stage2>0&&routes[1]){
  for(let j=0;j<35;j++){
   let h=(t*.21+noise(j+812))%1,
       x=20+noise(j+94)*1296+131*S(h*PI),y=825-862*h;
   petal(x,y,12+14*noise(j+13),7,4*h*PI+j,
       j%3?'#9ad66c':gold,ivory,.8*S(PI*h)*stage2)
  }
 }
 if(stage3>0&&!routes[2]){
  // Three branches of lightning follow the three answering entries.
  // Animate each trace along its course. No full-screen flash.
  for(let j=0;j<3;j++){
   let dt=q-75-j*3,u=ease(dt/.86),opacity=(1-ease((dt-.85)/2.56))*stage3;
   if(dt<=0||opacity<=0)continue
   let x0=[983,411,1052][j],len=11*u;
   let z=k=>[x0+83*(noise(j*101+k)-.5)-k*11,22+k*38];
   for(let k=1;k<=len;k++){
    let [x,y]=z(k),[x1,y1]=z(k-1);
    seg(x1,y1,x,y,silver,opacity*.42,8);seg(x1,y1,x,y,ivory,opacity*.81,1.7)
    if(k%3===1){
     seg(x,y,x+58,y+25,silver,opacity*.68,1.5)
     seg(x+58,y+25,x+51,y+49,ivory,opacity*.78,1.14)
    }
   }
  }
  for(let j=0;j<135;j++){
   let dy=(t*.96+noise(j+185))%1,
       x=1692*noise(489+j)-236*dy,y=916*dy-52;
   seg(x,y,x-7,y+19+14*noise(j),silver,.4*stage3,.66+noise(j+738))
  }
 }
 if(stage3>0&&routes[2]){
  for(let j=0;j<49;j++){
   let h=(t*.097+noise(j+441))%1,x=1470*noise(j+991)+19*S(t+j),
       y=638-566*h+noise(j)*54;
   let a=S(PI*h)*stage3*(.88+.12*S(t*4+j));
   point(x,y,2.35+2*noise(j+44),ivory,a);haze(x,y,21,ivory,a*.48)
  }
 }
 // Quiet the scenery behind the final illuminated plan.
 rect(0,0,W,H,'#04162c',.59*end)
 const rim=tint('#0d2635','#1e2838',light)
 // Blackbird joint. Both wings carry a different layer of gold filigree.
 function bird(x,y,fly,turn,sz){
  let loud=lim(glow[q<6?1:0]*1.06),flap=fly*S(t*8.1)+.087*S(t*1.33),
      tilt=.041*S(t*2.8)-fly*.137+.08*turn;
  start(x,y,tilt,sz)
  function wing(back){
   let wide=back?1:.94,a=fly*(.88+.56*flap)*(back?.83:1.14),tint=back?'#113443':'#163c50';
   start(back?-7:8,back?-9:0,a-.053,wide,wide)
   for(let j=0;j<6;j++){
    let phi=PI-.59+j*(.117+.065*fly),r=105+j*5+14*fly-6*S(j*.73);
    petal(-6,10,r,13.2,phi,j%2?night:tint,back?'#439779':gold);
    if(!back)diamond(-6+C(phi)*r*.84,10+S(phi)*r*.84,6,2.8,j%2?ivory:verdigris,.95,phi+PI*.5)
   }
   if(!back){
    form('#134554',[[41,-8],[3,-54,-77,-35,-97,21],[-35,11,20,45,41,-8]],1,seed,1.6)
    for(let j=0;j<3;j++){
     let px=14-j*29,py=-5+2*S(j*4.4);
     petal(px+11,py,44,16,3.32+j*-.18,j%2?night:'#287466',gold)
     point(px-17,py-j,4,ivory)
    }
   }
   stop()
  }
  let heel=1-fly;
  for(let j of [-1,1]){
   let x=3+j*18,h=58*heel+17*fly;
   seg(x,15,x-8*fly,h,gold,1,3)
   seg(x-7*fly-7,h,x-7*fly+18,h,gold,1,2.8)
  }
  for(let j=0;j<3;j++)petal(-35,6,122+j*8,11,2.95-.07*j+.08*S(t*2.32),night,verdigris)
  wing(true);
  form(night,[[-93,14],[-72,-28,39,-68,64,-55],[101,25,35,57,-36,33],[-57,25,-70,18,-93,14]],1,gold,2.03)
  for(let j=0;j<9;j++)diamond(20+j*5,24-j*3.7,5,2.2,j%2?gold:seed,.92,.52)
  start(44,-27,-.11+.14*S(1.5*t+.16)+.1*turn-.12*loud)
  point(0,-9,38,night);ring(0,-9,38,gold,.95,1.8,-3.23,-.17)
  form(gold,[[28,-21],[82,-17],[29,-9]])
  start(30,-10,.024+.24*loud);form(seed,[[0,0],[46,-4],[15,6],[0,8]]);stop()
  ring(9,-19,11,gold,.98,2.5);point(12,-20,4,ivory)
  let blink=(t+.81)%4.2;
  if(blink<.146){oval(9,-19,12,14,night);seg(-2,-19,18,-19,gold,.94,2)}
  for(let j=0;j<4;j++)petal(-9,-36,34+j*4,5,3.49+j*.17,night,gold)
  for(let j=0;j<4;j++)diamond(3-j*7,1+j*3.4,4,1.7,verdigris,.93,-.39)
  stop();wing(false);stop()
 }
 // A trellis drawn on the same coordinates as the score.
 start(720,405,0,scale);g.translate(-camX,-camY)
 function branch(b){
  let sx=b.from.x,sy=b.from.y,ey=b.y,dir=b.bit?-1:1,selected=b.lit;
  if(sx+L+130<minX||sx-90>maxX)return
  let bq=24*b.i,d=selected?flight((q-bq)/24):0,pen=selected?.93:.47,
      stem=selected?'#071e2a':'#183445',underside=b.bit?gold:silver;
  let twig=u=>[sx+u*L,trunk(b,u)];
  let trace=(from,to,c,w,a)=>path(37,u=>twig(mix(from,to,u)),c,w,a);
  let width=32-5*b.i;
  if(selected&&end>.001)trace(0,1,b.bit?gold:silver,56,end*.18)
  trace(0,1,stem,width+8,.86)
  trace(0,1,b.bit?'#704941':'#27615e',width,.88)
  trace(0,1,underside,1.6,pen)
  if(d>.003){
   trace(0,d,night,width+9,1)
   trace(0,d,'#137661',width,1)
   trace(0,d,ivory,5.8+8.9*end,.98)
  }
  // Traces of unchosen routes remain as unripened copper and enamel buds.
  for(let j=0;j<19;j++){
   let u=.048+j*.05,[x,y]=twig(u),key=b.i*9000+b.k*317+j*11,
       v=j%2?1:-1,alive=lim((d-u)*39),lit=alive>.002,
       angle=-v*(.33+.59*noise(key))+.08*S(t*.89+j),
       radius=31+47*noise(key+29)+10*alive;
   let c=lit?(j%3?'#4ba87d':'#098776'):b.bit?'#6c5556':'#226167';
   petal(x,y,radius,16+9*noise(key+66),angle,c,lit?ivory:underside,.59+.4*alive)
   if(j%3===1){
    let a=v*1.34,h=48+58*noise(key+21),u=x+h*C(a)+19*S(t*.44+j),w=y+h*S(a);
    bez(x,y,x+8,y+h*v*.6,u+32,w,u,w,stem,.95,5.9);
    petal(u+29,w-v*8,39,11,v*.87,c,underside)
    if(lit)rosette(u,w,17,6,j%2?gold:'#fb7459',ivory,.95,t*.09+j)
    else {point(u,w,8,stem);ring(u,w,8,underside,.64,1.21)}
   }
   if(lit){
    point(x,y,4,ivory,.98)
    if(j%4===2||b.i===1&&!b.bit&&j%3===0)growth(b,x,y,j,u,alive)
   }
  }
  // Small palms in the spandrels echo the turn of the branches.
  let ax=sx+90,ay=trunk(b,.108),wind=.08*S(t*.81+sx);
  start(ax,ay,wind,1,dir);
  let col=selected?'#0d8a6b':'#244d50';
  bez(0,0,76,56,37,147,133,99,night,.85,9);
  bez(0,0,76,56,37,147,133,99,underside,.81,1.32);
  for(let j=0;j<6;j++)petal(127,99,52+11*S(j),11,-1.36+.57*j,col,underside,.8)
  point(127,99,7,underside,.9);stop()
 }
 // All paths are fixed, independent of which choice is playing.
 for(let b of branches)if(!b.lit)branch(b)
 for(let b of branches)if(b.lit)branch(b)
 function gate(a,j,k){
  let x=a.x,y=a.y,reached=j===0||j<=4&&row[j]===k&&q>=j*24-4,
      radius=j===0?55:j===4?39:47,
      z=reached?1:.61;
  if(x<minX-156||x>maxX+156)return
  let right=j===4,c=right?(a.bit?gold:silver):ivory,hang=right?0:82;
  if(hang>0){
   seg(x,y,x,y+hang,night,.98,7);seg(x,y,x,y+hang,ivory,.89,1.5)
   for(let i=1;i<6;i++)diamond(x,y+i*10,5,3,gold,.96)
  }
  start(x,y+hang,.03*S(t*.91+k));
  if(reached)haze(0,0,141,c,.52)
  point(0,0,radius+7,night,.96);ring(0,0,radius+2,c,.92,2.2)
  ring(0,0,radius-5,c,.66,1.14)
  for(let h=0;h<12;h++){
   let u=T*h/12+PI/12;
   diamond(C(u)*radius,S(u)*radius,8,2.5,c,.88,u+.5*PI)
  }
  if(right)imageOf(0,0,3,+a.bit,25,z)
  else rosette(0,0,radius*.67,7,reached?'#ff7059':'#6e897c',gold,1,q*.031);
  if(reached){ring(0,0,radius+14,c,.77,1.7);point(0,0,4,ivory,.9)}
  if(hang>0){seg(0,radius+6,0,radius+37,c,.93,1.5);diamond(0,radius+40,19,7,c,.97)}
  stop()
 }
 for(let j=0;j<5;j++)levels[j].forEach((a,k)=>gate(a,j,k))
 // One unambiguous emblazoned choice above, the other below. Both face the bird.
 for(let j=1;j<=3;j++){
  let x=j*L;if(x<minX-225||x>maxX+225)continue;
  for(let a of levels[j]){
   let chosen=a.k===row[j]&&q>=j*24-10&&q<=j*24+16;
   if(!chosen)continue
   for(let i=0;i<2;i++){
    let y=a.y+(i?-1:1)*154,x1=x+231,
        alpha=ease((q-j*24+10)/5)*(1-ease((q-j*24-3)/8)),
        active=q<j*24||routes[j-1]===i,
        r=31+6*lim(glow[i?0:3]),c=i?gold:silver;
    if(alpha<.01)continue
    alpha*=active?1:.3;
    point(x1,y,r+10,night,alpha)
    ring(x1,y,r+11,c,alpha,2)
    haze(x1,y,107,c,.49*alpha)
    imageOf(x1,y,j,i,r,alpha)
   }
  }
 }
 // Each sounding part prints a separate trail. Note order and pitches are
 // part of the drawing, including in the pulled-back view of the final tree.
 let chord=[71,64,56,45],pitch=0
 for(let i=0;i<4;i++){
  let x0=null,y0=null,color=fruit[i],f=pin(i),off=i<2?-1:1;
  for(let n of m.lines[i]){
   if(n[0]>t)break;
   let age=t-n[0],attack=X(-6*age),p=n[2]-chord[i];
   if(i===(q<6?1:0))pitch=mix(pitch,p,ease(age/.21))
   if(n[5]>=96)continue;
   let [x,y]=atBranch(M(0,n[5]));
   if(x<minX-11||x>maxX+11)continue
   let a=lim(age/1.8),dy=off*(i===0||i===3?88:46)-p*2.13;
   x+=17*C(n[5]*1.18+i*4.1);y+=dy*(.2+.8*ease(a))+.5*S(t+n[5]);
   let power=lim(n[3]/70,.41,1.17)*f*(1-.26*end)
   if(x0!==null&&A(x-x0)<125)seg(x0,y0,x,y,color,.36*power,1.56)
   x0=x;y0=y;
   let R=5.7+4*power+7*attack
   if(age<2.4)haze(x,y,R*5,color,power*.69)
   if((n[7]&&end<.81)||age<2.1)rosette(x,y,R,5,color,ivory,power,.2*t+age)
   else {point(x,y,R*.58,color,power);point(x,y,R*.23,ivory,power)}
  }
 }
 // The coda answers from the eighth of the garden that the bird reached.
 let tip=levels[4][row[4]];
 if(q>=96){
  // At each remembered answer a small seal is hung on the chosen bough.
  for(let j=1;j<=3;j++){
   const i=routes[j-1],a=levels[j+1][row[j+1]],u=.52,
         when=[0,96,102,114][j],weight=ease((q-when)/2.45),
         cx=(j+u)*L,cy=trunk(a,u)+(i?-1:1)*(j<3?186:91);
   if(!weight)continue;
   let r=54+15*weight+9*X(-M(0,q-when));
   seg(cx,trunk(a,u),cx,cy,ivory,.84*weight,3.4)
   haze(cx,cy,r*2.5,i?gold:silver,.62*weight)
   point(cx,cy,r,night,weight);ring(cx,cy,r,i?gold:silver,.98*weight,3.5)
   ring(cx,cy,r-8,i?gold:silver,.72*weight,1.5)
   imageOf(cx,cy,j,i,r*.81,weight)
  }
  for(let i=0;i<4;i++){
   let a=fruit[i],k=0;
   for(let n of m.lines[i]){
    if(n[5]<96)continue;if(n[0]>t)break;
    let dt=t-n[0],u=ease(dt/1.94),ang=((k++/8+i*.25)*T)+.042*t,
        r=(105+(n[2]-chord[i])*2+13*i)*u;
    let x=tip.x+r*C(ang),y=tip.y+.74*r*S(ang)
    seg(tip.x,tip.y,x,y,a,.57*pin(i),2.52)
    if(dt<3)rosette(x,y,12+8*u,7,a,ivory,.96*pin(i),ang)
    else {point(x,y,10,a,.93*pin(i));point(x,y,4,ivory,.87*pin(i))}
   }
  }
 }
 let riding=lim(1.78*S(PI*birdStep));
 let aloft=(78+8*S(t*2.4)+pitch*1.4)*riding+8*arrive;
 let size=.84+.15*riding+.77*end;
 let py=birdY-56*size-aloft+2*C(1.36*t);
 let px=birdX-18+17*riding+31*arrive;
 if(q>96){
  let u=lim((q-96)/21),away=ease((q-96)/5),home=ease((q-101)/16);
  // A loop crosses the record of the walk. At the last chord the bird
  // lands on the other side of the first fork and can set out again.
  let target=L-195;
  px=mix(mix(px,camX+254/scale,away),target,home);
  let uplift=camY+(-122+63*S(u*T-.52))/scale,
      perch=trunk(levels[1][0],target/L)-56*size;
  py=mix(mix(py,uplift,away),perch,ease((q-111)/6));
  py=lim(py,camY-241/scale,camY+185/scale);
  riding=lim(2.1*S(PI*u));
 }
 let reverse=q>96?1-2*ease((q-100.4)/1.08)+2*ease((q-114.84)/.62):1;
 if(reverse<0)reverse=N(-.64,reverse);else reverse=M(.64,reverse)
 start(px,py,0,reverse,1)
 bird(0,0,riding,lim((p-.85)*5),size)
 stop()
 stop()
 // The foreground is a dark punched-paper border. The four blooms at the
 // margins retain the players' colours even while the camera is moving.
 for(let side=0;side<2;side++){
  start(side?1440:0,0,0,side?-1:1,1)
  for(let j=0;j<2;j++){
   let i=side*2+j,c=fruit[i],a=lim(glow[i]*1.5)*pin(i),
       finial=63+19*S(.73*t+i)+13*a;
   start(0,j?810:0,0,1,j?-1:1);
   bez(-12,466,45,357,10,125,finial,99,rim,.96,12)
   bez(-12,466,45,357,10,125,finial,99,ivory,.52,1.2)
   for(let k=0;k<12;k++){
    let u=k/12,x=67*(1-u)**2+7+3*S(k),y=107+29*k;
    petal(x,y,86-36*u+11*S(k),22,-.99+.48*S(.53*t+k*2.5),k%2?sea:night,verdigris,.96)
   }
   haze(finial,109,112,c,a*.62)
   rosette(finial,109,22+12*a,7,c,ivory,.92,.09*t+i)
   stop()
  }
  stop()
 }
 let shade=g.createRadialGradient(720,381,348,718,390,884);
 shade.addColorStop(0,'#06172600');shade.addColorStop(1,'#061626');rect(0,0,W,H,shade,.63)
}
