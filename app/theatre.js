/* Theatre: musical pictures for The Well-Tempered clAIvier listening app.
   From the Ink & Air edition by OpenAI Codex (branch ink-and-air: ink-and-air/stage/theatre.js, with
   the scenes cathedral.js, masque.js and scala.js inserted where theatre.js says SCENES, as its
   code/assemble.py does).  Ported to this app: the scenes for Astra's own compositions (La porta
   stretta, The Forking Garden, Five Windows) and Atlas are left out, and the heads-up display names
   our movements instead of Ink & Air's editions.  Everything else is Astra's drawing code, unchanged.

   A picture is a pure function of the performance time.  Theatre.draw(ctx, w, h, part, seconds,
   view, soloVoice, hud) where part = {no (1-24 pair, 25 table canon, 26 four clocks, 27
   permutations, 28 Moebius), pre, ed, roman, key, title, bar (quarters per bar), end (quarters),
   duration (seconds), b (seconds at every half quarter), voices (names), e (events)}; each event is
   [on, off, pitch, velocity, voice, quarter, duration, subject, cents], sorted by onset. */
const Theatre=(()=>{
const {sin:S,cos:C,PI,abs:A,exp:X,max:M,min:N,sqrt:Q,pow:pow,floor:F}=Math,T=2*PI;
const lim=(u,a=0,b=1)=>N(b,M(a,u)),ease=u=>.5-.5*C(PI*lim(u)),mix=(a,b,u)=>a+(b-a)*u;
const pal=[
 ['#efbf75','#7ed9dc','#f28578','#a79bde','#a9cc73','#e9aecc','#336883','#080f1f'],
 ['#fd837e','#9dd9e1','#e8b377','#b496f3','#6db5bc','#ffe4b4','#5b355c','#140e20'],
 ['#f3c36b','#a3c4fb','#f4a77a','#6ae1cf','#ffc1dc','#af9ae8','#283a77','#080d22'],
 ['#78dfc1','#f6b675','#f399ad','#9cadf2','#d6db83','#e4bdfe','#195256','#061a21'],
 ['#f3995e','#ffcf7b','#b9d6e7','#df739e','#b7a3ea','#8cd5bc','#6f303e','#190f1c'],
 ['#ddd6fa','#8bd4f0','#f2b56a','#e78c91','#9ab0dd','#a8c891','#35486a','#0b1021']
],white='#fff3d6',ink='#101626',snow='#fffaf3';
let g,m,t,q,ns,live,glow,v,last,head,back,solo,ed,pre,no,cols,lo,hi,uid,bar,cast,W=1440,H=810,hx=720,hy=405;
function noise(j){let u=S(j*78.233+51.07)*43758.5453;return u-F(u)}
function co(i){return cols[(i+60)%6]}
function pin(i){return solo<0||solo===i?1:.12}
function point(x,y,r,c,a=1){if(r<=0||a<=.002)return;g.globalAlpha=N(1,a);g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,T);g.fill()}
function ring(x,y,r,c,a=.3,w=1,start=0,stop=T){if(r<=0||a<=.001)return;g.globalAlpha=N(a,1);g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.arc(x,y,r,start,stop);g.stroke()}
function stroke(c,w,a){g.globalAlpha=lim(a);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function seg(x,y,u,v,c,a=.5,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);stroke(c,w,a)}
function bez(x,y,ax,ay,bx,by,u,v,c,a=.5,w=1){g.beginPath();g.moveTo(x,y);g.bezierCurveTo(ax,ay,bx,by,u,v);stroke(c,w,a)}
function path(n,fn,c,w,a,close=false){
 if(a<=.003)return;g.beginPath();for(let j=0;j<=n;j++){let [x,y]=fn(j/n);j?g.lineTo(x,y):g.moveTo(x,y)}if(close)g.closePath();stroke(c,w,a)
}
function text(x,y,s,size,c=white,alpha=.9,face='serif',align='center'){
 g.globalAlpha=lim(alpha);g.fillStyle=c;g.textAlign=align;g.textBaseline='middle';
 g.font=(face=='italic'?'italic ':'')+size+'px '+(face=='mono'?'"DM Mono",monospace':face=='sans'?'"DM Sans",sans-serif':'Ivy,"Cormorant Garamond",Georgia,serif');g.fillText(s,x,y)
}
function haze(x,y,r,c,a=.3){
 if(a<.002||r<=0)return;let b=g.createRadialGradient(x,y,0,x,y,r);b.addColorStop(0,c);b.addColorStop(.32,c+'62');b.addColorStop(1,c+'00');g.globalAlpha=lim(a);g.fillStyle=b;g.fillRect(x-r,y-r,2*r,2*r)
}
function spark(x,y,r,c,a=1){
 if(a<.003||r<.04)return;
 haze(x,y,r*6.5,c,a*.54);point(x,y,r*1.11,c,a);point(x,y,r*.64,snow,a);
 seg(x-r*3.7,y,x+r*3.7,y,white,a*.54,.75);seg(x,y-r*2,x,y+r*2,white,a*.46,.75)
}
function diamond(x,y,l,s,c,a=.72,rot=0){
 g.save();g.translate(x,y);g.rotate(rot);g.beginPath();g.moveTo(0,-l);g.lineTo(s,0);g.lineTo(0,l);g.lineTo(-s,0);g.closePath();g.globalAlpha=lim(a);g.fillStyle=c;g.fill();g.restore()
}
function disc(x,y,r,c,bg,alpha=1){
 let gr=g.createRadialGradient(x-r*.39,y-r*.48,r*.12,x,y,r);gr.addColorStop(0,c);gr.addColorStop(.71,bg);gr.addColorStop(1,'#080d1a');g.fillStyle=gr;g.globalAlpha=lim(alpha);g.beginPath();g.arc(x,y,r,0,T);g.fill();ring(x,y,r,c,.75*alpha,1.26)
}
function ticks(x,y,r,n,c,step=6,a=0){
 for(let j=0;j<n;j++){let u=j*T/n+a,r0=r-(j%step?4:14);seg(x+C(u)*r0,y+S(u)*r0,x+C(u)*r,y+S(u)*r,c,j%step?.21:.58,j%step?1:1.45)}
}
function bead(x,y,c,i,r=7){let power=glow[i]||0;point(x,y,r,c,.65*pin(i));if(power>.018)spark(x,y,r*(.42+power),c,pin(i))}
function pct(k){return lim((k-lo)/M(hi-lo,10))}
function at(time,clock){
 if(time<=0)return 0;let l=0,r=clock.length-1;if(time>=clock[r])return r/2;
 while(l+1<r){let mm=(l+r)>>1;if(clock[mm]>time)r=mm;else l=mm}
 return (l+(time-clock[l])/(clock[r]-clock[l]))/2
}
function when(k,clock){let x=lim(k*2,0,clock.length-1),i=F(x);return mix(clock[i],clock[N(i+1,clock.length-1)],x-i)}
function sky(){
 let grad=g.createLinearGradient(0,0,W,H);grad.addColorStop(0,cols[7]);grad.addColorStop(.6,'#091321');grad.addColorStop(1,cols[7]);g.fillStyle=grad;g.globalAlpha=1;g.fillRect(0,0,W,H);
 haze(675+240*C(.044*t),430+175*S(.023*t),815,cols[6],.72);
 haze(1100,500+175*S(.023*t),590,cols[1],.044);haze(169,255,560,cols[0],.04);
 g.save();g.translate(720,405);g.rotate(.0026*t);
 for(let j=0;j<635;j++){let x=noise(j+134)*1830-915,y=noise(j+802)*1420-710,r=noise(j+3000);
  g.globalAlpha=.09+.40*r*r*(.69+.31*C(t*.62+99*j));g.fillStyle=j%4?white:cols[1];g.fillRect(x,y,.5+1.36*r,.5+1.36*r)
  if(j%49==0){seg(x-4,y,x+4,y,white,.27,.6);seg(x,y-4,x,y+4,white,.27,.6)}
 }g.restore()
}
function trail(o,note){let p=ns[o];return p?t-p[0]:1e4}
function shutter(){let a=lim((t-m.duration+.84)/.82);if(a>0){g.fillStyle='#060b13';g.globalAlpha=.74*ease(a);g.fillRect(0,0,W,H)}}
// The endless staircase. Project the actual notes through a rotating helix.
function staircase(){
 let bx=719,cy=407,up=pre?1:-1,rot=q*.102;
 function pt(s,z){let ang=s*.71-rot,deep=S(ang),p=(.88+.124*deep);return [bx+360*C(ang)*p,cy+239-490*z+deep*53,p]}
 for(let k=0;k<5;k++)path(260,x=>pt(14*x+8*k/5,x),co(k),1,.16);
 for(let j=0;j<82;j++){let z=j/81,[x,y,l]=pt(z*14,z);let [u,w]=pt(z*14+PI/.71,z);seg(x,y,u,w,co(1),.06+l*.05,.55)}
 let notes=ns.filter(a=>a[0]<t+.02&&a[0]>t-13).sort((a,b)=>a[2]-b[2]);
 for(let a of notes){
  let age=t-a[0],z=pct(a[2]),[x,y,l]=pt(z*14,z),c=co(F(a[2]/12)+2),b=(.21+.79*X(-.35*age))*pin(a[4]);
  let len=12+40*l;seg(x-len,y,x+len,y,c,b,1.35);seg(x-len,y+4,x+len,y+4,c,b*.4,.8);point(x,y,1.25+4*X(-age),c,b);
  if(age<.49)spark(x,y,6*l,c,ease(1-age/.49)*pin(a[4]))
 }
 for(let k=-2;k<=2;k++)ring(720,405,322+k*4,co(0),.09,1,-2.85+.05*k,-.2+.05*k)
}
// Choreographed lines of actual note heads. Each line keeps a moving memory.
function loom(){
 let warp=([4,7,10,13,15,18,27,29].includes(no)),gap=N(103,363/M(1,v-1));
 let style=no===4?2:no===7?3:no===10?1:no===18?4:0,step=80;
 const py=(i,p,x)=>{
  let z=hy+(i-(v-1)*.5)*gap*.68-(p-60)*3.2,dy=40*S(x*.009+i*1.1+t*.46);
  if(style==2)z=hy+(z-hy)*C((x-720)/490*PI+t*.102);
  if(style==3)z=hy+(i<2?-115:115)-(p-(i<2?73:49))*5+(i%2?32:-32);
  if(style==1)z=i?400+(i==1?-1:1)*89+dy:205;
  if(style==4)z-=85*ease((q-210)/60);
  return lim(z+dy*.65,105,704)
 };
 if(style==4){let lift=ease((q-190)/92),x=1010,y=650-393*lift;haze(x,y,510,co(0),.22+.74*lift);for(let j=0;j<36;j++)ring(x,y,91+j*5,co(0),.27-j*.006,.87);disc(x,y,79,co(0),cols[6],.86)}
 for(let i=v-1;i>=0;i--){
  let c=co(i),e=m.lines[i],k=e.findIndex(a=>a[0]>t-9);if(k<0)k=e.length;
  let z=e.slice(M(0,k-1)).filter(a=>a[0]<t+10);
  let samples=z.map(a=>{let x=665+(a[0]-t)*step;return [x,py(i,a[2],x),a]});
  let pow=glow[i],jitter=(warp?12:18)+pow*18;
  for(let j=0;j<samples.length;j++){
   let [x,y,a]=samples[j],end=x+(a[1]-a[0])*step,active=a[0]<=t&&t<a[1],al=pin(i)*(x>668?.32:1);
   if(j+1<samples.length){
    let [X1,Y1,b]=samples[j+1],mid=.5*(x+X1),aa=al*lim(1-(b[0]-a[1])*.32,.13,1);
    for(let u=-4;u<=4;u++){
     let o=u*jitter/4,shift=S(t*.65+i+x*.003)*o;
     bez(x,y+o*.24,mid,y+o+shift,mid,Y1-o+shift,X1,Y1+o*.24,c,aa*(u==0?.72:.26),u==0?1.5:.8)
    }
   }
   seg(x,y,N(end,1500),y,c,al*.72,active?5:2);diamond(x,y,a[7]?6:3,2.7,c,al,PI/4);
   if(active){spark(665,y,5+pow*6,c,al);for(let k=0;k<4;k++)ring(665,y,8+k*9+10*(t-a[0]),c,al*.16)}
  }
 }
}
// A peal of pendulums. Recent attacks displace brass shells at their pitch.
function bells(){
 let notes=ns.filter(a=>a[0]<t&&a[0]>t-8),count=pre?13:16;
 for(let j=0;j<count;j++){
  let z=j/(count-1),k=notes.filter(a=>Math.round(pct(a[2])*(count-1))==j).at(-1),age=k?t-k[0]:1e3;
  let u=(j%2?1:-1)*.20*S(3.47*age)*X(-.71*age)+.052*S(t*.73+.84*j);
  let length=435-152*z+109*C(z*PI*2+.31*t),x=128+1185*z,y=8,xx=x+S(u)*length,yy=y+C(u)*length,c=co(k?k[4]:j%3),a=k?pin(k[4]):1;
  seg(x,0,xx,yy,c,.34*a);point(xx,yy,3,c,.8*a);g.save();g.translate(xx,yy);g.rotate(-u);
  let size=1.04-.45*z+.15*S(j*.97);g.scale(size,size);
  let boost=X(-age*.86)*a;haze(0,61,156,c,boost*.49);
  for(let z0=-1;z0<=1;z0+=2)for(let h=0;h<8;h++){let dx=(38-h*2.55)*z0;bez(0,4,dx*.72,5,dx*.31,55,dx,77,c,(.16+.61*boost)*a,h==0?1.8:.76)}
  for(let k=0;k<6;k++){g.beginPath();g.ellipse(0,77+k*1.8,38-k*2,6,0,0,T);stroke(c,1,(.21+boost*.54)*a)}
  seg(0,56,0,87,c,.5);point(0,89,5,c,.8);if(k)spark(0,89,3+9*boost,c,boost);
  g.restore()
 }
 for(let a of notes){
  let e=t-a[0],x=128+1185*pct(a[2]),r=15+e*114,c=co(a[4]);
  for(let j=0;j<3;j++){g.beginPath();g.ellipse(x,635+15*C(x),r+j*11,5+.17*r,0,0,T);stroke(c,1.15,(1-e/8)*.35*pin(a[4]))}
 }
}
// The surface and its double. At the hinge every ink mark is retraced.
function mirror(){
 let mid=m.end/2,pos=N(q,m.end-q),scale=lim(pos/mid),ref=ns.filter(x=>x[5]<mid&&x[5]<=pos);
 let axis=720,kole=1.15;
 for(let k=-1;k<=1;k++)seg(axis+k*4,75,axis+k*4,731,co(0),.27-.095*A(k));
 for(let a of ref){
  let z=a[5]/mid,r=40+247*z,theta=2*PI*(z*.69+.0066*(a[2]-60)+a[4]*.069)-.98,
  x=axis-256+C(theta)*r,y=405+S(theta)*r,bright=pin(a[4])*(.53+.47*z),c=co(a[4]),start=axis-12-100*z;
  for(let h of [-1,1]){
   let sx=axis+(x-axis)*h,ox=axis+(start-axis)*h;
   bez(axis,405+S(.131*a[2])*83,ox,405+S(theta)*215,axis+(x-axis)*h*.74,405+(y-405)*1.5,sx,y,c,bright*(.11+.05*(a[6]>.5)),.97);
   let z1=lim(1-A(a[5]-pos)/4);point(sx,y,1.1+lim(a[6])*.81,c,bright*.85);
   if(z1>.15)spark(sx,y,2+4*z1,c,z1*bright)
  }
 }
 for(let h of [-1,1]){let x=axis+256*h;
 for(let j=0;j<6;j++)ring(x,405,56+scale*(221+j*4),co(0),.12,1,-.45+t*.038+j*.31,3.6+t*.038+j*.31)}
 let pulse=1-ease(A(q-mid)/4);
 haze(720,405,145+172*pulse,co(0),.093+pulse*.72);diamond(720,405,9+49*pulse,5+19*pulse,white,.91)
}
// Particle calligraphy. A rest is the disappearance of the picture itself.
function night(){
 let fade=pre?1:1-ease((q-99.9)/1.55)+ease((q-103.65)/.5),impact=pre?0:X(-A(q-104)*.61);
 let a=ns.filter(a=>a[0]<t&&a[0]>t-12);
 for(let k=0;k<33;k++){
  let yy=538+k*5;
  path(144,u=>[u*1440,yy+12*C(11*u+.72*t+k*.12)+8*S(u*24-t*.57-k*.015)+24*impact*S(u*35+k*.21)],co(k%3),.8,fade*.18)
 }
 for(let o of a){
  let age=t-o[0],i=o[4],x=135+1170*pct(o[2]),y=501-pct(o[2])*331,b=pin(i)*fade*X(-age*.28),c=co(i);
  let end=lim((t-o[0])/(o[1]-o[0]));
  for(let j=-2;j<=2;j++){
    let k=x+7*j;
    bez(k+80*S(age*.42+j*.088),42,k+55*S(age*.67+j*.055),215,k-23,416,k,538+.1*(y-400),c,b*(.47-.1*A(j)),1.1)
  }
  let y0=y+(537-y)*ease(end),r=age*61;
  if(age<1.53)spark(x,y0,4+5*X(-age*1.95),c,b);
  g.beginPath();g.ellipse(x,546,r+7,4+.22*r,0,0,T);stroke(c,1.3,b*.71);
  for(let j=0;j<7;j++)point(x+39*S(o[0]+j*59+age*.51),y0+13*j-17*age,1+noise(j),c,b*noise(j+23))
 }
 if(!pre){let u=lim((q-100)/4);if(u>0&&u<1){haze(720,405,135,white,.13*(1-u));point(720,405,3*(1-u),white,.82*(1-u))}
 if(q>=104)for(let i=0;i<7;i++){let r=(q-104)*165+8*i;ring(720,540,r,co(0),impact*.62,1.3)}}
}
// A procession of unequal planets. Orbital periods are measured in score beats.
function gears(){
 let periods=no==26?[1,2,3,4]:no==19?[3,4,4,6]:[3,4,5,6],dance=no==19&&!pre,aligned=dance?ease((q-156)/2):0;
 let centerX=720,centerY=402,turn=t*.083;
 for(let j=0;j<4;j++){
  let phase=(j+.5)*PI/2,rad=187+mix(0,39,j/3),z=1-aligned;
  let x=720+C(phase)*315*z,y=402+S(phase)*187*z,size=mix(131,78+j*68,aligned);
  let n=periods[j],c=co(j),u=mix(q/n,(q-158)/4,aligned)*T-PI/2;
  let active=glow[j]||0,al=pin(j);
  ring(x,y,size,c,.72*al,1.34);ring(x,y,size+4,c,.32*al,.86);ring(x,y,size-13,c,.23*al,.8);
  let hops=dance&&j==2?3:4;
  for(let h=0;h<(aligned>.5?4:n)*hops;h++){
   let a=h*T/((aligned>.5?4:n)*hops)-PI/2,b=h%hops?3:10;
   seg(x+C(a)*(size-b),y+S(a)*(size-b),x+C(a)*(size+4),y+S(a)*(size+4),c,al*(h%hops?.36:.92),1.2)
  }
  for(let h=0;h<14;h++){
   let r=size*(.57+.021*h),a=(.15+.22*h)*al,da=turn*(j%2?1:-1)+h*.15;
   path(100,s=>[x+C(T*s+da)*r,y+S(T*s+da)*r*.38].map((_,axis)=>axis?y+r*(S(T*s)*C(da)*.55+C(T*s)*S(da)):x+r*(C(T*s)*C(da)-S(T*s)*S(da)*.55)),c,.83,.21*al*(1-aligned))
  }
  let xx=x+size*C(u),yy=y+size*S(u);
  seg(x,y,xx,yy,c,.7*al,1.2);spark(xx,yy,5+active*6,c,al);
  ring(x,y,size+16+active*14,c,.42*active*al,1.6);
  for(let a of m.lines[j]||[]){let d=q-a[5];if(d<0||d>n)continue;let angle=u-T*d/(aligned>.5?4:n);
   diamond(x+size*C(angle),y+size*S(angle),5.4,2.7,c,al*(1-d/n),angle)}
  if(aligned<.95)text(x,y,dance?['3/4','4/4','12/8','3/2'][j]:no==26?'×'+[1,2,3,4][j]:String(j+1),27,white,al*(1-aligned),'italic');
 }
 if(dance&&aligned>.85)text(720,405,'2/2',41,white,1,'italic')
 if(dance){let near=M(0,1-(q%12)*1.9);haze(720,402,362,white,.39*near*(1-aligned))}
}
// A bowed thread grows a nerve tree and gives the stolen strands back.
const parent=[-1,0,0,2,0,1,3,0,5,0,1,9,10,11,0,9,14,15,19,14,19];
const born=[0,56,89,97,101.25,105,133,137.25,145.25,52,81.25,109.25,113.25,141.25,48,73.25,125.25,117.25,149,65.25,169];
const fold=[270,220,210,208,206,204,192,190,186,224,212,202,200,188,228,214,194,196,198,217,184];
function divide(){
 let age=pre?0:q,spread=ease((age-29)/95)*(1-ease((age-186)/47)),pos=[],cnt=0;
 for(let i=0;i<21;i++){
  let alive=(i==0||age>=born[i]&&age<fold[i]),grow=i==0?1:ease((age-born[i]+2)/5)*(1-ease((age-fold[i]+2)/4));
  if(alive)cnt++;
  let theta=i*2.4+q*.008,anchor=i==0?0:1;
  let z=last[i]?lim((last[i][2]-54)/38,-1,1):0;
  let u=lim((i-10)/11,-1,1),dx=93+i%4*58,dy=(i-10)*27;
  let x=i?905+dx*.85*C(theta):495+210*(1-spread),y=i?405+dy+30*S(theta):400-z*93;
  pos.push([x,y,grow,alive])
 }
 let count=pre?1:21;
 function map(i){let [x,y,a]=pos[i];if(i===0)return [x,y];let [u,w]=map(parent[i]);return [mix(u,x,a),mix(w,y,a)]}
 function strand(i){
  let [x,y]=map(i),[u,w]=i==0?[72,412]:map(parent[i]),a=pin(i)*pos[i][2],c=co([0,14,19,20].includes(i)?i==0?0:i==14?1:i==19?2:3:i+2);
  if(a<=.001)return;let power=glow[i]||0,gap=15+14*power;
  for(let k=-5;k<=5;k++){
   let wid=gap*k*.24+7*S(.68*t+k*.35+i);
   let curl=i===0?140:55;
   bez(u,w,.45*u+.55*x+curl*.53,w+wid+.37*(y-w)+curl*S(t*.6+i),.73*x+.27*u-curl,y+wid+curl*C(t*.38+i),x,y,c,a*(k==0?.76:.23)*(i>0?.88:1),k==0?1.87:.8)
  }
  point(x,y,3.5,c,a);spark(x,y,3.4+6.4*power,c,alimit(a*(.26+power)));
  for(let h of m.lines[i]||[]){
    let s=(t-h[0])/3.5;if(s<0||s>1)continue;
    let X=x+s*(1365-x),Y=y-(h[2]-56)*1.12*s+S(6*s+t+i)*19*s;
    seg(x,y,X,Y,c,(1-s)*.33*a);point(X,Y,1.6+1.4*h[7],c,(1-s)*a)
  }
 }
 const alimit=lim;
 for(let i=count-1;i>=0;i--)strand(i);
 if(!pre){let angle=ease((age-39)/15)*(1-ease((age-222)/16));ring(249,400,116,co(0),.32);ticks(249,400,113,84,co(0),4,t*.04);
   disc(249,400,79,cols[6],cols[7]);text(249,398,String(cnt).padStart(2,'0'),63,white,.94,'serif');text(249,444,cnt==1?'PLAYER':'PLAYERS',12,co(0),1,'mono')}
}
// A turn leaves an almost pure partial behind. The curves have n lobes for partial n.
function spectrum(){
 let lock=pre?0:ease((q-232)/12),release=ease((q-253)/11);
 ticks(720,402,336,132,co(0),6,t*.014);
 for(let i=0;i<4;i++)ring(720,402,70+i*83,co(1),.16);
 let num=0;
 for(let i=0;i<v;i++){
  let n=pre?3+i:22-i,a=last[i];if(!a)continue;
  let f=1-ease((t-a[1])/1.69),act=glow[i],held=a[6]>=10,k=held||q>=216?n:Math.round(3+10*pct(a[2]));
  if(f<.005)continue;if(held&&a[1]>t)num++;
  let soloist=i==18&&q>=252,c=soloist?white:pre?co(i):[5,10,15,20].includes(n)?co(1):[7,11,13,14,17,19,21,22].includes(n)?co(3):co(0);
  let R=pre?109+i*43:soloist?109+(a[2]-58)*9:46+9.5*n;
  let mag=(27+29*(1-lock)+16*X(-(t-a[0])*2))*(1-release*.69);
  let tilt=mix(t*.65+i*.59+.52*S(t*.32+i*.5),t*.42-.38*n,lock);
  let alpha=f*pin(i)*(1-release*(soloist?.2:.96));
  for(let h=-2;h<=2;h++){
   let pt=u=>{let a=T*u,r=R+(mag+h*1.3)*S(k*a+tilt+h*.061)+h*3.7*C(3*a-t*.2+n)+6*S(3*a-t*.31)+h*1.65;return[720+r*C(a),402+r*S(a)]};
   path(270,pt,c,h==0?(held?1.53:2.6):.87,alpha*(h==0?.88:.44),true);
   if(h==0){let [x,y]=pt(n/22+t*.028);spark(x,y,2.5+5*act,c,alpha)}
  }
 }
 if(!pre&&q>=216)text(720,405,q>=252?'IV':String(num),29,white,.98,'mono')
}
// Moonlit lake and low voice. An eclipse completes only when the bass arrives.
function nocturne(){
 let bass=pre?0:ease((q-216)/7),waiting=pre?0:ease((q-205)/8)*(1-bass);
 let mx=717+175*C(.009*q+.76),my=373-86*S(.02*q),moon=157+54*bass;
 haze(mx,my,490,co(0),.43);for(let j=0;j<6;j++)ring(mx,my,moon+12+j*8,co(0),.156-j*.018);
 g.save();g.beginPath();g.arc(mx,my,moon,0,T);g.clip();
 for(let i=-163;i<=162;i++){let y=my+moon*i/163;seg(mx-moon,y,mx+moon,y,co(0),.48+.28*C(.033*i+t*.2),1.1)}
 g.restore();point(mx+moon*(-.55-.39*S(q*.051)+.55*waiting+2.5*bass),my-14,moon*.93,cols[7],.985);ring(mx,my,moon,white,.58);
 for(let j=0;j<30;j++)path(135,u=>[u*1440,531+j*7+23*S(u*7.2+t*.23+j*.052)+12*S(u*22-t*.31+j*.096)+27*bass*C(t*.68+u*13)],co(j%5),.87,.23);
 for(let a of ns){let age=t-a[0],i=a[4];if(age<0||age>11)continue;
  let f=pin(i)*(1-age/11)*(1-.82*waiting),x=137+pct(a[2])*1140+42*S(age*.71+i),y=525-(a[3]-32)*3.42-14*age+31*S(age*.64+i*2);
  if(!pre&&i==4){let r=age*84;for(let j=0;j<3;j++)ring(mx,my,r+9*j,co(0),.58*f,1.6);continue}
  let c=co(i+1);spark(x,y,3+6*X(-age*1.4),c,f);
  bez(x,y,x+12,y+12,x+34,y+30,x+57,y+31,c,f*.29,.91)
 }
}
// Triple-octave canon. Six players climb a spiral fixed to actual concert pitch.
function ladder(){
 let phase=pre?0:ease((q-202)/9),open=pre?0:ease((q-237)/8);
 let map=(p,side,u)=>{let angle=(p-42)*T/12*.72+side*PI+.38*t+u;
   let r=89+46*phase+29*C(u)+153*open;
   return [720+(p-62)*10.6+r*C(angle),410-(p-62)*9.14+r*.36*S(angle)]};
 for(let side=0;side<2;side++){
  for(let h=-5;h<=5;h++)path(312,u=>map(33+58*u,side,h*.035),co(side),h?.84:1.6,h?.171:.62);
 }
 for(let p=35;p<=87;p+=2){let a=map(p,0,0),b=map(p,1,0);seg(...a,...b,co(0),p%12==11?.43:.15)}
 for(let a of ns){
  let age=t-a[0];if(age<0||age>10)continue;
  let i=a[4],leader=[23,16,6].includes(i),follower=[15,14,0].includes(i),front=leader||follower;
  let side=leader?0:follower?1:i%2,c=co(side),z=lim(1-age/10)*pin(i)*(front?1:1-.69*phase+.55*open);
  let [x,y]=map(a[2],side,.06*age);
  let shine=t<a[1]?1:X(-(t-a[1])*1.2);
  ring(x,y,4+age*3,c,.21*z,1);point(x,y,2+3*shine,c,z);
  if(shine>.14)spark(x,y,3+shine*6,c,z*shine)
 }
 if(open>0){haze(720,410,270,white,.32*open);for(let j=0;j<25;j++)ring(720,410,70+open*(j*9+31),co(j),open*.26,.9,t*.13+j*.48,t*.13+j*.48+2.78)}
}
// The ribbon is a projected Möbius strip. The melody feeds the two edges.
function strip(){
 let tilt=.38+.24*S(t*.083),rot=-q*PI/34+.67;
 function map(u,w){let r=363+w*C(.5*u),x=r*C(u+rot),z=r*S(u+rot),y=w*S(u*.5),d=1250/(1250+.7*z);return [720+d*x,360+d*(y*C(tilt)+z*S(tilt))]}
 for(let j=0;j<210;j++){let a=T*j/210,[x,y]=map(a,-105),[u,w]=map(a,105);
 seg(x,y,u,w,co(j%7?1:0),j%7?.114:.39,.82)}
 for(let j=-13;j<=13;j++)path(220,x=>map(T*x,j*8),co(j>0?0:1),A(j)==13?2.23:.84,A(j)==13?.79:.27);
 let progress=q<68?q/68:q<132?1+(q-68)/64:2+(q-132)/44;
 for(let a of ns){
  let age=t-a[0],i=a[4];if(age<0||age>27)continue;let s=progress-age/66,span=(pct(a[2])-.5)*176,c=co(i);
  let [x,y]=map(s*T,span),z=pin(i)*(1-age/27);
  point(x,y,3.12,c,z*.87);if(age<1)spark(x,y,10,c,(1-age)*z)
 }
 let entry=ns.filter(a=>a[4]==0&&a[5]<8),inverted=ns.filter(a=>a[4]==0&&a[5]>=68&&a[5]<76);
 let mirror=ease((q-66)/2),both=ease((q-130)/2);
 for(let [j,a] of entry.entries()){let x=503+54*a[5],w=a[6]*54-2,y=(a[2]-75)*6;
 seg(x,623-y,x+w,623-y,co(0),.33+both*.47,3);seg(x,623-mix(y,((inverted[j]?.[2]??(150-a[2]))-75)*6,mirror),x+w,623-mix(y,((inverted[j]?.[2]??(150-a[2]))-75)*6,mirror),co(1),.9,3)}
 let [xx,yy]=map(progress*T,0);spark(xx,yy,9,white,.95)
}
// Gothic tracery • held pitches open panes in a moving rose window.
function rose(){
 const count=no==12?12:no==16?10:no==5?8:12,wolf=no==23&&!pre?ease((q-270)/2)*(1-ease((q-275)/2)):0;
 let radius=310+11*S(t*.4),a0=no==23?-.012*q:.024*t;
 ticks(720,405,328,120,co(0),5,a0);ring(720,405,335,co(0),.42);
 for(let j=0;j<count;j++){
  let angle=a0+T*j/count;
  let c=co(j%3),en=0;
  for(let o of ns){
   if(o[0]>t)break;
   if(o[1]<t-2||(o[2]%count)!==j)continue;
   let energy=o[1]>t?.7+.4*X((o[0]-t)*3):.74*X((o[1]-t)*1.65);
   if(energy>en){en=energy;c=co(o[4])}
  }
  let reach=radius-41+33*en+wolf*23*S(t*19+j*3.6);
  g.save();g.translate(720,405);g.rotate(angle);
  haze(reach*.78,0,76,c,.24*en);
  for(let k=-6;k<=6;k++){
   let rad=reach-3.85*A(k),span=51+k*3.6;
   for(let sign of [-1,1])bez(39,0,101,sign*span*1.7,rad-41,sign*span,rad,0,c,(k==0?.63:.21)*(.55+en),k==0?1.52:.86)
  }
  diamond(reach*.78,0,11+en*7,4,c,.47+en*.41,PI/2);
  if(en>0)spark(reach,0,4+6*en,c,en);
  g.restore()
 }
 if(no==23){let labels=['C','G','D','A','E','B','F♯','C♯','G♯','E♭','B♭','F'];for(let j=0;j<12;j++){
    let angle=T*j/12+a0-PI/2;let c=wolf&&[8,9].includes(j)?co(2):white;
    text(720+C(angle)*365,405+S(angle)*356,labels[j],21,c,.78,'italic')}
    for(let j=0;j<7;j++)path(100,u=>[490+u*460,405+(4+wolf*63)*S(t*4+u*(22+wolf*(.4*j))+j*.35)],co(2),1,.42)
 }
 else{for(let k=0;k<7;k++)ring(720,405,31+k*7,co(k),.39)}
}
function pipes(){
 let maxnotes=44;
 for(let j=0;j<maxnotes;j++){
   let x=150+j*26.4,k=(j%11),l=98+321*pow(A(k-5)/5,1.4)+56*S(j*.15+t*.2);
   let o=last.find(a=>a&&Math.round(pct(a[2])*43)==j),a=o?pin(o[4])*(o[1]>t?1:X(-2*(t-o[1]))):0;
   let c=o?co(o[4]):co(F(j/11)),y=682-l-67*a;
   for(let u=-5;u<=5;u++)seg(x+u*1.9,y,x+u*1.9,686,c,(.09+.47*a)*(.2+.8*cos1(u)),1.19);
   ring(x,y,9.5,c,.52,1,PI,2*PI);seg(x-8,y+26,x+8,y+26,c,.71);seg(x-7,y+29,x+7,y+29,c,.4);
   if(a>.01){spark(x,y,4+6*a,c,a);for(let k=0;k<5;k++)ring(x,y,15+k*7,c,a*.27,1)}
 }
 for(let j=0;j<9;j++)path(132,x=>[113+1214*x,682+j*3-26*S(x*T+j*.1+t*.47)],co(0),.88,.31);
 function cos1(u){return C(u*.84+1)*.5+.5}
}
function roll(){
 let ticks=10*bar;let width=1190;let scale=width/18,x0=578;
 let yk=k=>666-(k-lo+2)/(hi-lo+4)*513;
 for(let j=lo-1;j<=hi+1;j++){
   if(j%12==0){seg(122,yk(j),1317,yk(j),white,.25);text(100,yk(j),'C'+(F(j/12)-1),16,white,.78,'mono','right')}
   else seg(122,yk(j),1317,yk(j),white,.044)
 }
 for(let j=0;j<m.end;j+=bar){
  let x=x0+scale*(when(j,m.b)-t);
  if(x>=122&&x<1318){seg(x,137,x,674,co(1),.15);text(x,119,String(1+Math.round(j/bar)),16,co(1),.7,'mono')}
 }
 for(let a of ns){
    let x=x0+(a[0]-t)*scale,u=x0+(a[1]-t)*scale;
    if(x>1310)break;if(u<126)continue;
    let y=yk(a[2]),z=x<=x0&&x0<u,c=co(a[4]),b=pin(a[4]);
    seg(M(126,x),y,N(1314,u-.5),y,c,(z?1:.51)*b,N(10,425/(hi-lo+1)));
    if(z)spark(x0,y,5,c,b);
    if(a[7]&&x>125)diamond(x,y,5,2.7,white,.68*b)
 }
 seg(x0,131,x0,679,snow,.82,1.72)
}
function lane(){
 let rows=v,step=N(96,554/rows),yt=404-step*(rows-1)*.5;
 for(let i=0;i<rows;i++){
  let y=yt+i*step,c=co(i),name=m.voices[i].split(' (')[0].slice(0,22),a=glow[i];
  if(v>28)name=(i+1)+'  '+name;
  text(300,y,name,N(22,step*.62),c,pin(i)*.93,'sans','right');
  seg(335,y,1340,y,c,.2);bead(335,y,c,i,N(7,step*.15))
 }
 for(let o of ns){
  let i=N(rows-1,o[4]),y=yt+i*step,x=785+(o[0]-t)*69,u=785+(o[1]-t)*69;if(x>1340)break;if(u<340)continue;
  let active=o[0]<=t&&o[1]>t;
  let yy=y+step*(.31-.62*pct(o[2]));seg(M(340,x),yy,N(1340,u-1),yy,co(o[4]),pin(o[4])*(active?1:.52),N(13,step*.29));
  if(active)spark(785,yy,4,co(o[4]),pin(o[4]))
 }seg(785,99,785,710,white,.51,1.6)
}
// A folded bird for each player. Pitch bends its flight through upcoming notes.
// The wings close on an attack and open as the air leaves a phrase.
function flight(){
 let cur=m.lines;
 function locus(i,z){
   let row=cur[i],j=row.findIndex(e=>e[0]>z),a=row[j<0?row.length-1:M(j-1,0)],b=row[j<0?row.length-1:j];
   let alpha=ease((z-a[0])/M(.09,b[0]-a[0])),p=mix(a[2],b[2],alpha);
   let handed=i%2?1:-1,ang=.29*z+.85*i;
   return [720+handed*338*C(ang*.73)+67*S(i*2.1+z*.62),407+handed*110*S(ang)-(p-(69-i*6))*5+28*C(.51*z+i),.61+.40*(.5+.5*S(ang+.89))]
 }
 for(let i=0;i<v;i++){
   if(!cur[i].length)continue;
   let a=last[i],on=a?1-ease((t-a[1])/2.7):0;if(!on)continue;
   let [x,y,z]=locus(i,t),[x1,y1]=locus(i,t-.16),[x2,y2]=locus(i,t+.26);
   let dir=x2>x1?1:-1,ang=lim((y2-y1)/M(20,A(x2-x1)),-.58,.58),pulse=glow[i],c=co(i),alpha=pin(i)*on;
   for(let k=-5;k<=5;k++)path(141,s=>{
    let age=12*(1-s),[a,b]=locus(i,t-age);
    return [a+k*1.3*S(age*.61)*age,b+k*1.55*S(age*.81)*age]
   },c,k==0?1.59:.83,alpha*(k==0?.57:.23))
   for(let o of cur[i]){
    let age=t-o[0];if(age<0||age>=12)continue;let [u,w]=locus(i,o[0]);
    point(u,w,o[7]?3:1.68,c,alpha*(1-age/12));
    if(o[7])ring(u,w,7+age*2,c,alpha*(1-age/12)*.42,1)
   }
   function facet(pts,k,a){g.beginPath();for(let j=0;j<pts.length;j++){j?g.lineTo(...pts[j]):g.moveTo(...pts[j])}g.closePath();g.globalAlpha=alpha*a;g.fillStyle=k;g.fill();stroke(k,1.04,alpha*.74)}
   g.save();g.translate(x,y);g.scale(z*dir,z);g.rotate(ang);
   let f=88*S(t*3.5+.7*i)+pulse*41;
   haze(0,0,138,c,.27*alpha);
   facet([[0,3],[-63,-f-34],[29,-13]],c,.46);
   facet([[-98,18],[-11,-18],[42,2],[-18,17]],c,.63);
   facet([[-72,9],[9,0],[-24,11]],white,.58);
   facet([[3,3],[42,-32],[55,-33],[22,9]],white,.78);
   facet([[42,-32],[74,-25],[49,-24]],c,.83);
   facet([[11,7],[-102,f-32],[-44,-9]],c,.74);
   facet([[11,7],[-102,f-32],[-20,21]],white,.34);
   for(let j=0;j<5;j++)seg(6-j*3,7,-95+j*8,f-32+j*1.8,c,.42*alpha);
   spark(46,-29,2.1+pulse*2,c,alpha);g.restore()
 }
}
// A paper city. Each step is a sounding bass note and its corresponding shadow.
function steps(){
 let bass=ns.filter(o=>o[4]===v-1&&o[0]<=t+.9&&o[0]>t-29);
 let anchor=pre?0:.23;
 for(let j=0;j<22;j++){
   let u=(j+.32*t)%22,dx=u*78-136,y=501+.15*(dx-720)+42*S(.33*u+t*.14);
   for(let h=0;h<3;h++)seg(dx,y+h*7,dx+84,y-40+h*7,co(1),.09+.06*h,1);
   seg(dx,y,dx,y+186,co(1),.22)
 }
 for(let o of bass){
   let age=t-o[0],f=lim(1-age/28),x=1080-39*age,y=431+(50-o[2])*6+4*age;
   for(let h=0;h<8;h++)seg(x,y+3*h,x+54,y-22+3*h,co(0),.49*f*pin(v-1));
   seg(x,y,x,y+180,co(0),.3*f);
   if(age<1.82)spark(x+24,y-10,8,co(0),f*pin(v-1))
 }
 for(let i=0;i<v-1;i++){
   let e=last[i];if(!e)continue;let z=pin(i),c=co(i+1),x=270+i*310,y=443-(e[2]-47)*6+64*S(.43*t+i);
   for(let h=0;h<14;h++){
    let a=h*PI/14;
    g.save();g.translate(x,y);g.rotate(a+t*.1);g.beginPath();g.ellipse(0,0,32+glow[i]*34,89+glow[i]*13,0,0,T);stroke(c,1,z*.33);g.restore()
   }
   if(t<e[1]+.52)spark(x,y,5+glow[i]*5,c,z)
 }
}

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

// One [prelude, fugue] pair of scenes per movement: 1-24 the pairs, 25-27 the appendix (table
// canon, four clocks, permutations), 28 the Moebius extra.  Ink & Air's 29-31 (its own pieces) are dropped.
const scene=[
 ['Ascent','Flight'],['Ribbons','Ribbons'],['Bells','Flight'],['Ribbons','Ribbons'],['Bells','Rose'],['Pipes','Steps'],['Rose','Crown'],['Rain','Rain'],['Rose','Rose'],['Ribbons','Ribbons'],['Bells','Press'],['Rose','Rose'],['Moon','Flight'],['Mirrors','Ribbons'],['Bells','Rose'],['Pipes','Cathedral'],['Moon','Moon'],['Watch','Watch'],['Orrery','Orrery'],['Nerves','Nerves'],['Iris','Iris'],['Rain','Mirrors'],['Rose','Rose'],['Stairs','Scala'],['Mirrors','Mirrors'],['Orrery','Orrery'],['Ribbons','Flight'],['Strip','Strip']
];
const paint={Crown:Masque.choirs,Press:Masque.press,Watch:Masque.watch,Cathedral:cathedral,Scala:scala,Flight:flight,Steps:steps,Ribbons:loom,Ascent:staircase,Bells:bells,Mirrors:mirror,Pipes:pipes,Rain:night,Rose:rose,Stairs:ladder,Strip:strip,Moon:nocturne,Nerves:divide,Orrery:gears,Iris:spectrum,Roll:roll,Parts:lane};
function draw(g0,w,h,part,time,view='Theatre',select=-1,hud=1){
 g=g0;m=part;t=M(0,time);q=at(t,m.b);ns=m.e;solo=select;ed=m.ed;no=m.no;pre=m.pre;bar=m.bar;v=m.voices.length;
 cols=pal[([2,1,2,5,4,0,4,5,3,5,4,2,0,5,3,0,2,4,3,3,0,5,4,0,3,0,1,2,3,3,0][no-1]+(ed=='ink'?1:0))%6];
 if(!m.lines){
  m.lines=Array.from({length:v},()=>[]);m.lo=123;m.hi=-1;
  for(let e of ns){m.lines[e[4]].push(e);m.lo=N(m.lo,e[2]);m.hi=M(m.hi,e[2])}
 }
 lo=m.lo;hi=m.hi;
 last=Array(v).fill(null);glow=Array(v).fill(0);live=[];
 for(let o of ns){
   if(o[0]>t)break;
   last[o[4]]=o;if(t<o[1])live.push(o);
   glow[o[4]]=M(glow[o[4]],(.86*X(-4*(t-o[0]))+(t<o[1]?.38:0))*o[3]/73)
 }
 g.save();g.scale(w/W,h/H);g.lineCap='round';g.lineJoin='round';
 let which=view==='Theatre'?(scene[no-1]||['Bells','Ribbons'])[pre?0:1]:view;if(!paint[which])which=pre?'Bells':'Ribbons';
 if(!['Cathedral','Crown','Press','Watch','Scala'].includes(which))sky();paint[which]();
 shutter();
 if(hud){
  let z=g.createLinearGradient(0,0,0,810);z.addColorStop(0,'#060c18e3');z.addColorStop(.135,'#060c1800');z.addColorStop(.844,'#060c1800');z.addColorStop(1,'#060c18ec');g.globalAlpha=1;g.fillStyle=z;g.fillRect(0,0,1440,810);
  text(51,46,m.roman+'    /    '+m.key.toUpperCase().replace('♯','-SHARP').replace('♭','-FLAT')+'    ·    '+(no<=24?pre?'PRELUDE':'FUGUE':no<=27?'APPENDIX':'EXTRA'),18,co(0),.96,'mono','left');
  text(1387,46,'clAIvier',30,white,.7,'italic','right');
  text(51,759,m.title,35,white,.98,'italic','left');
  if(q<m.end)text(1387,760,'BAR '+String(1+F(q/bar)).padStart(2,'0')+'   /   '+String(Math.ceil(m.end/bar)).padStart(2,'0'),16,white,.72,'mono','right');
  seg(50,792,1390,792,white,.27,1);seg(50,792,50+1340*lim(t/m.duration),792,co(0),.88,2)
 }
 g.restore();return q
}
return {draw,at,when,scene,pal};
})();
if(typeof module!=='undefined')module.exports=Theatre;
window.Theatre=Theatre;
