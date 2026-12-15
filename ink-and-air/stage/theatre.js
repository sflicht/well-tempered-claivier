/* Ink & Air • musical pictures. Pure function of the performance time.
   Each event is [on, off, pitch, velocity, voice, quarter, duration, subject, cents]. */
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

/*SCENES*/
const scene=[
 ['Ascent','Flight'],['Ribbons','Ribbons'],['Bells','Flight'],['Ribbons','Ribbons'],['Bells','Rose'],['Pipes','Steps'],['Rose','Crown'],['Rain','Rain'],['Rose','Rose'],['Ribbons','Ribbons'],['Bells','Press'],['Rose','Rose'],['Moon','Flight'],['Mirrors','Ribbons'],['Bells','Rose'],['Pipes','Cathedral'],['Moon','Moon'],['Watch','Watch'],['Orrery','Orrery'],['Nerves','Nerves'],['Iris','Iris'],['Rain','Mirrors'],['Rose','Rose'],['Stairs','Scala'],['Mirrors','Mirrors'],['Orrery','Orrery'],['Ribbons','Flight'],['Strip','Strip'],['Stairs','Stairs'],['Garden','Garden'],['Windows','Windows']
];
const paint={Windows:fiveWindows,Crown:Masque.choirs,Press:Masque.press,Watch:Masque.watch,Garden:garden,Cathedral:cathedral,Atlas:atlas,Scala:scala,Flight:flight,Steps:steps,Ribbons:loom,Ascent:staircase,Bells:bells,Mirrors:mirror,Pipes:pipes,Rain:night,Rose:rose,Stairs:ladder,Strip:strip,Moon:nocturne,Nerves:divide,Orrery:gears,Iris:spectrum,Roll:roll,Parts:lane};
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
 let which=view==='Theatre'?scene[no-1][pre?0:1]:view;if(!['Cathedral','Crown','Press','Watch','Atlas','Scala','Garden','Windows'].includes(which))sky();paint[which]();
 shutter();
 if(hud){
  let z=g.createLinearGradient(0,0,0,810);z.addColorStop(0,'#060c18e3');z.addColorStop(.135,'#060c1800');z.addColorStop(.844,'#060c1800');z.addColorStop(1,'#060c18ec');g.globalAlpha=1;g.fillStyle=z;g.fillRect(0,0,1440,810);
  text(51,46,m.roman+'    /    '+m.key.toUpperCase().replace('♯','-SHARP').replace('♭','-FLAT')+'    ·    '+(no<=24?pre?'PRELUDE':'FUGUE':no<=27?'APPENDIX':no===30?'INVENTION':'EXTRA'),18,co(0),.96,'mono','left');
  text(1387,46,ed=='air'?'Air':'Ink',34,white,.88,'italic','right');
  text(51,759,m.title,35,white,.98,'italic','left');
  if(q<m.end)text(1387,760,'BAR '+String(1+F(q/bar)).padStart(2,'0')+'   /   '+String(Math.ceil(m.end/bar)).padStart(2,'0'),16,white,.72,'mono','right');
  seg(50,792,1390,792,white,.27,1);seg(50,792,50+1340*lim(t/m.duration),792,co(0),.88,2)
 }
 g.restore();return q
}
return {draw,at,when,scene,pal};
})();
if(typeof module!=='undefined')module.exports=Theatre;
