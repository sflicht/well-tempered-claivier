// Atlas. Fly between the registers. The land belongs to the whole movement,
// while the lamps cross the listener's plane at the performed time of each note.
// Cached profiles are independent of camera position and playback.
function atlas(){
 const dur=m.duration,progress=lim(t/dur),air=ed==='air';
 const seed=(no*79+(pre?17:3))%331;
 const palette=[
 // sky, sunrise, flare, distant ridge, near ridge, water, edge, seam
 ['#051b35','#65a9b0','#ffd596','#406180','#102641','#061426','#b3efe8','#f4ba77'],
 ['#1d1741','#b06791','#ffb694','#5c447d','#291e49','#0b112b','#c69de0','#ffd1a7'],
 ['#07192b','#5b8798','#a4f8ef','#385574','#18243d','#051529','#74b5d7','#b2feea'],
 ['#191933','#9b6478','#ffa663','#704665','#251c35','#0b1122','#b595c5','#fbb18c'],
 ['#09162b','#4179af','#efd5ab','#355478','#182844','#091325','#84c3d6','#fedcb3'],
 ['#181829','#ba8162','#ffe79d','#6f4255','#251b38','#120f27','#d7b7a3','#ffde91']
 ];
 const tone=(F(noise(no+(pre?19:212))*6)+(air?3:0))%palette.length;
 const [zen,sky,sun,far,mid,deep,ice,ore]=palette[tone],paper='#fff7da';
 function grad(y,h,...stops){
  const b=g.createLinearGradient(0,y,0,y+h);
  stops.forEach((z,j)=>b.addColorStop(j/(stops.length-1),z));
  return b
 }
 function box(x,y,w,h,c,a=1){if(a<.003)return;g.globalAlpha=lim(a);g.fillStyle=c;g.fillRect(x,y,w,h)}
 function fill(c,a=1){g.globalAlpha=lim(a);g.fillStyle=c;g.fill()}
 function rgb(hex){return [1,3,5].map(j=>parseInt(hex.slice(j,j+2),16))}
 function tint(from,to,u){
  let a=rgb(from),b=rgb(to);
  return '#'+a.map((x,i)=>Math.round(mix(x,b[i],lim(u))).toString(16).padStart(2,'0')).join('')
 }
 function fractal(a,k=0){
  const f=x=>{let j=F(x);return mix(noise(j+seed+k),noise(j+seed+k+1),x-j)};
  return .51*f(a)+.27*f(a*2.14+117)+.14*f(a*5.41+473)+.08*f(a*13.65+711)
 }
 // Bin the register, weight and duration of the actual notes. The left
 // escarpment rises with treble, the right with bass. A rest opens the pass.
 function build(){
  const count=Math.ceil(dur*4)+1;
  const density=new Float32Array(count),land=[new Float32Array(count),new Float32Array(count)];
  for(const e of ns){
    const a=M(0,F(e[0]*4)),b=N(Math.ceil(e[1]*4),count-1),p=pct(e[2]+e[8]/100),amp=lim(e[3]/94,.24,1.15);
    for(let j=a;j<=b;j++){
     density[j]+=amp;
     land[0][j]=M(land[0][j],p*(.57+.43*amp));
     land[1][j]=M(land[1][j],(1-p)*(.57+.43*amp))
    }
  }
  const peak=M(1,...density);
  const ranges=land.map((edge,s)=>{
   const h=new Float32Array(count);
   for(let j=0;j<count;j++){
    let a=0,b=0;
    for(let k=M(0,j-16);k<=N(j+16,count-1);k++){
     const u=1-A(k-j)/17;
     a=M(a,edge[k]*u);b+=density[k]*u
    }
    h[j]=a*.83+.34*Q(b/(17*peak))
   }
   return h
  });
  // A fine skyline of one complete movement, rendered as two jagged profiles.
  const skyline=ranges.map((arr,s)=>Array.from({length:931},(_,j)=>{
    const z=lim((j-127)/676),k=F(z*(count-1));
    return (arr[k]*.61+fractal(j*.031,533*s)*.8-.09)*(.48+.95*A(z-.5))
  }));
  const rows=new Array(count+185);
  // Build half-second cross sections only as they enter the camera frustum.
  function section(k){
    if(rows[k])return rows[k];
    const j=k-24,u=j*.25;
    const walls=ranges.map((edge,s)=>{
      const row=new Float32Array(54),edgeAt=k=>edge[lim(k,0,count-1)]*ease((count+45-k)/44)*ease((k+25)/24);
      const ridge=edgeAt(j);
      for(let l=0;l<=26;l++){
        const x=l/26,spread=350+1900*x*x;
        const x0=spread+26*S(.67*u+s*3)+23*S(.27*u+seed+1.57*s);
        const h=edgeAt(j+F(15*x*S(u*.17+s+seed)));
        const r=fractal(.20*u+1.13*x+3*s+1.51*S(.28*u+x*7),251*s);
        const w=fractal(.08*u+.64*x-1.3*C(.24*u+2*x+seed)+s*17,173*s);
        const rock=.46*h+.6*r+.65*w+.53*M(0,S(x*15+.83*S(.71*u+s)-.55*u+s*7))*(.21+.79*h);
        const y=(58+2120*x*x+318*x)*(.37+.68*rock)*(.39+.64*h);
        row[l*2]=x0;row[l*2+1]=y+24*ridge
      }
      return row
    });
    return rows[k]={u,walls,ridge:[land[0][j]||0,land[1][j]||0]}
  }
  return {skyline,section,lastSection:rows.length-1,ink:Array.from({length:101},(_,i)=>tint(deep,far,i*.01))}
 }
 if(!atlas.cache)atlas.cache=new Map();
 if(!atlas.cache.has(m)){
   if(atlas.cache.size>=4)atlas.cache.delete(atlas.cache.keys().next().value);
   atlas.cache.set(m,build())
 }
 const {skyline,section,lastSection,ink}=atlas.cache.get(m);
 // The camera drifts across the river, then rises above the confluence.
 const entry=m.cues?.reduce((x,[beat])=>M(x,X(-(((when(beat,m.b)-t)/5)**2))),0)||0;
 const finish=ease((progress-.854)/.142),swell=lim(glow.reduce((u,k)=>u+k,0)/M(2,Q(v)*1.2));
 const height=436+22*S(.113*t+seed)+18*entry+28*finish;
 const horizon=240+14*C(.073*t+seed)-23*entry-26*finish;
 const focusDist=6.32+.83*S(.056*t+.42*seed)+1.21*finish;
 const center=u=>185*S(.228*u+.48*seed)+96*S(.49*u+.79*seed);
 const skew=133*S(.096*t+.51*seed)+58*S(.032*t+seed);
 const vx=720+skew-.52*(center(t+1)-center(t))*focusDist;
 const eye=center(t)+.79*(vx-720)+99*S(.154*t+seed);
 const scale=u=>focusDist/M(.5,focusDist+u-t);
 const cx=(u,z)=>vx+(center(u)-eye)*z;
 const sx=720+(vx-720)*.81+117*(2*progress-1);
 const sy=horizon-51-31*S(PI*progress)+5*C(.097*t);
 const rad=53+12*finish+4*C(.032*t);
 const skyColor=grad(0,horizon+35,zen,tint(zen,sky,.31),sky,sun);
 g.save();
 box(0,0,W,horizon+31,skyColor);
 haze(sx,sy,285,sun,.49+.12*finish);
 for(let j=0;j<240;j++){
  let x=noise(137+j)*1540-50+skew*.19,y=noise(38+j)*horizon*.71;
  const alpha=(.15+.42*noise(j+14))*(.62+.38*C(.81*t+j*14));
  point(x,y,.44+noise(j)*.72,paper,alpha)
 }
 // Hairline bars and the position of the sun are fixed to score progress.
 haze(sx,sy,132,sun,.46+.14*swell);ring(sx,sy,rad+10,ore,.64,1.1);ring(sx,sy,rad+21,paper,.28,.78);
 const nBars=Math.ceil(m.end/bar);
 for(let i=0;i<=nBars;i++){
   const theta=-PI+.96*PI*i/nBars+.02*PI,r=rad+29;
   const len=i%4?4:10;
   seg(sx+C(theta)*r,sy+S(theta)*r,sx+C(theta)*(r+len),sy+S(theta)*(r+len),paper,i*bar<=q?.88:.34,i%4?.92:1.42)
 }
 ring(sx,sy,rad+15,paper,.89,1.4,-PI,-PI+PI*lim(q/m.end));
 point(sx,sy,rad,sun);
 g.save();g.beginPath();g.arc(sx,sy,rad,0,T);g.clip();
 box(sx-rad,sy-rad,2*rad,2*rad,grad(sy-rad,2*rad,paper,paper,sun));
 for(let j=0;j<12;j++)box(sx-rad,sy+3+j*5.5,2*rad,.6+j*.13,sky,.18+.04*j);
 g.restore();
 // Stratified vapour against the disk.
 for(let j=0;j<110;j++){
  let x=(noise(j+371)*2000+t*(1+2*noise(j)))%2000-460;
  let y=sy+58*noise(j+156)-7+20*S(j*24)+13*C(j*8);
  let l=16+203*noise(j+891);
  box(x,y,l,.31+noise(j+77)*2.55,j%3?paper:zen,(.035+.087*noise(j+982)))
 }
 for(let s=0;s<2;s++){
  const k=skyline[s],base=horizon+28+s*19;
  const profile=x=>base-(96+72*s)*k[lim(x,0,k.length-1)];
  const offset=-270+skew*(.2+.18*s);
  g.beginPath();g.moveTo(0,base+6);
  for(let j=0;j<k.length;j+=3)g.lineTo(j*2.2+offset,profile(j));
  g.lineTo(W,base+6);g.closePath();
  fill(grad(horizon-161,214,far,tint(far,zen,.49),far),.58+.22*s);
  stroke(ore,1,.28);
  g.beginPath();
  for(let j=2;j<k.length-2;j+=12){
    const x=j*2.2+offset,y=profile(j);
    if((profile(j+1)-y)*(x-sx)>0)continue;
    const d=(base-y)*(.1+.45*noise(j));
    g.moveTo(x,y);g.lineTo(x+2.5,profile(j+1));g.lineTo(x+(sx<x?-1:1)*d*.72,y+d);g.closePath()
  }
  fill(ore,.119)
 }
 
 // The river looks toward the horizon. Broken bars of light move through
 // the projection with the same clock as the landforms.
 box(0,horizon,W,H-horizon,grad(horizon,H-horizon,far,mid,deep,deep));
 const gold=g.createLinearGradient(sx-231,0,sx+231,0);
 gold.addColorStop(0,sun+'00');gold.addColorStop(.43,sun+'3d');gold.addColorStop(.5,paper+'9e');gold.addColorStop(.57,sun+'3d');gold.addColorStop(1,sun+'00');
 for(let j=0;j<10;j++)box(sx-231,horizon+10*j,462,10,gold,.41*(1-j*.1));
 for(let j=0;j<242;j++){
   const phase=noise(j+292),u=(phase+t*.039)%1;
   const z=.016+1.39*u*u*u,x=vx+(sx-vx)*(.8+z)+(.5-noise(j*7+1))*(320+381*z)+126*S(5*z+.06*t);
   const a=(.3+.29*C(j*9+t*1.59))*(1-lim(z));
   box(x,horizon+height*z,4+(12+42*z)*noise(j+57),.63+z,j%5?ore:ice,a*.64)
 }
 for(let u=F((t+37)*1.2);u>=F((t-2)*1.2);u--){
   let e=u/1.2,z=scale(e),x=cx(e,z),y=horizon+height*z;
   seg(x-416*z,y,x+416*z,y,ice,.095*z,1)
 }
 // Successive transverse sections of the gorge. Far ridges undergo
 // aerial perspective, near ridges split into fine lines and dark facets.
 function mountains(){
  const start=M(1,F(t*2)*2+24-16),stop=N(lastSection,F(t*4)+24+141);
  // Project the riverbank first, then the mountains down to this edge.
  // Adjacent sections share the same riverbank even at a bend.
  for(let s=0;s<2;s++){
   const sign=s?1:-1,shore=[];
   for(let j=start;j<=stop;j+=2){
    const {u,walls}=section(j),z=scale(u),x=cx(u,z);
    shore[j]=[x+sign*walls[s][0]*z,horizon+height*z]
   }
   for(let j=stop;j>=start;j--){
    if(j%2 || (j>start+78&&j%4))continue;
    const {u,walls,ridge}=section(j),z=scale(u),x=cx(u,z);
    const depth=lim((.97-z)*1.13),k=F(depth*99),a=walls[s],y=horizon+height*z;
    if((s?x:W-x)+a[0]*z>=W+145)continue;
    const tilt=(.19+.74*ease((z-.115)/.42))*(1-.56*finish);
    const major=j%8===0,dt=u-t;
    // Fade in the finer contour intervals before reaching them. This
    // makes the transition from distant silhouettes to engraving continuous.
    const near=ease((dt+4)*.75),fade=near*ease(((j%4?15:35)-dt)/5);
    function ridgeLine(){
      g.beginPath();g.moveTo(shore[j][0],y-a[1]*z*tilt);
      let wx;
      for(let r=2;r<54;r+=2){
        wx=x+sign*a[r]*z;g.lineTo(wx,y-a[r+1]*z*tilt);
        if(s?wx>W:wx<0)break
      }
      return wx
    }
    if(major||j%4===0&&dt<11){
      let wx=ridgeLine();
      g.lineTo(wx,y);g.lineTo(s?W+7:-7,y);g.lineTo(s?W+7:-7,H+13);
      for(let r=start;r<=j;r+=2)g.lineTo(...shore[r]);
      g.closePath();fill(ink[k],fade*(major?1:ease((11-dt)/4)));
    }
    ridgeLine();
    stroke(major?ore:ice,major?1.47:1.13,fade*(.17+ridge[s]*.31+(major?.27:0))*(1-.42*depth));
    if(major)point(shore[j][0],y-a[1]*z*tilt,.8+z,ore,.71*fade)
   }
  }
 }
 mountains();
 // Raking light from the heights.
 haze(sx,horizon,275,sun,.38);
 for(let j=0;j<9;j++){
   let x=sx+930*(noise(j)-.5),w=21+117*noise(j+120);
   g.beginPath();g.moveTo(sx-6,sy+10);g.lineTo(x,633);g.lineTo(x+w,633);g.closePath();
   fill(grad(sy,524,sun,sun+'00'),.037*noise(j+89))
 }

 // Each marked entry sends one bird across the disk. The direction
 // alternates with the desk, the rim of a wing catching its colour.
 for(let [beat,i] of m.entries||[]){
  const dt=t-when(beat,m.b);if(A(dt)>5.3)continue;
  const dir=i%2?1:-1,phase=noise(i+13*beat);
  let x=sx+dir*dt*(48+21*phase),y=sy+18*(phase-.5)+5*S(dt*2.5+phase)-dt*(7+phase*8);
  let size=9.7+5.2*phase,flap=.42+.49*S(dt*4.5+12*phase);
  let a=ease((5.3-A(dt))*.49)*pin(i);
  for(let s of [1,-1]){
   let l=size*s;
   g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+l*.41,y-(flap+.09)*size,x+l,y-size*(flap-.15));
   g.quadraticCurveTo(x+l*.36,y+.2*size-flap*.7*size,x,y+2.9);
   fill(deep,a*.96);stroke(deep,.73,a);
   seg(x+l*.8,y-size*(flap-.13),x+l,y-size*(flap-.15),co(i),a,1.08)
  }
 }
 // Light paths advance over the water. Height is the sounding pitch
 // including the temperament correction. The cross section at t is now.
 const low=height-78,range=271+11*S(t*.061+seed);
 const lane=i=>v===1?0:(i/(v-1)-.5)*(v>6?632:v>2?551:413);
 const sway=N(47,216/M(1,v-1));
 const Xlane=(i,u,z)=>cx(u,z)+(lane(i)+sway*S(.34*u+.47*seed+i*2.61))*z;
 const elev=e=>low-range*pct(e[2]+e[8]/100);
 const place=(i,u,gap)=>{
   const z=scale(u);return [Xlane(i,u,z),horizon+gap*z]
 };
 const first=t-3.45,end=t+(v>12?17:19);
 const notes=[],bridges=[],lamps=[];
 for(let i=0;i<v;i++){
  let prev=null;
  for(const e of m.lines[i]){
   if(e[0]>end)break;
   const a=M(e[0],first),b=N(end,e[1]),h=elev(e);
   if(b>a){
    const c=co(i),on=e[0]<=t&&t<e[1],alpha=pin(i)*lim(.44+e[3]*.008,.7,1.25);
    notes.push({i,e,a,b,h,c,alpha,on});
    if(on)lamps.push({i,e,h,c,alpha});
    // Thin ties between adjacent pitches of a voice. Leave large rests open.
    if(prev&&A(e[0]-prev[1])<.24&&prev[1]>first)bridges.push({i,e,prev,c,alpha})
   }
   prev=e
  }
 }
 notes.sort((a,b)=>b.a-a.a);
 for(const n of notes){
   const {i,e,a,b,h,c,alpha,on}=n;
   const d=scale(a),fade=alpha*ease((b-first)/1.9)*ease((end-a)/6);
   if(fade<.012)continue;
   const pts=[];
   const steps=1+F((b-a)*4.8);
   for(let j=0;j<=steps;j++){
    const u=mix(a,b,j/steps),z=scale(u);
    if(on&&j>0&&u>t&&mix(a,b,(j-1)/steps)<t)pts.push([Xlane(i,t,1),horizon+h,horizon+height]);
    pts.push([Xlane(i,u,z),horizon+h*z,horizon+height*z])
   }
   n.pts=pts;n.fade=fade;
   if(d<.32)continue;
   const veil=fade*ease((d-.32)/.16);
   const [x0,y0]=pts[0],p1=pts[pts.length-1];
   const y1=M(pts[0][2],y0+1);
   g.beginPath();g.moveTo(x0,y0);
   for(let j=1;j<pts.length;j++)g.lineTo(pts[j][0],pts[j][1]);
   for(let j=pts.length-1;j>=0;j--)g.lineTo(pts[j][0],pts[j][2]);
   g.closePath();fill(grad(p1[1],y1-p1[1],c,c+'00'),veil*lim(d,.22,1)*(on?.25:.145)*(v>12?.45:1));
   seg(x0,y0,x0,pts[0][2],c,.18*veil,1)
 }
 for(const {i,e,prev,c,alpha} of bridges){
  const p=place(i,prev[1],elev(prev)),r=place(i,e[0],elev(e));
  const u=(p[0]+r[0])*.5;
  const a=alpha*ease((prev[1]-first)/2)*ease((end-e[0])/6);
  bez(p[0],p[1],u,p[1],u,r[1],r[0],r[1],c,.49*a,1.32)
 }
 for(const n of notes){
  const {i,e,a,b,h,c,alpha,on,pts,fade}=n;if(!pts)continue;
  const z=scale(a),size=lim(z,.22,1.42),k=fade*(t<e[0]?.7:1),w=(1.66+e[3]*.025+e[7]*1.4)*size;
  g.beginPath();g.moveTo(pts[0][0],pts[0][1]);
  for(let j=1;j<pts.length;j++)g.lineTo(pts[j][0],pts[j][1]);
  // A long sustain can cross the near clipping plane. Feather its cut
  // end, and never invent an attack where the visible curve starts.
  const feather=1-ease((a-first)/1.16);
  function tintEdge(col){
   if(feather<.005||b<first+1.45)return col;
   const ramp=g.createLinearGradient(0,pts[0][1],0,pts[pts.length-1][1]);
   ramp.addColorStop(0,col+Math.round(255*(1-feather)).toString(16).padStart(2,'0'));
   ramp.addColorStop(.31,col);return ramp
  }
  const body=tintEdge(c);
  if(z>.47)stroke(body,w*4,k*.12*ease((z-.47)/.16));
  stroke(body,w*1.33,k*.82);
  if(z>.34)stroke(tintEdge(snow),w*.44,k*.81*ease((z-.34)/.14));
  const [x,y]=pts[0];let z0=(e[7]?4.5:2.71)*size;
  if(a!==e[0])continue;
  const head=k*(1-feather);
  if(e[7])diamond(x,y,z0*1.47,z0,c,head);
  else point(x,y,z0,c,head);
  if(z>.41)point(x,y,z0*.59,paper,head);
  if(A(a-t)<.96)haze(x,y,22*size,c,fade*.27*ease((.96-A(a-t))/.54))
 }
 const yNow=horizon+height,xNow=cx(t,1);
 seg(xNow-344,yNow,xNow+344,yNow,paper,.28,1.1);
 for(const i of [-1,1]){
   const x=xNow+344*i;
   diamond(x,yNow,4,7,ore,.73);
   for(let k=1;k<=3;k++)seg(x-i*8*k,yNow-3,x-i*8*k,yNow+3,ore,.65,.86)
 }
 for(const {i,e,h,c,alpha} of lamps){
   const x=Xlane(i,t,1),y=horizon+h,age=t-e[0];
   const a=pin(i),power=lim(glow[i],.13,1.37),radius=(v>9?5.7:8.4)*(1+.81*power);
   const bloom=lim(1-age/.78);
   box(x-11,y,22,yNow-y,grad(y,yNow-y,c+'00',c,c+'00'),.19*a);
   seg(x,y,x,yNow,c,.76*a,1.07);
   haze(x,yNow,v>9?43:68,c,.69*a);
   haze(x,y,v>9?46:71,c,.64*a);
   g.beginPath();g.ellipse(x,yNow,35+62*(1-bloom),5+11*(1-bloom),0,0,T);stroke(c,1.22,.64*a*bloom);
   for(let j=0;j<9;j++){
    const u=((age*.75+noise(j))%1);
    let sz=(12+36*u)*(.4+noise(71+j));
    box(x-sz*.5+9*S(7*j+age),yNow+65*u,sz,1.4,c,a*(1-u)*.67)
   }
   spark(x,yNow,4+4*power,c,a);
   ring(x,y,radius*(1.48+.31*bloom),paper,a*.74,1);
   ring(x,y,radius*(1.87+.35*bloom),c,a*.65,1.3);
   ring(x,y,radius+69*(1-bloom),c,a*bloom*.65,1.13);
   spark(x,y,radius,c,a);
   for(let j=0;j<(v>8?7:16);j++){
     let f=(noise(j+71)+t*.67)%1,xx=x+(noise(j)-.5)*(19+54*f),yy=y-f*(44+75*power);
     point(xx,yy,.68+noise(j+564)*1.09,c,a*(1-f)*.91)
   }
 }
 const shade=g.createLinearGradient(0,0,W,0);
 shade.addColorStop(0,'#02041567');shade.addColorStop(.12,'#04091b00');shade.addColorStop(.88,'#04091b00');shade.addColorStop(1,'#02041567');
 box(0,0,173,H,shade);box(W-173,0,173,H,shade);
 g.restore()
}
