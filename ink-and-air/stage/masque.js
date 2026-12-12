/*
 * Three little theatres. The figures are jointed cutouts. Their joints and
 * props have no hidden states. A seek halfway through a theft still works.
 * Install in the Theatre closure before the scene table.
 */
const Masque=(()=>{
 const tar='#171429',brass='#e7a643',leaf='#ffe7a4',vellum='#ffefcb',blk='#0b1122'
 function flat(c,a=1){g.fillStyle=c;g.globalAlpha=lim(a)}
 function box(x,y,w,h,c,a=1){flat(c,a);g.fillRect(x,y,w,h)}
 function oval(x,y,w,h,c,a=1,r=0){
  if(a<=0||w<=0||h<=0)return;
  g.beginPath();g.ellipse(x,y,w,h,r,0,T);flat(c,a);g.fill()
 }
 // An array of anchors, quadratic segments and cubic segments
 function cut(c,p,a=1,col=null,width=1){
  g.beginPath();g.moveTo(...p[0]);
  for(let i=1;i<p.length;i++){
   const z=p[i];
   if(z.length===2)g.lineTo(...z);else if(z.length===4)g.quadraticCurveTo(...z);else g.bezierCurveTo(...z)
  }
  g.closePath();flat(c,a);g.fill();if(col)stroke(col,width,a)
 }
 function pivot(x,y,rot=0,sx=1,sy=sx){g.save();g.translate(x,y);g.rotate(rot);g.scale(sx,sy)}
 function pop(){g.restore()}
 function grad(x,y,u,w,...cc){
  let gr=g.createLinearGradient(x,y,u,w);cc.forEach((c,k)=>gr.addColorStop(k/(cc.length-1),c));return gr
 }
 function curve(x,frames){
  let [a,start]=frames[0];
  for(let i=1;i<frames.length;i++){
    const [b,end]=frames[i];if(x<=b)return mix(start,end,ease((x-a)/(b-a)));a=b;start=end
  }return start
 }
 function swell(x,start,rise,fall,end){return ease((x-start)/(rise-start))*ease((end-x)/(end-fall))}
 function attack(i,k=4){let o=last[i];return o?X(-k*(t-o[0])):0}
 function voice(i){return solo<0||solo===i?1:.16}
 
 function edge(r=805,a=.64){
  const d=g.createRadialGradient(720,370,r*.38,720,385,r);d.addColorStop(0,'#0e102000');d.addColorStop(1,blk);box(0,0,W,H,d,a)
 }
 function archWindow(x,y,w,h,c,a=1){
  cut(c,[[x-w,y],[x-w,y-h],[x-w,y-h-w*1.35,x+w,y-h-w*1.35,x+w,y-h],[x+w,y]],a)
 }
 function venice(lit){
  box(-350,-260,2140,1230,grad(0,-52,0,519,'#281831','#7c3455','#dc6254','#ffc06d'))
  let sy=369-134*lit;
  haze(705,sy,535,'#ffac50',.77);point(707,sy,107,leaf,.86);point(707,sy,95,'#fff4bf',.64)
  for(let i=0;i<48;i++){
   let ang=i*T/48+q*.00083,ex=C(ang),ey=S(ang),d=180+noise(i+90)*200;
   seg(707+ex*114,sy+ey*114,707+ex*d,sy+ey*d,leaf,.38,.95);
   if(i%3===0)diamond(707+ex*124,sy+ey*124,6,2.5,leaf,.7,ang+PI/2)
  }
  for(let j=0;j<14;j++){
   let x=(noise(j+674)*2000+t*(2+j%2))%2000-260,y=104+noise(j+372)*256;
   oval(x,y,64+noise(j*19+6)*100,1.2+noise(2*j+4)*2.4,leaf,.29)
   oval(x-31,y-8,55,1,leaf,.28)
  }
  for(let i=0;i<44;i++){
   let x=i*35,y=409-noise(i+31)*58,w=18+noise(i+77)*24;
   box(x,y,w,445-y,'#ab4951');cut('#ab4951',[[x-3,y],[x+w/2,y-11],[x+w+4,y]])
  }
  function dome(x,y,r,c){
   box(x-r*.9,y,r*1.8,456-y,c);
   cut(c,[[x-r,y],[x-r*.99,y-r*.86,x-r*.35,y-r*.67,x,y-r*1.41],[x+r*.35,y-r*.67,x+r*.99,y-r*.86,x+r,y]])
   seg(x,y-r,x,y-r*1.87,c,1,2);point(x,y-r*1.58,3.4,c)
   for(let i=-2;i<=2;i++){
    let u=x+i*r*.32;
    archWindow(u,y+r*.61,r*.068,r*.30,'#ea8758',.56)
    if(i)bez(u,y-1,u,y-r*.53,x,y-r*.95,x,y-r*1.35,leaf,.24,1)
   }
   box(x-r,y,r*2,4,'#985052')
  }
  for(let [x,y,r]of [[508,364,36],[605,371,42],[567,334,50],[670,408,18],[772,396,25],[862,377,18],[934,354,30]])dome(x,y,r,'#663047')
  box(806,286,34,165,'#55253c');box(798,302,50,4,'#8e4151');box(800,267,46,8,'#61263f');
  cut('#562539',[[799,277],[823,219],[848,277]])
  seg(823,225,823,202,'#55253c',1,1.8);point(823,214,4,leaf)
  box(802,275,42,26,'#632b41');for(let i=0;i<3;i++)archWindow(809+i*13,298,3.8,13,'#f6b668')
  box(806,309,8,132,'#9b4b50')
  for(let i=0;i<10;i++){
   let x=366+i*77,y=399-12*noise(i+22);
   box(x,y,74,448-y,'#492038')
   for(let j=0;j<5;j++)archWindow(x+8+j*14,y+24,3,11,'#ec9753',.15+.4*noise(i*15+j))
  }
  box(-320,440,W+640,490,grad(0,440,0,663,'#e98c61','#9b495b','#40253e','#19182b'))
  for(let j=0;j<99;j++){
   let y=442+noise(j+8111)*216,x=714+(noise(j+2111)-.5)*(134+1.4*(y-436))+11*S(.73*t+99*j);
   oval(x,y,3+noise(j+291)*42,.6+noise(j)*1.51,leaf,.15+.43*noise(j+1129))
  }
  for(let j=0;j<83;j++){
   let y=441+noise(j+444)*208,x=444+noise(j+534)*557+10*C(t*.5+99*j);
   oval(x,y,6+noise(j+221)*43,1.6,'#321c36',.24)
  }
  // A gondolier crosses twice. His oar takes four beats per stroke.
  let p=(q+25)%115/115; pivot(359+p*749,488+19*p+1.6*S(q*PI*.5),.025*S(q*PI*.5),.78+.29*p)
  cut(tar,[[-94,-24],[-72,1,39,7,98,-19],[67,13,-70,16,-94,-24]])
  pivot(-56,-2,.16*C(q*PI*.5));point(1,-38,5,tar);oval(0,-42,10,2,tar);cut(tar,[[-6,2],[-4,-34],[5,-33],[10,1]])
  seg(-15+13*C(q*PI*.5),-31,-44+23*C(q*PI*.5),18,tar,1,2.7);seg(0,-29,-20+13*C(q*PI*.5),-23,tar,1,5);pop();pop()
 }
 function valance(){
  for(let j=0;j<2;j++){
   pivot(j?1440:0,0,0,j?-1:1,1);
   for(let k=0;k<6;k++){
    let x=590-k*76;
    let b=[[0,0],[x,-70],[x*.68,81,x*.42,137,0,144]];
    cut(grad(0,-50,5,144,'#281126','#9c2a41','#47142d'),b,1,'#cc793d',1.6);
    cut('#490e22',[[0,-63],[x,-86],[x*.68,70,x*.42,118,0,129]],.7)
   }
   for(let j=0;j<5;j++){
    let x=205-25*j;
    let c=grad(0,0,x,0,'#211027','#531333','#bb3344','#641832','#240e27');
    cut(c,[[0,-66],[x+57,-42],[x+14,266,72,364,46,441],[62,513,x+2,641,x+2,861],[0,861]],1,'#63172e',1.6)
   }
   for(let i=0;i<3;i++)bez(-15,412+i*5,22,434+i*5,70,427+i*5,114,379+i*5,brass,.8,3)
   for(let i=0;i<9;i++)seg(108,397,104+i*4,478-3*S(i),i%3?brass:leaf,.95,3.3)
   point(109,393,14,brass);ring(109,393,11,leaf,.83,2);point(109,390,5,leaf)
   pop()
  }
 }
 function plumes(x,y,h,angle,c){
  pivot(x,y,angle,h/100);
  cut(c,[[0,0],[-8,-16,-28,-39,-10,-62],[-5,-49],[-9,-68,-6,-82,6,-100],[26,-70,26,-60,13,-42],[22,-49],[17,-30,2,-24,0,0]])
  bez(0,3,2,-21,9,-66,7,-91,leaf,.81,2)
  for(let i=0;i<5;i++)seg(5,-24-8*i,14,-40-9*i,leaf,.44,1.4);pop()
 }
 function crown(r){
  pivot(0,0,r);let gold=grad(-57,0,57,0,'#b45b28','#f6b842','#ffed9a','#cd6d27','#f2b755')
  cut(gold,[[-44,0],[-56,-51],[-26,-30],[0,-69],[26,-30],[56,-51],[44,0]],1,tar,3)
  for(let [x,y] of [[-56,-51],[0,-69],[56,-51]]){point(x,y,6,tar);point(x,y,4,leaf)}
  for(let i=-1;i<2;i++)diamond(30*i,-17,10,6,i?'#822935':'#164754',1)
  seg(-44,-6,44,-6,leaf,.94,3);pop()
 }
 const feather=['#e0615b','#25aaa2','#dd7848','#a04765'],lashes=['#8f233e','#103753','#872736','#401e3d']
 function singer(i,f,startle,bow){
  let frown=i>=2?1:-1,w=attack(i,5),hum=.5+.5*S(t*2.1+1.3*i),body=feather[i],low=lashes[i];
  let z=f+.15*w,plump=i===3?1.29:i===1?.87:1;
  // Cape and fan of primaries.
  pivot(0,0,0,plump,1);
  for(let j=0;j<5;j++)plumes(-40,90,109-j*7,-1.98+.3*j+.15*f,j%2?low:body);
  cut(grad(-75,0,75,0,low,body,low),[[-108,169],[-85,20,-64,7,3,-4],[92,-1,86,78,100,169]],1,tar,4)
  for(let j=-3;j<4;j++){
    let x=j*19;bez(x*.65,5,x,43,x*1.6,139,1.53*x,162,leaf,.38,1.22)
  }
  for(let j=0;j<4;j++){point(40,53+24*j,6,tar);point(39,52+24*j,4,brass)}
  // A hand-held Venetian fan, snapping open with the attack.
  pivot(-30,76,-.39+.31*z);
  for(let j=0;j<7;j++){
   let a=-.96+j*(.22+.055*w);let x=S(a)*97,y=-C(a)*84;
   cut(j%2?low:body,[[0,15],[x-15,y+8],[x,y-21],[x+15,y+3]],.97,tar,1.8);
   seg(0,14,x,y-12,leaf,.9,1.4);oval(x,y-6,4,9,brass,1,a)
  }
  point(0,12,7,brass);pop();pop();
  // Neck, ruff and hinged mask.
  box(-23,-66,51,95,low)
  for(let j=-6;j<=6;j++){
   let a=j*.211;
   oval(5+S(a)*58,-18+C(a)*34,12,24,tar,1,-a)
   oval(5+S(a)*58,-18+C(a)*34,10,22,j%2?vellum:'#e3ab71',1,-a)
  }
  pivot(1,-54,.13-.18*z+.1*(1-hum)+bow);
  let eyes=ease(lim((q*.5+i*.71)%6*8))*ease((6-(q*.5+i*.71)%6)*8)
  if(startle>.18)eyes=1;
  // Plumed hats. The two choirs wear their trimmings mirrored in colour.
  if(i<2)for(let k=0;k<4;k++)plumes(-34,-31,84+13*k,-1.68+k*.39+.15*z,k%2?body:brass)
  if(i===3){
   for(let k=0;k<6;k++){
    let x=-29-30*S(k*.6),y=-24-43*C(k*.6);
    point(x,y,23,tar);point(x,y,20,'#ffe6bd');ring(x,y,11,'#ae7154',.8,2.5,-2.9,2.4)
   }
  }
  if(i===2)plumes(-26,-33,83,-1.56+.26*z,brass)
  let mask=grad(-39,-56,52,-6,low,body,body);
  oval(4,-22,57,59,tar);oval(5,-23,54,56,mask);
  cut(vellum,[[-27,-50],[-7,-68,23,-64,42,-52],[64,-15,45,4,36,19],[8,30,-21,3,-27,-50]])
  if(i===2||i===3){
   cut(tar,[[-83,-77],[-26,-62],[-3,-97],[44,-74],[69,-95],[40,-48],[-49,-53]],1,brass,2.7)
   seg(-52,-60,38,-55,leaf,.9,2);diamond(-12,-75,13,8,brass,1)
  }else{
   ring(-7,-24,52,leaf,.95,6,3.36,5.09);
   point(-55,-51,12,brass);point(-55,-51,6,low);
   oval(-52,-15,9,18,leaf);diamond(-52,10,12,6,body,.96)
  }
  cut(tar,[[-51,-39],[-63,-52,-19,-37,-4,-50],[20,-59,39,-54,48,-39],[45,-17,30,-7,8,-13]])
  oval(18,-33,19,17*eyes,vellum)
  let look=(startle>.5?-5:6);
  oval(18+look,-34+2*hum,7.3,11*eyes,tar)
  if(eyes>.6)point(21+look,-38,2.7,leaf)
  let brow=-45-startle*14-3*z;
  bez(-1,brow+4,18,brow-11,35,brow+frown*4,45,brow+6*frown,tar,1,5)
  // Two cut pieces for the beak. The upper jaw recoils, the lower jaw sings.
  let L=[113,105,128,111][i]
  pivot(38,-7,.09+.37*f+.08*w)
  cut('#c06735',[[-8,-4],[L-39,0],[18,16,0,14,-8,-4]],1,tar,2.4);pop()
  pivot(36,-8,-.07*f)
  cut(grad(-8,-22,0,5,brass,leaf,brass),[[-9,3],[11,-31,L-44,-25,L-32,1],[L-37,-5,25,-5,-9,3]],1,tar,2.6);point(15,-12,3,tar);pop()
  if(i===3){ring(19,-35,23,brass,1,2.8);bez(1,-19,-13,24,-51,58,-59,6,brass,.9,1.7)}
  if(i===1)diamond(-8,1,8,5,body)
  pop()
 }
 function choirs(){
  const duel=swell(q,69,72,91,94),end=ease((q-143)/18),duck=swell(q,107.87,108.33,110.84,114);
  let scale=curve(q,[[0,1.62],[7,1.44],[10,1.33],[13,1.26],[16,1.54],[24,1.4],[32,1.01],[43,1],[49,1.1],[65,1.01],[71,1],[86,1.16],[92,1.02],[96,1.16],[102,1.07],[105,1.36],[107.85,1.65],[108.8,1.58],[110.3,1.22],[118,1.04],[129,1],[149,1.09],[157,1],[177,1.08],[184,1]]);
  let pan=curve(q,[[0,510],[7,440],[11,401],[13,432],[16,945],[24,992],[26,1020],[32,720],[70,720],[84,720],[92,720],[96,631],[100,748],[101,770],[104,670],[107.72,606],[108.77,817],[111,809],[117,720]]);
  let ycam=curve(q,[[0,386],[9,392],[16,384],[23,376],[30,405],[105,405],[108,363],[112,392],[118,405]]);
  pivot(720,405,0,scale);g.translate(-pan,-ycam);venice(end);
  const actors=[];
  // Back row stands on a second balcony, one body higher.
  for(let i=0;i<4;i++){
   let d=i>=2?1:-1,back=i===0||i===3,voiceOn=last[i],p=voiceOn?voiceOn[2]:[76,67,60,50][i];
   let f=lim(glow[i]*1.14),breath=0,neck=[76,67,60,50][i];
   for(let n of m.lines[i]){
     let dt=t-n[0];if(dt<0)break;
     neck=mix(neck,n[2],ease(dt/.139));
     let inhale=ease((dt+.006)/.079);
     breath=M(breath,inhale*(.78*X(-3.34*M(dt-.079,0))+.22*X(-7.3*M(t-n[1],0)))*lim(n[3]/71,.35,1.17))
   }
   p=neck;let sd=ease((q-[24,16,0,8][i]+1.3)/1.35);
   let y=(back?315:465)+(i>1?8:-8)-(p-[76,67,60,50][i])*2.23;
   let x=720-d*(back?447:216);
   let reaction=(i===2||i===3?duck:swell(q,95,96,99.5,101));
   let lean=duel*35+31*breath-(reaction*49)+11*S(q*.87+i*2.51);
   let shy=i===1?swell(q,105,107,107.75,108.45):0;
   actors[i]={i,f,breath,x:x+d*(lean+67*shy),y:y+shy*13+4*C(t*2.36+i)-breath*16-27*reaction+29*(1-sd),d,back,reaction}
  }
  // Each note's paper diamond follows the pitch contour, then turns toward the sun.
  for(let a of actors){
   let {i,f,d,x,y,reaction}=a;
   for(let n of m.lines[i]){
    let dt=t-n[0];if(dt<0)break;if(dt>3.5)continue;
    let u=dt/3.5,p=n[2],
      tx=x+d*(113+187*u)-d*39*u*u,
      ty=y-62-(p-[76,67,60,50][i])*3.2-90*u-60*S(u*PI),c=i>1?leaf:'#94ffe0';
    diamond(tx,ty,10-4*u,5-2*u,c,.89*(1-u*u)*voice(i),.61+1.72*u)
    if(n[7])ring(tx,ty,11+2*u,c,.85*(1-u)*voice(i),1.6)
   }
  }
  // A sliding spotlight singles out the entrant before each uproar.
  for(let i of [3,0,2,1]){
   let {x,y,f,d,reaction,back}=actors[i];let b=back?.92:1.12;
   let shine=.1+.56*f;
   haze(x,y-74,182,leaf,shine*voice(i))
   let bow= .43*(i===2?duck:0)+.34*ease((q-182)/1.71);
   pivot(x,y,0,d*b,b);singer(i,actors[i].breath,reaction,bow);pop();
   // Balcony end and gilded balusters.
   let dx=back?104:169,sy=back?418:594;
   pivot(720-d*dx,sy,0,d,1)
   let bx=back?-184:62;
   box(-637,0,bx+637,224,'#29172d')
   box(-637,0,bx+637,15,grad(0,0,0,15,brass,leaf,'#8e4f40'))
   box(-637,20,bx+637,3,brass);
   for(let k=0;k<(back?7:9);k++){
    let x0=bx-43-k*73;
    archWindow(x0,132,30,79,'#130e20')
    for(let j=0;j<2;j++){
     let x1=x0-30+j*60
     box(x1-2,31,4,124,brass,.55);diamond(x1,75,21,7,brass,.8)
    }
    diamond(x0,64,24,11,feather[i],.63);diamond(x0,64,14,5,leaf,.77)
   }
   box(bx-15,-9,24,189,'#63293c');box(bx-10,-9,6,189,brass);
   point(bx-3,-14,15,'#a05d31');point(bx-6,-17,12,brass);point(bx-9,-21,5,leaf)
   pop()
   if(solo>=0&&i!==solo)haze(x,y-71,266,blk,.94)
  }
  // The crown is a material E-flat. It is taken before its owner can resolve.
  let a=actors[2],b=actors[1],k=ease((q-107.56)/.66)-ease((q-152)/4);
  if(ed==='air'){
   k+=-swell(q,111.46,112.07,112.55,113.07)-swell(q,113.48,114.07,115.14,116);
   k+=ease((q-177)/1.3);
  }
  let h=4*k*(1-k);
  let x=mix(a.x-7,b.x+7,k),y=mix(a.y,b.y,k)-198-h*64-12*S(t*2.05);
  if(q>177&&ed==='air'){
   let steal=swell(q,177,178.3,180.49,181.16);
   x=mix(x,actors[0].x+13,steal);
   y=mix(y,actors[0].y-165,steal);k+=steal
  }
  y=M(y,ycam-305/scale);
  haze(x,y-12,136,'#ffce50',.75);pivot(x,y,0,.75);crown(.22*S(t*1.93)+k*T);pop()
  for(let j=0;j<4;j++)diamond(x+C(t*2+j*1.56)*59,y-18+S(t*2+j*1.56)*39,4+5*h,2.3,vellum,.75)
  pop();
  valance();edge(863,.53)
 }
 // XI. A four-colour press. Each part has a stamp and a register mark.
 // Read the paper to the left of the platen. It stops in the general pause.
 const oil='#162336',red='#e14328',ocher='#efad23',blue='#226594',green='#177a71',
       paper='#f8e8bd',pressColors=[red,blue,green,oil]
 function wire(p,c,w){
  g.beginPath();g.moveTo(...p[0]);for(let k=1;k<p.length;k++){
   let z=p[k];if(z.length===6)g.bezierCurveTo(...z);else if(z.length===4)g.quadraticCurveTo(...z);else g.lineTo(...z)
  }stroke(c,w,1)
 }
 function bolt(x,y,r,a=0,c=oil,b=paper){
  point(x,y,r+2,b);point(x,y,r,c);let x0=.63*C(a)*r,y0=.63*S(a)*r;
  seg(x+x0,y+y0,x-x0,y-y0,b,1,1.5)
 }
 function wheel(x,y,r,num,theta,c){
  pivot(x,y,theta);point(0,0,r*.89,c);
  for(let i=0;i<num;i++){g.rotate(T/num);box(-r*.55*PI/num,-r,r*1.1*PI/num,.19*r,c)}
  point(0,0,r*.62,oil)
  for(let i=0;i<6;i++){g.rotate(T/6);box(-.08*r,-r*.72,.16*r,.72*r,c)}
  point(0,0,r*.26,c);bolt(0,0,r*.14,0,oil,c);pop()
 }
 function springs(ax,ay,bx,by,c){
  let dx=bx-ax,dy=by-ay,r=Q(dx*dx+dy*dy);
  pivot(ax,ay,Math.atan2(dy,dx));let p=[[0,0]];
  for(let i=0;i<12;i++)p.push([r*(i+1)/13,i%2?6:-6]);p.push([r,0]);wire(p,c,3);pop()
 }
 function meter(i){
  let n=last[i];if(!n)return .36;
  return lim((n[2]-[71,64,60,36][i])/[17,27,21,29][i])
 }
 function fluct(i,u=1){
  let z=0;
  for(let n of m.lines[i]){
   let d=t-n[0];if(d<0)break;
   if(d<=.65)z=M(z,lim(n[3]/65,.44,1.1)*X(-8*d)*S(15*d+.21))
  }return u*z
 }
 function horn(blast,shame,stuck){
  let power=fluct(0),f=lim(glow[0]),a=meter(0),color=red;
  // A broad brass bell on a recoil spring with a curved return pipe.
  pivot(1031+20*power+66*blast-60*shame,207+23*shame+16*blast,.035+.089*f-.17*shame+.21*blast);
  let p=[[113,-24],[127,-24],[127,52,48,52],[0,52],[-12,52,-12,20],[-12,-14],[12,-33,47,-33],[108,-33],[163,-33,161,57,110,57],[45,57],[-120,57],[-175,57,-175,-8,-120,-8],[-76,-8]]
  wire(p,oil,29);wire(p,ocher,16);wire(p,paper,3)
  for(let i=0;i<3;i++){
   let x=-65+i*42,h=-86-(i===0?0:2)-21*stuck*(i===2)+13*power*(i+1)*.35;
   let d=blast*(84-i*19);
   box(x-12,-39,24,98,oil);box(x-7,-36,14,87,i===2?red:ocher);
   box(x-7,h,14,-h-32,oil);box(x-3,h,6,-h-32,paper)
   if(blast>0)springs(x,h+5,x+i*20*blast,h-d,oil);
   pivot(x+i*20*blast,h-d,blast*(i-1)*1.41)
   box(-18,-9,36,15,oil);box(-13,-6,26,7,red);pop()
  }
  seg(113,-12,209,-12,oil,1,27);seg(117,-12,209,-12,ocher,1,14);box(201,-31,16,38,oil)
  let L=-231-36*power-26*stuck;
  cut(ocher,[[L,-82],[-222,-28,-141,-22,-82,-22],[-82,2],[-137,2,-220,15,L,66]],1,oil,7)
  cut(paper,[[L,-74],[L+18,-34,-165,-25,-101,-18],[-109,-14],[L+33,-16,L+17,-28,L,-36]])
  oval(L,-8,26,79,oil);oval(L-1,-8,17,66,red);oval(L+4,-8,10,58,oil)
  for(let i=-2;i<3;i++){
   let dx=28+M(0,f-.08)*71*(1-A(i)*.12),c=blast>.1?paper:oil
   seg(L-43,-8+i*24,L-43-dx,-8+i*38,c,voice(0)*lim(f*1.7),i?5:11)
  }
  bolt(-84,-10,5,0,oil,paper)
  pop()
 }
 function reeds(i){
  let ob=i===2,f=fluct(i),n=last[i],a=meter(i),c=ob?green:blue;
  pivot(ob?422:411,ob?594+18*f:205-21*f,ob?-.094-.077*f:.11+.074*f)
  box(-197,-22,366,44,oil);box(-193,-17,368,34,c);
  box(-188,-13,350,5,paper,.78);
  if(ob){
    cut(paper,[[-249,-4],[-181,-10],[-181,10],[-249,4]],1,oil,5)
    box(-233,-8,24,16,oil);seg(-249,0,-221,0,oil,1,2)
    cut(ocher,[[154,-19],[204,-21,218,-30,232,-47],[232,47],[218,31,204,22,154,19]],1,oil,6)
    oval(232,0,12,50,oil);oval(232,0,6,37,red)
  }else{
    oval(-155,1,18,10,oil);box(-201,-27,18,54,oil);
    box(169,-26,21,52,oil);box(173,-23,8,46,ocher)
  }
  for(let x of [-113,126]){box(x-6,-24,12,48,oil);box(x-3,-20,6,40,ocher)}
  for(let j=0;j<6;j++){
    let x=-80+j*33+(j>=3?14:0),press=n?((n[2]-j)%6+6)%6:6,
        y=ob?42:-42,d=press<3?14:0;
    let shift=(1-d*.035)*(1-.23*f)
    seg(x,y*shift,x,0,oil,1,6);point(x,0,13,oil);point(x,0,9,d?paper:oil)
    point(x,y*shift,13,oil);point(x,y*shift,8,d?ocher:paper)
  }
  pop()
 }
 function violin(){
  let k=fluct(3),n=last[3],note=meter(3);
  pivot(957,604+11*k,.107+.034*k)
  let woods=[[146,0],[146,-72,83,-92,33,-58],[37,-50],[12,-30,-13,-33,-17,-56],[-95,-86,-131,-26,-131,0]];
  // Halves joined without an axial seam.
  cut(red,woods.concat([[-131,26,-95,86,-17,56],[-13,33,12,30,37,50],[33,58],[83,92,146,72,146,0]]),1,oil,7)
  for(let sign of [-1,1]){
   pivot(0,0,0,1,sign)
   wire([[-104,27],[-88,54,-55,55,-37,49]],ocher,5)
   wire([[118,23],[104,54,74,60,48,50]],ocher,5)
   wire([[-19,25],[-2,13,8,41,28,25]],oil,4);point(-19,25,4,oil);point(28,25,4,oil);pop()
  }
  cut(oil,[[-241,-11],[-38,-20],[-38,20],[-241,11]])
  cut(oil,[[57,-17],[147,-6],[147,6],[57,17]])
  box(20,-20,7,40,ocher);point(-245,0,17,oil);ring(-245,0,10,ocher,.94,2)
  for(let i=0;i<4;i++){
   let y=(i-1.5)*5;
   seg(-228,y*.55,68,y,paper,.87,1.5);
   let x=-227+i*17;box(x,-16,4,32,oil);point(x,i%2?-18:18,6,oil)
  }
  let dx=-36+41*note,slide=0,dir=1;
  for(let hit of m.lines[3]){
   if(hit[0]>t)break;
   let u=lim((t-hit[0])/M(.1,hit[1]-hit[0]));
   slide=mix(slide,dir*38,ease(u));dir=-dir;
  }
  pivot(dx,slide,-.19+.053*note)
  seg(-4,-106,-4,109,paper,1,4)
  bez(-4,-108,21,-94,11,41,11,119,oil,1,7)
  box(-12,92,27,17,oil);box(-6,97,16,6,ocher);pop();pop()
 }
 function press(){
  let air=ed==='air',
      stuck=swell(q,148,168,171.4,172.36)+(air?.55*swell(q,225,227,227.25,227.8):0),
      blast=swell(q,168.39,168.83,170.72,172.41),
      hush=swell(q,171.33,172.05,173.5,174.23),
      shame=swell(q,171.27,172.06,175.55,176.8)+(air?.76*swell(q,227.36,228,231.75,232):0),
      zoom=1+.074*swell(q,77,83,115,122)+.122*swell(q,144,165,176,179)+.093*swell(q,224,227.75,231.75,232),
      offset=zoom>1?(zoom-1)*(q<125?181:-240):0;
  box(0,0,W,H,oil);
  pivot(720+offset+blast*C(33*t)*4.2,405+blast*S(31*t)*4,0,zoom);g.translate(-720,-405);
  box(0,0,W,H,paper)
  // The case and its engraved scales.
  box(0,0,1450,60,oil);box(0,728,1450,100,oil)
  box(0,60,1420,6,red);box(0,720,1440,8,red);
  for(let i=0;i<4;i++){
   let x=[1032,395,408,1020][i],y=i<2?206:597,c=pressColors[i],n=last[i],z=attack(i);
   let hz=voice(i);
   pivot(x,y);
   let r=112+M(0,z)*18;
   point(0,0,r+6,c,.12+.33*glow[i]*hz);
   ring(0,0,r+12,c,.85*hz,2);
   for(let j=0;j<37;j++){
    let a=j*PI/18+.002,ra=r-(j%3?4:11);
    seg(ra*C(a),ra*S(a),r*C(a),r*S(a),c,.88*hz,j%3?1:2)
   }
   let u=q*.07+i,hand=meter(i)*T;
   seg(0,0,132*C(hand),132*S(hand),c,.66*hz,2);point(132*C(hand),132*S(hand),5,c,.86*hz)
   pop()
  }
  for(let i=0;i<2;i++){
   pivot(i?1440:0,0,0,i?-1:1,1);
   box(0,53,99,687,oil)
   wheel(67,166,91,16,q*.27,red);
   wheel(130,271,47,10,-q*.432,blue);
   wheel(51,585,79,14,q*.26,ocher);
   wheel(117,680,52,12,-q*.303333,green);
   for(let j=0;j<119;j++)box(128+j*10,68,1.4,j%4?7:14,oil,.67);
   pop()
  }
  for(let j=0;j<35;j++){
   let x=196+((j*31+q*22)%1046);seg(x,279,x+81,160,oil,.114,1.9)
  }
  // Fold the trumpet behind a shutter for the long rest.
  violin();reeds(1);reeds(2);horn(blast,shame,stuck)
  for(let i=0;i<4;i++){
   let x=[1025,400,422,1005][i],y=i<2?201:595,z=voice(i)*ease((q-i*8+.38)/1.04);
   if(i===0)z*=1-.74*swell(q,76,81,146,150);
   if(z<1){
    box(x-271,y-112,542,224,paper,.88*(1-z));
    for(let k=-8;k<=8;k++)seg(x-216+k*24,y+96,x-121+k*24,y-101,oil,.19*(1-z),1.4)
   }
  }
  // Four colours of type. Each note has a duration, pitch displacement and
  // a separate impression. The letter of each trumpet call is set in red.
  let hold=lim(q-171.95,0,1.55),pos=q-hold;
  let spelling=['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B'];
  box(0,301,W,210,oil);box(0,313,W,186,'#fbf1d2')
  for(let i=0;i<4;i++){
   let y=336+47*i;let c=pressColors[i];
   seg(0,y+23,W,y+23,oil,.36,1.3);
   for(let n of m.lines[i]){
    if(n[0]>t)break;
    let a=n[5]-lim(n[5]-171.95,0,1.55),dt=pos-a;
    if(dt>15.3)continue;
    let x=1190-84*dt,h=voice(i),off=lim((n[2]-[80,76,70,49][i])*.9,-13,13),w=lim(n[6]*84-4,6,184),inkY=y-off;
    if(i===0){
     let letter=spelling[n[2]%12];
     box(x,inkY-13,w,26,c,h);
     if(w>=14)text(x+Math.min(10,w/2),inkY+1,letter,letter.length===1?18:13,paper,h,'mono');
    }else{
     box(x,inkY-3.5,w,7,c,h)
     if(i===1)oval(x+5,inkY,6,9,c,h,.34)
     if(i===2)diamond(x+5,inkY,11,7,c,h)
     if(i===3)box(x,inkY-9,8,18,c,h)
    }
   }
  }
  for(let j=0;j<46;j++){
   let x=j*33-(pos*84)%33;
   box(x,303,16,6,paper,.9);box(x,503,16,6,paper,.96)
  }
  box(1190,312,261,188,oil);
  for(let i=0;i<4;i++){
   let y=336+47*i,n=last[i],x=1217-fluct(i,29);
   let c=i===3?paper:pressColors[i],z=voice(i);
   springs(x+12,y,1317,y,paper);
   box(x-9,y-15,35,30,c,z);box(x-9,y-15,6,30,ocher,z)
   let a=n?n[2]:-1;
   if(a>=0)text(1349,y,spelling[a%12],25,paper,z*lim(1-3*(t-n[1]),.19,1),'mono')
  }
  let news=(j,n,w,d,theta,c,letter='C',sz=56)=>{
   pivot(j,n,theta);box(-w/2+7,-d/2+7,w,d,oil,.26);
   box(-w/2-3,-d/2-3,w+6,d+6,oil);box(-w/2,-d/2,w,d,c);
   text(0,3,letter,sz,paper,1,'mono');pop()
  }
  // The five C triplets jam in the rollers. At the wrong entrance the
  // letters take flight and one cracked type drops out of the horn.
  const calls=m.lines[0].filter(n=>n[5]>=151&&n[5]<168&&n[0]<=t&&n[2]===84);
  if(q>=151&&q<173){
   for(let j=0;j<calls.length;j++){
    let u=t-calls[j][0],k=ease(u/.29),dt=lim((q-168.42)/4.18),a=6.2*noise(12+j),
        x=mix(810,691+39*C(j*4.3),k)+722*dt*C(a),
        y=mix(214,301-11*j,k)+870*dt*dt-(282+714*noise(j+41))*dt;
    if(y>870||dt>.97)continue
    news(x,y,58,66,(noise(j+44)-.5)*.67+dt*(j%3?5:-5),red)
   }
  }
  if(air&&q>=227){
    let stamps=m.lines[0].filter(n=>n[5]>=227&&n[0]<=t);
    for(let j=0;j<stamps.length;j++){
     let n=stamps[j],k=ease((t-n[0])/.32),u=lim((q-228)/.91),
         x=mix(791,664+39*(j%2),k),y=mix(215,229-47*(j%2),k);
     if(n[5]<229){if(u<1)news(x+167*u,y-194*u+763*u*u,40,44,-.15+j*.38+u*3,red,'C',32)}
     else news(mix(811,659+42*(j-2),k),204,36,41,-.046*(j-3),red,spelling[n[2]%12],28)
    }
  }
  let clash=swell(q,168.41,169.11,171.51,172.05)
  if(clash>0){
   pivot(711,392,0,clash);
   for(let j=0;j<31;j++){g.rotate(T/31);cut(ocher,[[-16,18],[0,151+26*noise(711+j)],[16,18]])}
   news(-42,-21,90,105,-.16,red,'F',72);news(39,21,90,105,.15,oil,'E',72);pop()
  }
  if(hush>0){
   let u=lim((q-171.96)/1.59);
   pivot(694+19*S(u*T),219+397*u*u,0,hush);
   bolt(0,0,19,u*T*2,oil,ocher);pop()
  }
  pop();edge(995,.42)
  box(0,0,W,80,grad(0,0,0,80,'#11182cff','#15192bdd','#17172c00'),.69)
  box(0,715,W,100,grad(0,715,0,815,'#17172c00','#15192bdd','#11182cff'),.88)
 }

 // XVIII. One watchman for each tower, and a fifth at the door.
 // The dusk of the prelude is deliberately carried into the opening fugue.
 const deep='#0a1225'
 function dye(a,b,k){
  let x=parseInt(a.slice(1),16),z=parseInt(b.slice(1),16)
  return '#'+[16,8,0].map(i=>Math.round(mix((x>>i)&255,(z>>i)&255,lim(k))).toString(16).padStart(2,'0')).join('')
 }
 function lamp(x,y,r,power,turn=0){
  let c='#ffe3ac',inc='#ffab3e';
  pivot(x,y,turn,r)
  haze(0,26,191,inc,.63*power);haze(0,26,83,inc,power)
  ring(0,0,6,leaf,.78,2);point(0,5,3.6,deep)
  cut(deep,[[-18,14],[0,3],[18,14],[12,45],[-12,45]])
  cut(grad(0,39,0,7,leaf,'#fff8bb',inc),[[-14,14],[14,14],[10,42],[-10,42]],.39+.61*power)
  seg(-8,14,-5,43,'#612f21',.84,1.83);seg(6,14,5,43,'#612f21',.74,2.13)
  box(-15,43,30,5,deep);diamond(0,53,6,4,deep,1)
  haze(0,27,40,leaf,.92*power);pop()
 }
 function sentinel(x,y,motion,breath,r,advance){
  // Tail, raised heel, shoulder and pendulum are geared to the same stride.
  const p=motion,step=C(p)*advance,bob=A(S(p))*advance;
  pivot(x,y,0,r)
  oval(0,-1,70,8,deep,.88)
  for(let i of [1,-1]){
   let f=((p+(i===1?0:PI))%T+T)%T/T,heel=advance*(f<.5?1-4*f:2*ease((f-.5)*2)-1),
      dx=heel*9-4,h=9*M(0,-S(f*T))*advance;
   cut(deep,[[dx,-h],[dx+22,-h],[dx+7,-h-8],[6+8*heel,-55],[6,-73],[-21,-70],[dx-1,-h-8]])
  }
  pivot(0,-4*bob-2*breath,.038*step)
  // Wide hat against the sky and the rim of the shoulder.
  cut(deep,[[-20,-130],[-6,-146],[7,-146],[14,-126],[23,-117],[16,-116],[15,-102],[3,-100],[-1,-89],[-20,-91]])
  cut('#182b40',[[-28,-142],[8,-158],[13,-135],[-21,-129]])
  seg(7,-158,13,-135,leaf,.72,1.25)
  oval(0,-135,44,6,deep,1,-.12);bez(-40,-131,-14,-137,12,-142,42,-142,leaf,.75,1.4)
  cut(deep,[[-15,-102],[-25,-99,-33,-83,-35,-61],[-39,-34,-63,-27,-74,-18],[-58,-17,-34,-5,-4,-11],[23,-14],[19,-71],[8,-98]])
  cut('#132134',[[-36,-73],[-15,-95,15,-100,5,-83],[-10,-48,-38,-41,-36,-14],[-62,-20,-32,-35,-36,-73]])
  let wx=57-11*step,wy=-93+6*step-16*breath;
  wire([[-7,-85],[19,-71],[wx,wy]],deep,15)
  cut('#b84532',[[-23,-107],[8,-106],[4,-91],[-18,-97],[-29,-88,-52,-102,-71,-98+9*step],[-50,-106-4*step,-48,-95,-23,-107]])
  bez(-20,-105,-34,-97,-54,-101,-71,-98+9*step,brass,.76,1.2)
  bez(2,-92,13,-87,22,-88,22,-77,leaf,.64,1.65);seg(wx,wy-5,25,-81,brass,.67,1.7)
  seg(19,-67,22,-18,brass,.56,1.16)
  lamp(wx,wy+3,1.08,.54+breath*.46,-.25*step+.052*S(t*3.6))
  pop();pop()
 }
 function wakeLine(i,x,y,breadth){
  let c=[leaf,'#8fd6ff','#ffab63','#a2e9dc','#ffc0bc'][i],z=pin(i);
  // Lift each lit pane into a firefly. Its elevation carries the pitch.
  for(let n of m.lines[i]){
   let dt=t-n[0];if(dt<0)break;if(dt>8.4)continue;
   let u=dt/8.4,d=n[2]-[75,68,60,56,47][i],angle=.47*n[5]+2.21*i,
    px=x+u*breadth*(.37+.7*S(angle))+19*u*S(dt*2+angle),py=y-7-215*u-d*3.4-11*S(3*u+angle)*u,
    ink=ease((1-u)*1.75)*z,rad=(2.7+3.5*X(-dt))*(1-.58*u);
   diamond(px,py,rad*2,rad,c,ink,.36*S(t*2+angle))
   if(n[7])ring(px,py,rad*2.7,c,.64*ink,1.13);
  }
 }
 function tower(i,x,y,r,palette,wake,sun){
  let light=brass,known=i>=0&&i<v,on=known?lim(glow[i]):0,l=known?voice(i):1,
      ink=palette[0],out=palette[1],edge=palette[2],lit=lim(on*.94+.15*wake),color=[leaf,'#bdefff','#ffbd73','#b8efdc','#ffc8ac'][i];
  pivot(x,y,0,r);
  // Each roofline has a different silhouette.
  box(-37,-4,74,425,ink);box(10,-5,27,431,out);
  box(33,2,2,372,edge,.64);box(-34,0,2,383,deep,.49)
  if(i===3||i===1){
   cut(ink,[[-48,-2],[-23,-28,-14,-45,-21,-82],[-10,-100,3,-124,0,-176],[16,-86,30,-72,21,-43],[31,-32,38,-8,48,-2]])
   cut(out,[[0,-161],[22,-89,24,-68,19,-49],[36,-9],[8,-9],[8,-65]])
   for(let j=0;j<3;j++){
    let w=15+4*j;box(-w,-105+23*j,w*2,5,edge,.94)
   }
   point(0,-172,6,light);seg(0,-170,0,-201,edge,1,2)
  }else if(i===2){
   cut(ink,[[-54,1],[-51,-61,-23,-56,0,-102],[23,-56,51,-61,54,1]])
   cut(out,[[0,-98],[12,-76,51,-49,51,-2],[16,-5],[16,-61,12,-67,0,-98]])
   box(-10,-117,20,20,ink);oval(0,-119,14,10,ink)
   seg(0,-126,0,-159,ink,1,3);point(0,-145,4,light)
   for(let j=-2;j<=2;j++)bez(0,-92,j*13,-62,j*23,-51,j*21,0,edge,.85,1.1)
  }else{
   for(let j of [-1,1]){
    let h=i===4?-144:-198;
    cut(ink,[[j*48,1],[j*26,-24],[j*30,h*.36],[j*8,h*.42],[j*5,-5]])
    seg(j*28,-36,j*25,h*.5,ink,1,2)
    point(j*25,h*.5,4,light)
   }
   let h=i===0?-164:-129;
   cut(ink,[[-41,0],[0,h],[41,0]])
   cut(out,[[4,-1],[0,h],[41,0]])
   seg(0,h*.93,0,h-23,ink,1,2)
   point(0,h-10,5,light)
  }
  box(-47,-6,94,8,out);box(-47,-7,94,2.5,edge)
  for(let j=-1;j<=1;j++){
   let xx=j*20;
   archWindow(xx,49,7,28,deep);
   archWindow(xx,48,6,27,color,l*(.085+lit*.9))
   seg(xx,16,xx,46,ink,.93,1.3)
  }
  for(let j=0;j<4;j++){
   box(-42,54+j*63,84,5,out);box(-42,54+j*63,84,1.5,edge,.79)
   for(let k=-1;k<=1;k+=2){
    let xx=k*16;
    archWindow(xx,102+j*63,5,17,deep);
    archWindow(xx,101+j*63,4,16,color,l*(.19+lit*.7)*noise(49*j+i*34+k))
   }
  }
  if(i===2){
   point(0,87,30,out);point(0,87,27,deep);ring(0,87,25,light,.8,1.1)
   for(let j=0;j<12;j++)point(21*C(T*j/12),87+21*S(T*j/12),1.26,light)
   let h=T*((pre?-6+q/80:curve(q,[[0,-5],[86,0],[150,3],[204,4],[270,6],[312,7]]))/12-.25);
   seg(0,87,11*C(h),87+11*S(h),leaf,.9,2.4);seg(0,87,17*C(12*h-PI*.5),87+17*S(12*h-PI*.5),leaf,.9,1.55)
  }
  if(known){
   haze(0,31,158,color,lit*l*.52);haze(0,24,51,color,lit*l*.98)
   let active=last[i];
   if(active){
    let u=(t-active[0])/.9;
    if(u<1)ring(0,28,26+u*103,color,(1-u)*l*.48,1.77)
   }
  }
  pop()
  if(known)wakeLine(i,x,y+4,94)
 }
 function roofs(x,y,j,scale,c,et,light){
  pivot(x,y,0,scale);
  let h=46+noise(j+51)*107,w=48+noise(j+118)*43,e=h+20+noise(j+62)*25;
  box(0,0,w,h+76,c);cut(c,[[-8,3],[w*.41,h-e],[w+6,3]])
  seg(w*.41,h-e,w+7,3,et,.73,1.19)
  box(0,0,w*.2,h+44,et,.3);box(w*.15,-31,8,24,c);
  box(0,6,w,2,et,.65)
  for(let k=0;k<6;k++){
   let xx=10+w*.28*(k%3),yy=14+F(k/3)*29;
   box(xx,yy,7,15,deep,.78)
   let a=noise(53*j+k)*1.36;
   if(a<light){box(xx+1,yy,6,14,leaf,.45+.54*noise(j+9*k));box(xx,yy+6,7,1.4,c)}
  }
  pop()
 }
 function birds(u,c){
  if(u<0||u>=1)return;
  for(let j=0;j<10;j++){
   let i=2*j+41,d=lim((u-.16*noise(i))*1.13),x=416+d*1250-168*noise(i),y=295-231*S(PI*d*.76)+85*noise(i+12),
       wing=S(t*6.06+3*j),b=.41+noise(i+6)*.88;
   pivot(x,y,.32*C(d*PI)-.21,b);
   let k=14*wing;
   bez(-19,k,-9,k-4,-5,-4,0,1,c,ease(d/.11),2.1);
   bez(0,1,1,-3,11,k-5,16,k-4,c,ease(d/.11),2.1);pop()
  }
 }
 function pane(x,dir,z,knock){
  // Hinged oak framing with a hammered brass ring, taking the three knocks.
  pivot(x,0,0,dir,1)
  box(-728,-5,728,824,grad(-710,0,0,0,'#070d1b','#0a1423','#24263a','#331f30'))
  for(let j=0;j<8;j++){
   let xx=-90*j;
   box(xx-4,-25,4,878,deep);box(xx-10,-25,3,878,'#e8845b',.22)
   for(let k=0;k<5;k++)bez(xx-11-k*16,-22,xx-74,177+49*k,xx-2-k*9,517,xx-18-k*16,845,leaf,.061,1.1);
  }
  for(let yy of [104,653]){
   cut(deep,[[-682,yy],[-134,yy-13],[-82,yy-35],[-23,yy],[-82,yy+35],[-134,yy+13]])
   for(let j=0;j<11;j++){
    let rx=-83-j*49;
    point(rx,yy,6,'#513d39');point(rx+1,yy-1,3,brass,.77)
   }
  }
  box(-9,-8,9,827,'#5c3d3d');box(-4,-8,4,827,leaf,.58+z*.37);
  pivot(-85,352)
  for(let j=0;j<8;j++)diamond(43*C(j*PI/4),43*S(j*PI/4),18,8,'#aa6441',.95,j*PI/4+PI*.5)
  point(0,0,42,'#6a3d36');ring(0,0,38,brass,.91,3);point(0,0,24,brass);point(0,0,20,'#8c4f32');
  oval(0,64-24*knock,49,62-22*knock,'#261a2b',.52)
  for(let j=0;j<2;j++){
   g.beginPath();g.ellipse(0,62-22*knock,47,58-22*knock,0,0,T);
   stroke(j?brass:'#7c4536',j?8:16,1)
  }
  point(0,5,13,leaf);point(-3,3,9,brass)
  haze(0,97,193,'#ffab43',.7*knock+.23*z)
  pop();pop()
 }
 function watch(){
  const dusk=pre?1-.39*ease(q/79):.61*(1-ease(q/84)),
   blueHour=pre?0:.15*ease((q-143)/28)+.26*ease((q-198)/45)+.13*ease((q-238)/37),
   sun=pre?0:.12*ease((q-261)/8)+.73*ease((q-269)/11)+.15*ease((q-280)/31),
   day=lim(blueHour*.57+sun*.77),awake=pre?.13:.29+.29*ease(q/93)+.22*ease((q-148)/28),
   inc=pre?1:2,knock=fluct(inc),dawn=pre?0:ease((q-252)/49),
   route=pre?-.23+.23*lim(q/80):lim(q/312),
   cam=pre?1.13-.09*ease(q/80):1.04+.091*swell(q,72,86,95,109)+.041*swell(q,154,166,180,198)-.04*ease(q/78)+.086*swell(q,242,262,268,280),
   dx=pre?76-76*ease(q/76):-34*S(q/312*T);
  let mixSky=(a,b,c)=>dye(dye(a,b,dusk),c,day);
  let zenith=mixSky('#060d23','#33284e','#6e99ad'),horizon=mixSky('#506887','#eb846f','#fff686'),middle=mixSky('#102e50','#684974','#ffc288');
  box(0,0,W,H,grad(0,-30,0,513,zenith,middle,horizon))
  for(let j=0;j<263;j++){
   let x=noise(19+j)*1440-56*route,y=noise(351+j)*451,r=noise(37*j+7),a=(1-day)*(.62+.37*C(t*.84+j));
   if(r>.946)diamond(x,y,4*r,1.5*r,leaf,a)
   else box(x,y,.7+1.53*r,.7+1.53*r,'#e5e9ff',a)
  }
  // The astronomical body is a compass behind the stationary roofs.
  let mx=pre?383+111*ease(q/79):494+406*route,my=pre?137-17*ease(q/79):221-108*S((route+.43)*PI*.88)+229*dawn;
  haze(mx,my,288,'#91d6ff',.31*(1-day));point(mx,my,56,'#ffedbe',.96*(1-day))
  for(let j of [63,72,143])ring(mx,my,j,'#bde1ff',.41*(1-day),.85)
  for(let j=0;j<24;j++){
   let a=j*2.4,r=43*noise(662+j);
   point(mx+C(a)*r,my+S(a)*r,3+9*noise(j),middle,.03*(1-day))
  }
  let sx=818+68*dawn,sy=482-283*dawn;
  if(day>0){
   haze(sx,sy,540,'#ffa351',.98*day);haze(sx,sy,228,'#ffea89',.84*day)
   point(sx,sy,81,'#fffbd5',sun);
   for(let j=0;j<42;j++){
    let a=T*j/42+.018*t,z=221+192*noise(j);
    seg(sx+C(a)*91,sy+S(a)*91,sx+C(a)*z,sy+S(a)*z,'#ffefa8',sun*.38,1.49)
   }
  }
  for(let j=0;j<46;j++){
   let x=(noise(81+j)*2056+t*3)%2056-311,y=139+noise(87+j)*210,h=1+5*noise(43+j);
   oval(x,y,42+noise(119+j)*168,h,leaf,.09+.18*day)
   oval(x-27,y+11,37+noise(131+j)*71,1.5,leaf,.18+.12*day)
  }
  pivot(720,406,0,cam);g.translate(-720+dx,-405)
  for(let k=0;k<3;k++){
   let fill=mixSky(['#334f72','#283e66','#1c2d53'][k],['#93546c','#643f62','#433451'][k],['#e2906e','#b9635b','#7d4650'][k]);
   let pts=[[-206,730]];
   for(let i=0;i<146;i++){
    let x=-215+i*14,z=x+route*(109+50*k)+k*143;
    pts.push([x,302+50*k+53*S(z*.007)+21*S(z*.012+.4*k)+9*noise(i+50*k)])
   }
   pts.push([1716,739]);cut(fill,pts,.78)
  }
  let palette=[mixSky('#102038','#321f3d','#553447'),mixSky('#253e58','#4f3448','#994b46'),mixSky('#547389','#a46658','#eb9960')];
  for(let j=0;j<33;j++){
   let x=-142+j*58+78*S(route*1.26+1.25),y=432-47*noise(j+501)+17*S(j);
   roofs(x,y,j,.86,palette[1],palette[2],awake*.76)
  }
  const towers=[[302,304,1.08],[517,347,.92],[739,351,1.04],[972,324,.99],[1169,376,1.11]]
  if(pre){
   const u=ease((80-q)/46);
   towers[0][0]+=114*u;towers[1][0]+=44*u;towers[4][0]-=43*u
  }
  for(let i=0;i<5;i++){
   let [x,y,z]=towers[i];tower(i,x,y,z,palette,awake,sun)
  }
  box(-80,348,1630,225,grad(0,347,0,560,'#ffb57800','#ffb57800','#ffddbd'),.14+.39*day)
  for(let j=0;j<23;j++){
   let x=-167+j*88+102*C(route*1.24+.68),y=529-59*noise(j+61)+33*S(3*j);
   y=M(y,534-108*ease(A(x+52-739)/158));
   roofs(x,y,53+j,1.32,palette[0],palette[1],awake*.74)
  }
  for(let j=0;j<26;j++){
   let x=(noise(j+783)*2282+t*9)%2282-378,y=438+noise(j+287)*164;
   oval(x,y,195,1.8+noise(74+j)*7,leaf,.045+.036*day)
  }
  if(!pre){birds((q-162)/24,palette[0]);birds((q-180)/23,palette[1]);birds((q-274)/36,palette[0])}
  // The watchman's gait follows a distance clock, including the two stops.
  let travel=pre?-3.7+3.7*lim(q/80):q-lim(q-84,0,7)-lim(q-252,0,18);
  let xp=163+travel*3.93,yb=x=>622+.000132*(x-720)**2;
  let bq=pre?-1:q,going=pre?ease((q-74)/6):1-M(swell(bq,82,84,91,94),swell(bq,248,252,270,273))
  for(let j=-2;j<24;j++){
   let x=j*73-53*(route+.23),y=yb(x);
   box(x-6,y-58,12,60,deep);point(x,y-57,8,deep);
   seg(x,y-55,x+73,yb(x+73)-55,palette[0],1,5);
   for(let k=1;k<=3;k++){
    let xx=x+k*18.25;seg(xx,yb(xx)-55,xx,yb(xx),deep,.92,3)
   }
   if(j%5===0){
    box(x-4,y-151,8,97,deep);
    bez(x,y-130,x+5,y-164,x+27,y-164,x+37,y-146,deep,1,4.6)
    lamp(x+37,y-145,.66,(.84+.09*S(t*2.2+j))*(1-.85*day),.074*S(t*1.5+j))
   }
  }
  let ledge=[[-102,910]];
  for(let i=0;i<=91;i++){
   let x=i*19-115;ledge.push([x,yb(x)])
  }
  ledge.push([1621,911]);cut(deep,ledge)
  for(let j=0;j<2;j++)path(80,u=>[u*1750-87,yb(u*1750-87)+10*j],palette[2],j?1:2.3,.74)
  let lift=lim(.32*glow[inc]+.83*knock+.5*(1-going));
  sentinel(xp,yb(xp),travel*.614,lift,1.02+.10*(1-day),going)
  pop()
  // A pair of panels frames the town and recedes on each of the four watches.
  let door=pre?curve(q,[[0,312],[13,222],[28,198],[36,205],[42,224],[49,197],[66,164],[78,146]])+5*knock:
   curve(q,[[0,146],[54,68],[79,80],[85,164],[89,164],[103,44],[205,28],[246,49],[260,182],[264,182],[273,-31]]);
  pane(door,1,day,knock);pane(W-door,-1,day,knock);
  let gleam=grad(0,608,0,806,'#11142000','#080b1b')
  box(0,608,W,206,gleam,.69)
  edge(873,.74-.31*sun)
 }

 return {choirs,press,watch}
})();
