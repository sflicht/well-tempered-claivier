// The flight through the organ. Drawn once at the actual canvas size.
let plate=null;
function frontispiece(ctx){
 if(plate){ctx.drawImage(plate,0,0);return}
 const c=plate=document.createElement('canvas');c.width=1440;c.height=810;
 const g=c.getContext('2d'),rand=Instrument.rng(116056),PI=Math.PI,T=2*PI,{sin,cos}=Math;
 function line(x,y,a,b,color,w=1,alpha=1){
   g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.strokeStyle=color;g.lineWidth=w;g.globalAlpha=alpha;g.stroke()
 }
 function circle(x,y,r,color,a=1,w=0){
   g.globalAlpha=a;g.beginPath();g.arc(x,y,r,0,T);g.fillStyle=g.strokeStyle=color;g.lineWidth=w||1;w?g.stroke():g.fill()
 }
 function glow(x,y,r,col){
   const grad=g.createRadialGradient(x,y,0,x,y,r);col.forEach((v,i)=>grad.addColorStop(i/(col.length-1),v));g.fillStyle=grad;g.globalAlpha=1;g.fillRect(x-r,y-r,2*r,2*r)
 }
 function shape(points,col,a=1){g.beginPath();g.moveTo(...points[0]);for(let p of points.slice(1))g.lineTo(...p);g.closePath();g.globalAlpha=a;g.fillStyle=col;g.fill()}
 g.fillStyle='#0a121b';g.fillRect(0,0,1440,810);
 glow(1092,341,780,['#8e6952','#2b4850','#182e36','#0a121b00']);
 const light='#ffe2a6',brass='#ce9061',blue='#91d8ce';
 const cx=1041,cy=341;
 for(let j=0;j<3500;j++){
   let x=rand()*730+1020,y=rand()*439+374;
   circle(x,y,.26+Math.abs(rand())**7,light,.14+.57*Math.abs(rand()))
 }
 for(let r of [217,229,232,273,318,331,378,482,494])circle(cx,cy,r,light,.29,.83);
 for(let j=0;j<172;j++){
   let x=T*j/172,l=j%4?4:11;
   line(cx+232*cos(x),cy+232*sin(x),cx+(232+l)*cos(x),cy+(232+l)*sin(x),light,.89,.45)
 }
 glow(cx,cy,278,['#ffab51bf','#d87b3860','#dc843300']);
 let moon=g.createLinearGradient(cx,cy-172,cx,cy+159);moon.addColorStop(0,'#fff1b9');moon.addColorStop(.5,'#f4b76d');moon.addColorStop(1,'#bb5439');
 circle(cx,cy,179,moon);
 for(let y=cy-174;y<cy+176;y+=2.55){
   let w=Math.sqrt(179**2-(y-cy)**2);
   line(cx-w,y,cx+w,y,'#c15d30',.74,.4)
 }
 for(let j=0;j<6;j++){
   let col=['#bb724b','#885c47','#354349','#21373d','#112731','#101c25'][j];
   for(let x=720;x<=1440;x+=1.85){
     let y=384+j*39+21*sin(x*.017+j*21)+14*sin(x*.043+j)+11*rand()+39*cos(j*6+x*.004);
     let r=Math.hypot(x-cx,y-cy);
     if(j<2&&r>176)continue;
     line(x,y,x,j<2?cy+Math.sqrt(179**2-(x-cx)**2):840,col,2.35,.81)
   }
 }
 // Perspective registers are laid out on a pair of rotating logarithmic arcs.
 function pipes(start,end,n,back){
   for(let j=0;j<n;j++){
     let u=j/n,a=start+u*(end-start),p=.23+.95*u,
         x=1050+(225+247*u)*cos(a),y=562+(108+115*u)*sin(a),
         h=(185+205*cos(PI*u*3.87+.51)**2+16*sin(11*u))*p,w=(3.4+15*u)*.88;
     if(!back)h*=.58;
     g.globalAlpha=1;
     let top=y-h;
     let grad=g.createLinearGradient(x-w,top,x+w,top);
     let shades=back?['#161f23','#b88a5d','#ffe2a0','#b8804a','#714d32','#14242b','#0d1821']:['#11232e','#427374','#93b7a6','#567c76','#325960','#13242f','#0f1821'];
     shades.forEach((z,i)=>grad.addColorStop([0,.08,.17,.27,.45,.76,1][i],z));
     g.fillStyle=grad;g.fillRect(x-w,top,w*2,h+360);
     g.beginPath();g.ellipse(x,top,w,w*.27,0,0,T);g.fillStyle='#0b1921';g.fill();g.strokeStyle=back?light:blue;g.lineWidth=.86;g.stroke();
     for(let k of [3,5,h*.68,h*.76,h*.78])line(x-w,top+k,x+w,top+k,back?light:blue,1,.65);
     shape([[x-w*.81,top+h*.68],[x-w*.12,top+h*.68],[x+w*.14,top+h*.76],[x-w*.71,top+h*.76]],'#0c171f');
   }
 }
 pipes(.7,-.72,72,true);pipes(-3.5,-4.92,65,false);
 // Engraved ribbon with a real twist.
 for(let k=0;k<76;k++){
   let v=k/75-.5;g.beginPath();
   for(let j=0;j<=360;j++){
     let u=j/360,x=-26+u*1540+v*78*sin(8*u),y=679-207*Math.exp(-(((u-.33)/.18)**2))+121*sin(8*u-1.6)-156*u**3+v*(121+114*cos(13*u))*sin(11*u-.25);
     j?g.lineTo(x,y):g.moveTo(x,y)
   }
   g.strokeStyle=k%8===0?light:k%3?blue:'#e7c27c';g.lineWidth=k%8===0?1.55:.68;g.globalAlpha=.08+.53*k/75;g.stroke()
 }
 function swallow(x,y,k,r,base,wing,body){
   g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);
   shape([[-33,9],[-72,-32],[-28,-23],[7,-5],[22,-9],[46,-3],[21,2],[4,14],[-9,12],[-54,33],[-30,7]],base);
   shape([[-30,7],[-72,-32],[7,-5],[21,2]],wing);
   shape([[0,8],[-40,-6],[-23,-50],[8,-81],[4,-31],[21,1]],body);
   shape([[8,-81],[-9,-10],[21,1],[4,-31]],wing);
   shape([[-33,9],[-54,33],[-9,12],[21,2]],body);
   line(-23,-50,8,-81,light,1.4,.92);line(-72,-32,-33,9,light,.92,.86);
   g.restore()
 }
 for(let j=0;j<19;j++){let u=j/19;swallow(745+555*u+rand()*47,392-236*u+55*sin(9*u)+rand()*31,.062+.12*Math.abs(rand()),rand()*.45,'#101e25','#172829','#204049')}
 swallow(927,367,2.36,-.31,'#051622','#244454','#0d2c39');swallow(1170,420,1.06,.39,'#75442e','#f2af64','#ffe1a3');
 for(let i=0;i<11500;i++){
    let x=720*(rand()+1),y=(rand()+1)*405;g.fillStyle=rand()>.1?'#ffdaa7':'#040918';g.globalAlpha=Math.abs(rand())*.135;g.fillRect(x,y,1.27,1.27)
 }
 let veil=g.createLinearGradient(0,0,830,0);veil.addColorStop(0,'#0b1218a0');veil.addColorStop(.66,'#0b1218dc');veil.addColorStop(1,'#0b121800');g.fillStyle=veil;g.globalAlpha=1;g.fillRect(0,0,830,810);
 ctx.drawImage(c,0,0)
}
