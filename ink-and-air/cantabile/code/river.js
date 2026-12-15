// The engraved lines are built once per view. The audio clock supplies the
// positions of the lights and the displacement of the reflected image.
const River = (() => {
 const colours = ['#ffd47e','#89e2d1','#f6a492','#9dc2fd','#c9c188','#cba9ec','#ebbb80','#8cc0a3'];
 const {floor,min,max,sin,cos,PI,exp,pow,abs} = Math;
 const tau=2*PI;
 const hue=i=>colours[i%colours.length];
 const clamp=(n,a=0,b=1)=>max(a,min(b,n));
 const mix=(a,b,v)=>a+(b-a)*v;
 const alpha=(c,a)=>c+Math.round(255*clamp(a)).toString(16).padStart(2,'0');
 function surface(w,h){
   const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);
   return c.getContext('2d')
 }
 function rng(n=55109){return ()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296}}
 function rect(p,x,y,w,h,c){p.fillStyle=c;p.fillRect(x,y,w,h)}
 function circle(p,x,y,r,c,stroke=0){
   p.beginPath();p.arc(x,y,r,0,tau);
   if(stroke){p.lineWidth=stroke;p.strokeStyle=c;p.stroke()}else{p.fillStyle=c;p.fill()}
 }
 function seg(p,x,y,X,Y,c,w=1){p.strokeStyle=c;p.lineWidth=w;p.beginPath();p.moveTo(x,y);p.lineTo(X,Y);p.stroke()}
 function mist(p,x,y,r,c,v){
   const g=p.createRadialGradient(x,y,0,x,y,r);
   g.addColorStop(0,alpha(c,v));g.addColorStop(.38,alpha(c,v*.36));g.addColorStop(1,alpha(c,0));
   rect(p,x-r,y-r,r*2,r*2,g);
 }
 function light(p,x,y,r,c,v){
   p.save();p.globalAlpha=v;
   mist(p,x,y,r*6,c,.54);
   seg(p,x-r*4,y,x+r*4,y,c,.45);
   seg(p,x,y-r*3,x,y+r*3,c,.41);
   circle(p,x,y,r*1.35,c);circle(p,x,y,r*.85,'#fff7d8');p.restore();
 }
 function sky(w,h,k){
   const g=surface(w,h),rnd=rng(4283+k),night=k%2===0;
   const gold=night?'#a6c8da':'#e7c278',leaf=night?'#d3e4f4':'#ffda89';
   const col=g.createLinearGradient(0,0,0,h);
   col.addColorStop(0,night?'#070f20':'#04171f');
   col.addColorStop(.64,night?'#1d2a49':'#102f38');
   col.addColorStop(.75,night?'#364761':'#295058');
   col.addColorStop(1,night?'#162337':'#0f3241');
   rect(g,0,0,w,h,col);
   const x=.749*w,y=.39*h,r=min(h*.137,w*.092);
   mist(g,x,y,r*3.4,night?'#91a2de':'#b08849',.34);
   mist(g,.24*w,.61*h,.49*w,'#235456',.34);
   for(let j=0;j<450;j++){
     const a=w*rnd(),b=h*(.12+rnd()*.63);
     if(a<w*.49&&b<h*.38)continue;
     circle(g,a,b,.32+rnd()*.85,alpha('#ebddba',rnd()*.43))
   }
   // A small plate engraved with concentric scales, hatch marks and gilt leaf.
   for(let n of [.98,1.05,1.14,1.53,1.62,2.42])
     circle(g,x,y,n*r,alpha(gold,n===1.05?.59:.21),.83);
   for(let j=0;j<168;j++){
     const a=tau*j/168,d=r*(1.11+(j%7===0?.22:.035));
     seg(g,x+cos(a)*d,y+sin(a)*d,x+cos(a)*r*1.09,y+sin(a)*r*1.09,alpha(gold,j%7===0?.55:.31),.8)
   }
   for(let j=0;j<16;j++){
     const a=tau*(j/16+.013*k);
     circle(g,x+cos(a)*r*1.53,y+sin(a)*r*1.53,1.15,alpha(gold,.71));
   }
   circle(g,x,y,r*.97,night?'#172039':'#203238');
   for(let j=0;j<75;j++){
     const u=(j+.5)/75,dy=2*u-1,s=Math.sqrt(1-dy*dy)*r*.97;
     const px=x-s,py=y+dy*r*.97,wt=r*(1.89-u*1.06)/75;
     const a=.9-.73*u+.064*rnd();
     // An answered pair of plates, gold-leaf sun and silver moon.
     const phase=night?(.5+.23*sin(k*.31)):0;
     seg(g,px+s*2*phase,py,x+s,py,alpha(leaf,a),wt);
     if(j%4===1)seg(g,x+s+11,py,x+s+25+r*rnd(),py,alpha(gold,.22),.68);
   }
   // Thin offset paths carried by wind between the sky and the water.
   for(let band=0;band<3;band++){
     for(let l=0;l<13;l++){
       const y0=h*(.46+.1*band+.005*l);
       g.beginPath();g.moveTo(-5,y0);
       g.bezierCurveTo(w*.24,h*(.27+.014*l+.07*band),w*.59,h*(.81-.014*l),w+5,h*(.35+.14*band+.004*l));
       g.strokeStyle=alpha('#a1c3b3',.083+l*.004);g.lineWidth=.72;g.stroke()
     }
   }
   // The paper grain is part of the static background only.
   for(let i=0;i<w*h/10;i++){
     const x=w*rnd(),y=h*rnd();
     rect(g,x,y,1,1,rnd()>.46?'#fff1bd13':'#08101a32')
   }
   return g.canvas;
 }
 function drawPlate(canvas,map,track,index){
   let fixed,atlas,w,h,unit,windowSize,near,far,focus=-1,follow=false,trackMap,mirror;
   const g=canvas.getContext('2d'),u=map.getContext('2d');
   const tones=track.notes,voices=track.voices.map(()=>[]),length=track.seconds;
   let lo=120,hi=0;
   for(const n of tones){lo=min(lo,n[2]);hi=max(hi,n[2]);voices[n[4]].push(n)}
   const centres=voices.map(row=>row.reduce((n,e)=>n+e[2],0)/max(1,row.length));
   const order=centres.map((_,i)=>i).sort((a,b)=>centres[b]-centres[a]);
   const rank=centres.map((_,i)=>voices.length===1?.5:order.indexOf(i)/(voices.length-1));
   const height=(e)=>h*(.405+.319*(.71*(hi-e[2])/max(1,hi-lo)+.29*rank[e[4]]));
   const at=t=>w*(.04+t*.92/windowSize);
   const tapeX=t=>at(t-near);
   function linePosition(a,b,t){
     const f=clamp((t-a[0])/max(.0001,b[0]-a[0]));
     const v=clamp((f-.1)/.9);
     return mix(height(a),height(b),v*v*(3-2*v));
   }
   function engrave(t){
     near=follow?max(0,t-windowSize*1.12):0;far=follow?min(length,t+windowSize*1.7):length;
     const r=surface(tapeX(far)+w*.06,h),rnd=rng(593);
     const h0=unit*clamp(1.7/Math.sqrt(voices.length),.49,1);
     for(const i of [...order].reverse()){
       const row=voices[i],c=hue(i),dim=focus>=0&&i!==focus;
       if(!row.length)continue;
       const low=voices.length>7&&focus!==i;
       const count=low?5:16;
       const intensity=dim?.16:low?.78:1;
       const a0=rank[i];
       const slices=[];
       let slice;
       for(const n of row){
         if(n[1]<near-windowSize*.2||n[0]>far+windowSize*.2)continue;
         if(!slice||slice.at(-1)[1]+min(3,windowSize*.035)<n[0]){slice=[];slices.push(slice)}
         slice.push(n)
       }
       for(const notes of slices){
         // Each fold begins on an actual attack and tapers as it turns.
         const nodes=notes.map(n=>[tapeX(n[0]),height(n),n]);
         const last=notes.at(-1);
         nodes.push([tapeX(last[1]),height(last),last]);
         function offsets(n,f,j){
           return (j===0||j===nodes.length-1)?0:
             (f-.5)*h0*(1.4+1.24*clamp(n[3]/85))*sin(1.3*n[0]+i)*.65;
         }
         function pass(f,alphaValue,width,luminous=false){
           r.beginPath();r.moveTo(nodes[0][0],nodes[0][1]);
           for(let j=1;j<nodes.length;j++){
             const [x,y,n]=nodes[j-1],[x1,y1,next]=nodes[j];
             const dy=y1-y,sp=x1-x;
             const spread=clamp(sp*.98+abs(dy)*.68,h0*2,h0*27)*(.6+.43*clamp(n[3]/80));
             const angle=sin(i*1.7+.45*n[0]+a0);
             const bow=(f-.5)*spread*(.76+.32*angle);
             const ya=y+offsets(n,f,j-1),yb=y1+offsets(next,f,j);
             r.bezierCurveTo(x+sp*(.36+.31*f),ya+bow,x1-sp*(.43-.24*f),yb-bow*.66,x1,yb);
           }
           r.strokeStyle=alpha(luminous?'#ffffea':c,alphaValue*intensity);r.lineWidth=width;r.stroke();
         }
         pass(.5,.095,5*h0);
         for(let j=0;j<count;j++)pass(j/(count-1),j===0||j===count-1?.5:.2,h0*.76);
         pass(.5,.9,h0*1.25);pass(.5,.45,h0*.44,true);
         for(const [x,y,n]of nodes){
           const marked=n[5],a=clamp(n[3]/75,.3,1.25),size=(marked?1.34:.82)*h0*a;
           r.globalAlpha=intensity;
           if(!low&&rnd()<(marked?.26:.078))light(r,x,y,1.16*size,c,.55*intensity);
           circle(r,x,y,size,c);
           if(marked&&!low)circle(r,x,y,size*2.7,alpha(c,.36),.73);
           r.globalAlpha=1
         }
       }
     }
     atlas=r.canvas;
   }
   function layout(){
     const size=canvas.getBoundingClientRect(),scale=max(1,min(2,1510/size.width));
     w=canvas.width=Math.round(scale*size.width);h=canvas.height=Math.round(scale*size.height);
     if(w<1||h<1)return;
     unit=clamp(w/900,.96,2.25);
     fixed=sky(w,h,index+1);mirror=surface(w,h*.34);
     windowSize=follow?min(length,w/h>1.37?19:12):length;
     atlas=null;
     const W=map.width=Math.round(map.clientWidth*2),H=map.height=Math.round(map.clientHeight*2);
     const cells=Math.ceil(W/6),levels=Array(cells).fill(0);
     for(const [t,z,,a] of tones){
       const start=floor(t/length*cells),stop=min(cells-1,floor(z/length*cells));
       for(let i=start;i<=stop;i++)levels[i]+=a*(i===start?1.65:.82);
     }
     const peak=max(...levels,1);
     trackMap=levels.map(n=>Math.min(H*.87,2+H*.76*Math.sqrt(n/peak)));
   }
   function frame(sec){
     if(!fixed)return;
     const t=clamp(sec,0,length),start=clamp(t-windowSize*.42,0,length-windowSize),end=start+windowSize;
     if(!atlas||near>start+.0001||far+.0001<end)engrave(t);
     const x=at(t-start),horizon=h*.76;
     g.drawImage(fixed,0,0);
     const timeLine=clamp(t/length);
     const cx=.749*w,cy=.39*h,R=min(h*.137,w*.092)*1.53;
     const a=(timeLine-.25)*tau;
     light(g,cx+cos(a)*R,cy+sin(a)*R,2.3*unit,'#efcc86',.98);
     g.drawImage(atlas,at(near-start)-at(0),0);
     if(t>.04&&t<length-.05){
       const grad=g.createLinearGradient(0,h*.27,0,horizon);
       grad.addColorStop(0,'#f2d49600');grad.addColorStop(1,'#f2d496de');
       seg(g,x,h*.27,x,horizon,grad,unit*.75);
       for(let i=0;i<voices.length;i++){
         if(focus>=0&&i!==focus)continue;
         const row=voices[i],j=lastIndex(row,t),n=row[j],after=row[j+1];
         if(!n||t>n[1]+.28)continue;
         const y=after&&after[0]-n[1]<min(3,windowSize*.035)?linePosition(n,after,t):height(n);
         const v=clamp(1-(t-n[1])/.28);
         light(g,x,y,unit*(2.3+1.48*exp(-(t-n[0])*6)),hue(i),v)
       }
       light(g,x,horizon,2.25*unit,'#ffce85',.9);
     }
     // Draw the narrow reflected bands from the still-pristine upper image.
     const depth=h-horizon;
     mirror.drawImage(canvas,0,mirror.canvas.height-Math.floor(horizon));
     for(let y=0;y<depth;y+=3){
       const k=y/depth,dx=unit*k*(sin(k*78+t*.67)*8+cos(k*416-t*.53)*11);
       g.globalAlpha=.42*(1-k)*(1-k);
       g.drawImage(mirror.canvas,0,mirror.canvas.height-y*1.32-3,w,3,dx,horizon+y,w,3);
     }
     g.globalAlpha=1;
     seg(g,0,horizon,w,horizon,'#ffdda87d',.86*unit);
     for(let i=0;i<27;i++){
       const xp=w*(.5+.45*sin(8.419*i+.045*t)),y=horizon+depth*(.04+((i*7.473)%1)*.61);
       seg(g,xp,y,xp+w*(.02+.073*pow(i/27,2)),y,'#e7d2ac36',.65)
     }
     const fade=g.createLinearGradient(0,horizon,0,h);
     fade.addColorStop(0,'#05141d00');fade.addColorStop(1,'#03141de8');
     rect(g,0,horizon,w,depth,fade)
   }
   function timeline(sec,loop){
     if(!trackMap)return;
     const W=map.width,H=map.height,x=W*clamp(sec/length);
     u.clearRect(0,0,W,H);
     if(loop)rect(u,loop[0]/length*W,0,W*(loop[1]-loop[0])/length,H,'#cfb0764a');
     trackMap.forEach((y,i)=>rect(u,6*i,(H-y)/2,3.5,y,i*6<x?'#19483e':'#a3b0a7'));
     for(const [t] of track.cues)if(t>0)seg(u,W*t/length,0,W*t/length,H,'#8a5e2d94',1.5);
     seg(u,x,0,x,H,'#885021',3)
   }
   function select(i){focus=i;atlas=null}
   function zoom(active){follow=active;windowSize=follow?min(length,w/h>1.37?19:12):length;atlas=null}
   return {frame,layout,select,zoom,timeline}
 }
 return {drawPlate,hue}
})();
