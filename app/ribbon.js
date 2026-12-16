/* A moving copperplate for the Fuga sul nastro di Möbius.
   Drag to turn it over, pinch or double-tap to see the engraving.
   No model, graphics library, score font or video is required.

   From the Ink & Air edition by OpenAI Codex (branch ink-and-air: ink-and-air/vespers/ribbon.js),
   where it engraved Vespers' keyboard rework of the quartet.  Ported to the listening app and
   parameterised for the score it is given (tools/build_app.py writes scores/mobius-ribbon.json from
   extras/mobius-fugue/fugue.json): laps = the bars where the three laps start plus the bar after the
   end (default [1,18,34,45]), barq = quarters per bar, subject_q = length of the subject (its notes
   are inked in red), coda = {bar, voices} sounding the head and its mirror at once (red), and
   inscriptions = [{bar, voice, text, mirror}] lettered under a four-note figure (Vespers' B-A-C-H;
   none in the quartet).  The key signature is drawn as three flats (C minor).
   window.Ribbon(canvas, score, {touchAction}) -> {draw(bar, seconds, playing), reset(), destroy()},
   where bar is fractional (1 + quarters / barq). */
(function(){
'use strict';
const {sin,cos,PI,sqrt,abs,min,max,floor,round,pow}=Math, tau=2*PI;
const clamp=(v,a=0,b=1)=>max(a,min(b,v)), lerp=(a,b,t)=>a+(b-a)*t;
const smooth=t=>(t=clamp(t),t*t*(3-2*t));
function random(seed) {
  return ()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
}
function surface(w,h){
  const c=document.createElement('canvas'); c.width=w; c.height=h; return c;
}
let start=[1,18,34,45],BQ=4,SUBJ=8,CODA=0,CODAV=[],INSCR=[];
const ink='#342019', rubric='#a02d18', gilt='#b77b32';
function use(c){start=c.start;BQ=c.BQ;SUBJ=c.SUBJ;CODA=c.CODA;CODAV=c.CODAV;INSCR=c.INSCR;}
const W=4080,H=512,step=4.4,stave=i=>94+108*i;
function bell(p){
  const s='cdefgab'.indexOf((p.spell||'')[0]);
  if(s<0)return round((p.p-60)*7/12);
  const oct=round((p.p-[0,2,4,5,7,9,11][s])/12)-5;
  return 7*oct+s;
}
// The four staves can be read independently. The ink here is a reduction,
// the PDF carries ties and finer details of the performing edition.
const signature=.34;
function timeline(bar,lap){
  const n=start[lap+1]-start[lap],b=bar-start[lap],f=b-floor(b);
  let extra=0;
  if(b>=n-1){
    const next=lap===2?0:lap+1;
    // The clefs pass the aperture in the rest after the last solo note.
    extra=(signature+.055)*((n+signature)/(start[next+1]-start[next]+signature)-1)+signature;
    extra*=smooth((b-(n-.25))/.25);
  }
  return lap+(signature+b+.055-.038*f+.038*smooth((f-.9375)/.0625)+extra)/(n+signature);
}
function plate(score,lap,notes){
  let c=surface(W,H), g=c.getContext('2d',{willReadFrequently:true});
  const rng=random(0x9845+lap);
  const width=W/(start[lap+1]-start[lap]+signature);
  function line(x,y,X,Y,l,color=ink){
    g.strokeStyle=color;g.lineWidth=l;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();
  }
  function oval(x,y,a,b,angle,color){
    g.beginPath();g.ellipse(x,y,a,b,angle,0,tau);g.fillStyle=color;g.fill();
  }
  function stroke(path,l,color=ink){g.lineWidth=l;g.strokeStyle=color;g.stroke(new Path2D(path));}
  function fill(path,color=ink){g.fillStyle=color;g.fill(new Path2D(path));}
  function rest(x,y,len){
    g.save();g.translate(x,y);
    if(len>=2){
      g.fillStyle=ink;g.fillRect(-6,-5,12,5);
    }else if(len===1){
      fill('M-4 -14 L5 -5 L0 3 L5 7 C-4 5 -4 9 1 14 Q-11 9 0 4 L-5 -1 L1 -6 Z');
    }else{
      stroke('M-5 -5 Q-2 -1 4 -6 L0 9',1.65);
      oval(-3.7,-5.6,2.6,2.5,0,ink);
      if(len<.5){stroke('M-7 1 Q-4 5 2 0',1.6);oval(-5.7,.4,2.5,2.5,0,ink);}
    }
    g.restore();
  }
  function bow(x,y,end,d,col){
    g.save();g.translate(x,y);g.scale((end-x)/20,d);
    fill('M0 0 Q10 12 20 0 Q10 8 0 0',col);g.restore();
  }
  // A pair of engraved foliate stops on each of the two long edges.
  function scroll(x,y,r,d){
    g.save();g.translate(x,y);g.scale(r,d);
    stroke('M0 0 C11 8 21 13 29 5 C34 0 25 -5 24 1 C23 5 28 4 26 2 M3 2 Q12 -5 16 -4',1.25,ink);
    fill('M3 1 Q9 12 20 11 Q13 13 7 10 Q5 7 3 1 M8 1 C13 4 19 8 23 3 Q20 3 17 1 Q13 -1 8 1 M13 -3 Q23 -3 27 -10 Q17 -9 13 -3',gilt);
    oval(36,0,1.6,1.6,0,ink);
    g.restore();
  }
  function accidental(x,y,d,col){
    g.save();g.translate(x,y);g.scale(.87,.87);
    if(d<0){
      line(-2,-15,-2,5,1.65,col);
      fill('M-2 5 C13 -3 3 -9 -2 -4 L-2 -2 C4 -7 4 0 -2 5',col);
    }else if(d>0){
      for(let k of [-1,1]){
        line(k*2.5,-11-k,k*2.5,11-k,1.25,col);
        line(-5,k*4+2,5,k*4-2,3,col);
      }
    }else{
      line(-2.5,-13,-2.5,5,1.45,col);line(2.5,-5,2.5,12,1.45,col);
      for(let k of [-1,1])line(-2.5,k*4+1,2.5,k*4-1,3,col);
    }
    g.restore();
  }
  g.fillStyle='#fff9eb';g.fillRect(0,0,W,H);
  for(let side of [1,-1]){
    g.save();
    if(side<0){g.translate(0,H);g.scale(1,-1);}
    for(let [y,l,col] of [[1,3,ink],[4,3,gilt],[8,1.4,ink],[13,1.2,gilt],[39,1.2,gilt],[43,1.1,ink]])
      line(0,y,W,y,l,col);
    for(let b=0;b<start[lap+1]-start[lap];b++){
      const x=(b+signature)*width;
      for(let s of [-1,1])scroll(x+width/2,26,s,1);
      g.fillStyle=ink;g.fillRect(x+width/2-1.25,22,2.5,8);
      oval(x+width/2,26,4,4,0,rubric);oval(x+width/2,26,1.6,1.6,0,'#fff8e6');
      line(x+26,26,x+width/2-43,26,1.1,gilt);
      line(x+width/2+43,26,x+width-26,26,1.1,gilt);
      for(let p of [x+20,x+width-20]){
        oval(p,26,3.6,1.65,0,ink);
        oval(p,26,1.7,.75,0,'#fff8e6');
      }
    }
    g.restore();
  }
  // Clefs cut in the margin, followed by three flats.
  line(4,stave(0)-4*step,4,stave(3)+4*step,2.6);
  for(let i=0;i<4;i++){
    const v=score.voices[i];
    const cy=stave(i), bass=v.clef==='bass';
    for(let j=-2;j<=2;j++)line(4,cy+step*2*j,signature*width,cy+step*2*j,1.05,'#795a40');
    g.save();g.translate(20,cy);
    if(bass){
      fill('M-8 -7 C-6 -21 12 -22 12 -9 C12 2 -2 11 -11 15 C-2 9 6 4 6 -9 C6 -19 -4 -17 -6 -12 Q0 -13 0 -8 C-1 -3 -7 -4 -8 -7');
      for(let j of [-1,1])oval(16,-8+j*4.4,1.8,1.8,0,ink);
    }else if(v.clef==='alto'){
      g.fillStyle=ink;g.fillRect(-8,-18,4,36);g.fillRect(-2,-18,1.5,36);
      for(let j of [-1,1]){
        g.save();g.scale(1,j);
        fill('M0 0 L4 -7 Q6 1 10 -5 C15 -18 5 -19 4 -14 Q8 -13 6 -10 C2 -6 -2 -16 5 -18 C18 -21 18 1 7 -2 Q4 -4 4 0');
        g.restore();
      }
    }else{
      fill('M-2 16 C-21 6 14 -7 6 -27 Q0 -23 0 -16 C1 -5 7 13 6 23 C5 35 -10 30 -8 23 C-6 19 -1 22 -3 25 Q-5 27 -6 26 C-4 31 5 30 5 23 C5 10 -1 -4 -2 -16 Q-2 -27 5 -32 C15 -13 -14 -4 -9 11 Q-7 16 -2 16');
      fill('M-1 12 C-13 4 5 -7 11 5 C16 16 2 23 -7 16 C4 21 13 14 9 7 C7 2 -5 3 -1 12');
    }
    g.restore();
    for(let j=0;j<3;j++)accidental(47+j*11,cy+step*([0,-3,1][j]+(bass?2:v.clef==='alto'?1:0)),-1,ink);
  }
  for(let b=start[lap];b<start[lap+1];b++){
    const x=(b-start[lap]+signature)*width;
    line(x,stave(0)-4*step,x,stave(3)+4*step,b===start[lap]?3:1.45,ink);
    if(b===start[lap])line(x+5,stave(0)-4*step,x+5,stave(3)+4*step,1.35);
    g.fillStyle=ink;g.font='italic 18px Georgia, serif';g.textAlign='center';
    g.fillText(String(b),x+(b===start[lap]?12:9),32);
    for(let i=0;i<4;i++){
      const voice=score.voices[i], cy=stave(i), clef=voice.clef;
      const mid=clef==='bass'?-6:clef==='tenor'?-2:clef==='alto'?0:6;
      const entries=score.subject_entries.filter(e=>e.voice===i);
      for(let j=-2;j<=2;j++)line(x,cy+step*2*j,x+width,cy+step*2*j,1.05,'#795a40');
      const t=(b-1)*BQ;
      const place=time=>x+width*(.055+.962*(time-t)/BQ);
      const arr=[];
      for(const n of voice.events){
        if(n.p==null||n.t>=t+BQ||n.t+n.d<=t)continue;
        const pitch=bell(n), end=min(n.t+n.d,t+BQ);
        const col=entries.some(e=>n.t>=e.t&&n.t<e.t+SUBJ)||(b===CODA&&CODAV.includes(i))?rubric:ink;
        for(let onset=max(n.t,t);onset<end;){
          let d=end-onset;
          if(d===2.5||d===3.5)d=2;
          arr.push({n,x:place(onset),j:mid-pitch,y:cy+step*(mid-pitch),d,onset,pitch,col});
          onset+=d;
        }
      }
      if(!arr.length){
        g.fillStyle=ink;g.fillRect(x+width*.5-6,cy-step*2,12,5);
        continue;
      }
      let cursor=t;
      for(const a of [...arr,{onset:t+BQ,d:0}]){
        while(cursor<a.onset){
          const gap=a.onset-cursor;
          const len=gap>=2&&cursor%2===0?2:gap>=1&&cursor%1===0?1:min(gap,.5);
          rest(place(cursor),cy,len);
          cursor+=len;
        }
        cursor=a.onset+a.d;
      }
      const ins=INSCR.find(z=>z.bar===b&&z.voice===i);
      if(ins&&arr.length===ins.text.length){
        // One statement of the name, and the reflection of its type.
        // The second sounding statement is transposed.
        for(let l=0;l<arr.length;l++){
          g.save();g.translate(arr[l].x,cy+(ins.mirror?-37:47));
          if(ins.mirror)g.scale(-1,1);
          g.font='bold 18px Georgia, serif';g.fillStyle=rubric;
          g.fillText(ins.text[l],0,0);
          g.restore();
        }
      }
      for(const a of arr){
        notes.push({u:lap+a.x/W,v:1-2*a.y/(H-1),on:a.onset,off:a.onset+a.d});
      }
      let altered={};
      for(let k=0;k<arr.length;){
        let a=arr[k],h=k+1;
        while(a.d<1&&h<arr.length&&arr[h].d<1&&floor(a.onset)===floor(arr[h].onset))h++;
        const group=arr.slice(k,h),up=group.reduce((sum,n)=>sum+n.j,0)>0;
        const d=up?-1:1;
        const first=group[0],last=group.at(-1);
        const slope=clamp(.45*(last.y-first.y)/max(1,last.x-first.x),-.2,.2);
        const beamY=d*(max(...group.map(p=>d*(p.y-slope*(p.x-first.x))))+step*6.5);
        const stemX=n=>n.x-5.15*d, tip=n=>beamY+slope*(n.x-first.x);
        for(let note of group){
          const {n,x,y,j,col,pitch}=note, len=note.d;
          const sign=n.spell?.endsWith('es')?-1:n.spell?.endsWith('is')?1:0;
          const old=altered[pitch]??([2,5,6].includes((pitch+70)%7)?-1:0);
          if(sign!==old&&n.t===note.onset)accidental(x-10.2,y,sign,col);
          altered[pitch]=sign;
          for(let m=6;m<=abs(j);m+=2)line(x-8,cy+Math.sign(j)*m*step,x+8,cy+Math.sign(j)*m*step,1.28,col);
          oval(x,y,len>=4?7:6.25,4.2,len>=4?0:-.37,col);
          if(len>=2)oval(x,y,len>=4?3.1:5,2.28,len>=4?1.17:-.61,'#fff8ea');
          if(len===1.5||len===.75||len===3)oval(x+10,y-(j%2===0?step:0),1.55,1.55,0,col);
          if(note.onset+len<n.t+n.d){
            const stop=note.onset+len===t+BQ?place(t+BQ)-4:place(note.onset+len)-4;
            bow(x+4,y-d*6,stop,-d,col);
          }
          if(len<4){
            line(stemX(note),y,stemX(note),tip(note),1.56,col);
            if(group.length===1&&len<1){
              g.save();g.translate(stemX(note),tip(note));g.scale(1,-d);
              fill('M0 -1 C3 7 15 8 7 23 C10 15 10 10 0 6 Z',col);g.restore();
            }
          }
        }
        if(group.length>1){
          line(stemX(first)-.7,tip(first)-d*1.1,stemX(last)+.7,tip(last)-d*1.1,4.1,first.col);
          for(let l=0;l+1<group.length;l++){
            const p=group[l],q=group[l+1];
            if(p.d<.5||q.d<.5){
              const u=p.d<.5?0:.55,v=q.d<.5?1:.45;
              line(lerp(stemX(p),stemX(q),u),lerp(tip(p),tip(q),u)-d*7.6,
                   lerp(stemX(p),stemX(q),v),lerp(tip(p),tip(q),v)-d*7.6,3.6,p.col);
            }
          }
        }
        k=h;
      }
    }
  }
  // The fibres and laid lines move with the paper, never with the screen.
  for(let i=0;i<18000;i++){
    const x=W*rng(),y=H*rng();
    line(x,y,x+1+rng()*6,y+2*rng()-1,rng()*1.3,'rgba(79,34,4,.08)');
  }
  for(let k=0;k<W;k+=48)line(k,0,k+2,H,1.2,'rgba(142,88,50,.06)');
  let levels=[];
  for(let i=0;i<5;i++){
    let w=c.width,h=c.height;
    const data=new Uint32Array(g.getImageData(0,0,w,h).data.buffer);
    levels.push({w,h,data});
    let next=surface(w>>1,h>>1), ctx=next.getContext('2d',{willReadFrequently:true});
    ctx.drawImage(c,0,0,w>>1,h>>1);
    c.width=c.height=1;
    c=next;g=ctx;
  }
  return levels;
}
// The join is at the back. At u = ±π both the transverse coordinate
// and the normal change sign. Sampling the ink a full turn away on the
// reverse keeps a single two-turn strip with no broken seam.
const slices=184, cols=14, stride=cols+1;
function mesh(yaw,elev,roll,sc,w,h,twist,zoom){
  const vtx=[];
  const cy=cos(yaw),sy=sin(yaw),ca=cos(elev),sa=sin(elev),cr=cos(roll),sr=sin(roll);
  function point(u,v){
    const a=.5*u+twist+.16*sin(u+.4);
    const r=sin(a),l=cos(a);
    const x=(1.28+.39*v*r)*sin(u);
    const y=.16*sin(2*u+.6)+.074*sin(u-1)+.39*v*l;
    const z=(.95+.39*v*r)*cos(u);
    const X=x*cy+z*sy,Z=z*cy-x*sy;
    const Y=y*ca-Z*sa;
    return [X*cr-Y*sr,Y*cr+X*sr,y*sa+Z*ca];
  }
  for(let i=0;i<=slices;i++){
    const u=(i/slices-.5)*tau;
    for(let j=0;j<=cols;j++){
      const v=j/cols*2-1;
      const [X,Y,Z]=point(u,v);
      let [ax,ay,az]=point(u+.001,v),[bx,by,bz]=point(u,v+.001);
      ax-=X;ay-=Y;az-=Z;
      bx-=X;by-=Y;bz-=Z;
      let nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
      const r=1/sqrt(nx*nx+ny*ny+nz*nz+1e-26);
      nx*=r;ny*=r;nz*=r;
      const zoom=5.5/(5.5-Z);
      vtx.push({X,Y,Z,x:X*zoom*sc+w*.5,y:h*.5-Y*zoom*sc,z:Z,
        nx,ny,nz, u:u/tau,v, light:0});
    }
  }
  // A single continuous camera move. Frame the outer contour even on
  // narrow canvases. A close view brings the reading point to the centre.
  let xl=Infinity,xr=-Infinity,yt=Infinity,yb=-Infinity;
  for(const {x,y} of vtx){xl=min(xl,x);xr=max(xr,x);yt=min(yt,y);yb=max(yb,y);}
  const room=min(w*.916/(xr-xl),h*.838/(yb-yt));
  const peak=vtx[(slices/2)*stride+(cols/2)];
  const x0=lerp((xl+xr)*.5,peak.x,smooth(zoom-1)),
        y0=lerp((yt+yb)*.5,peak.y,smooth(zoom-1));
  for(let a of vtx){
    a.x=(a.x-x0)*room*zoom+w*.5;
    a.y=(a.y-y0)*room*zoom+h*.499;
  }
  vtx.scale=sc*room*zoom;
  return vtx;
}
// Scanline rasterisation. Texture coordinates are affine on each small
// patch. The depth buffer resolves the overlap when the strip turns.
function paint(a,b,c,atlas,idx,x0,sgn,w,h,col,depth,shine){
  if(a.y>b.y)[a,b]=[b,a];
  if(b.y>c.y)[b,c]=[c,b];
  if(a.y>b.y)[a,b]=[b,a];
  const y0=max(0,Math.ceil(a.y)),y1=min(h,Math.ceil(c.y));
  if(y1<=y0)return;
  const dx1=b.x-a.x,dx2=c.x-a.x,dy1=b.y-a.y,dy2=c.y-a.y;
  const det=dx1*dy2-dx2*dy1;if(abs(det)<1e-7)return;
  const r=1/det;
  const du1=b.u-a.u,du2=c.u-a.u,dv1=b.v-a.v,dv2=c.v-a.v;
  const ux=(du1*dy2-du2*dy1)*r,uy=(du2*dx1-du1*dx2)*r;
  const vx=(dv1*dy2-dv2*dy1)*r,vy=(dv2*dx1-dv1*dx2)*r;
  const zx=((b.z-a.z)*dy2-(c.z-a.z)*dy1)*r,zy=((c.z-a.z)*dx1-(b.z-a.z)*dx2)*r;
  const la=sgn>0?a.key:a.fill,lb=sgn>0?b.key:b.fill,lc=sgn>0?c.key:c.fill;
  const lx=((lb-la)*dy2-(lc-la)*dy1)*r,ly=((lc-la)*dx1-(lb-la)*dx2)*r;
  const rho=max(W*(abs(ux)+abs(uy)),.5*H*(abs(vx)+abs(vy)));
  const level=rho<2.18?0:rho<4.36?1:rho<8.72?2:rho<17.44?3:4;
  const {w:tw,h:th,data:normal}=atlas[idx][level];
  const ex=dx2/dy2,f1=dy1===0?0:dx1/dy1,f2=c.y===b.y?0:(c.x-b.x)/(c.y-b.y);
  for(let y=y0;y<y1;y++){
    const dy=y-a.y;
    let x1=a.x+dy*ex,x2=y<b.y?a.x+dy*f1:b.x+(y-b.y)*f2;
    const left=max(0,Math.ceil(min(x1,x2))),right=min(w,Math.ceil(max(x1,x2)));
    if(left>=right)continue;
    const dx=left-a.x;
    let u=a.u+ux*dx+uy*dy,v=a.v+vx*dx+vy*dy;
    let z=a.z+zx*dx+zy*dy,l=la+lx*dx+ly*dy;
    for(let k=y*w+left,end=y*w+right;k<end;k++,z+=zx,u+=ux,v+=vx,l+=lx){
      if(z<=depth[k])continue;
      depth[k]=z;
      let U=(u+x0)*tw,data=normal;
      if(U<0){U+=tw;data=atlas[(idx+2)%3][level].data;}
      else if(U>=tw){U-=tw;data=atlas[(idx+1)%3][level].data;}
      const V=(.5-.5*sgn*v)*(th-1.01);
      const iu=max(0,min(tw-2,U|0)),iv=max(0,min(th-2,V|0));
      const id=iv*tw+iu;
      const du=clamp(U-iu),dv=clamp(V-iv);
      const A=data[id],B=data[id+1],C=data[id+tw],D=data[id+tw+1];
      const aa=(1-du)*(1-dv),bb=du*(1-dv),cc=(1-du)*dv,dd=du*dv;
      let red=(A&255)*aa+(B&255)*bb+(C&255)*cc+(D&255)*dd;
      let green=((A>>8)&255)*aa+((B>>8)&255)*bb+((C>>8)&255)*cc+((D>>8)&255)*dd;
      let blue=((A>>16)&255)*aa+((B>>16)&255)*bb+((C>>16)&255)*cc+((D>>16)&255)*dd;
      const edge=abs(v);
      const dist=abs(u-.002);
      const fire=dist<.035?(1-dist/.035)*(1-dist/.035)*shine:0;
      let R=red*l+12+fire*50,G=green*(.944*l-.037)+5+fire*23,Bb=blue*(.9*l-.1)+5;
      if(edge>.969){
        const fac=edge>.995?.49:.97;
        R=fac*(l*209+44);G=fac*(l*157+27);Bb=fac*(l*70+12);
      }
      col[k]=0xff000000|(min(255,R)|0)|(min(255,G)<<8)|(min(255,Bb)<<16);
    }
  }
}
function print(vertices,atlas,trav,w,h,col,depth,shine){
  for(const a of vertices){
    const {nx,ny,nz,X,Y,Z}=a;
    const light=clamp(-.63*nx+.67*ny+.39*nz,-1,1);
    let front=0,back=0;
    // Low-frequency occlusion from the rest of the sheet. Two faces of
    // a single band have very different skylight in a deep fold.
    for(let k=cols/2;k<vertices.length-stride;k+=stride*8){
      const b=vertices[k],dx=b.X-X,dy=b.Y-Y,dz=b.Z-Z;
      const q=dx*dx+dy*dy+dz*dz+.1;
      const occ=(nx*dx+ny*dy+nz*dz)*abs(b.nx*dx+b.ny*dy+b.nz*dz)/(q*q);
      if(occ>0)front+=occ;else back-=occ;
    }
    const bounce=.48+.075*Y+.08*Z-.03*X;
    const rim=pow(1-abs(nz),4)*.17;
    a.key=(bounce+.553*max(0,light)+rim+.085*max(0,-light))*(1-min(.45,front*.092));
    a.fill=(bounce+.553*max(0,-light)+rim+.085*max(0,light))*(1-min(.45,back*.092));
  }
  for(let i=0;i<slices;i++){
    let u=(i+.5)/slices-.5;
    for(let j=0;j<cols;j++){
      const k=i*stride+j;
      const a=vertices[k],b=vertices[k+stride],c=vertices[k+stride+1],d=vertices[k+1];
      const sgn=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)<0?1:-1;
      const x=trav+(sgn===1?0:(u<0?1:-1));
      const lap=floor(x+u);
      const idx=(lap+3)%3, shift=x-lap;
      paint(a,b,c,atlas,idx,shift,sgn,w,h,col,depth,shine);
      paint(a,c,d,atlas,idx,shift,sgn,w,h,col,depth,shine);
    }
  }
}
function backdrop(w,h){
  const c=surface(w,h),g=c.getContext('2d');
  const img=g.createImageData(w,h),A=img.data,rng=random(0x72);
  for(let y=0;y<h;y++){
    const y0=y/h-.45,y1=(y/h-.83)*9;
    for(let x=0;x<w;x++){
      const k=(y*w+x)*4,x0=x/w-.42,x1=(x/w-.52)*3.4;
      const d=(1-1.4*x0*x0-1.1*y0*y0);
      const l=clamp(d,0,1)-.82*Math.exp(-x1*x1-y1*y1);
      const n=4*(rng()-.5);
      A[k]=13+l*15+n;A[k+1]=21+l*20+n;A[k+2]=27+l*20+n;A[k+3]=255;
    }
  }
  g.putImageData(img,0,0);
  return new Uint32Array(img.data.buffer);
}
function leaf(g,vertices,trav,bar,notes,depth,w,h){
  const beat=(bar-1)*BQ;
  for(const note of notes){
    if(note.on>beat||note.off<=beat)continue;
    const i=(note.u-trav+.5)*slices,j=(note.v+1)*.5*cols;
    if(i<0||i>=slices||j<0||j>=cols)continue;
    const k=floor(i)*stride+floor(j),f=i-floor(i),d=j-floor(j);
    const a=vertices[k],b=vertices[k+stride],c=vertices[k+stride+1],e=vertices[k+1];
    if((b.x-a.x)*(e.y-a.y)-(e.x-a.x)*(b.y-a.y)>=0)continue;
    const at=prop=>lerp(lerp(a[prop],b[prop],f),lerp(e[prop],c[prop],f),d);
    const x=at('x'),y=at('y'),z=at('z');
    if(x<0||y<0||x>=w||y>=h||depth[(y|0)*w+(x|0)]>z+.034)continue;
    const gain=1+.18*max(0,1-4*(beat-note.on));
    const u=slices/W*gain,v=cols/H*gain;
    g.save();
    g.transform((b.x-a.x)*u,(b.y-a.y)*u,(a.x-e.x)*v,(a.y-e.y)*v,x,y);
    const f0=g.createRadialGradient(-2,-2,1,0,0,8);
    f0.addColorStop(0,'#fff8d8');f0.addColorStop(.44,'#f6b342');f0.addColorStop(.87,'#a74910');f0.addColorStop(1,'#381105');
    g.fillStyle=f0;g.strokeStyle='#6b3416';g.lineWidth=1.4;
    g.beginPath();g.ellipse(0,0,7.6,5.5,-.37,0,tau);g.fill();g.stroke();
    g.restore();
  }
}
function garnet(g,vertices,trav,depth,w,h,sc){
  let turns=round(trav), u=turns-trav;
  const x=(u+.5)*slices,k=min(slices-1,floor(x)), f=x-k;
  const i=k*stride+(turns%2?0:cols);
  const a=vertices[i],b=vertices[i+stride];
  const X=lerp(a.x,b.x,f),Y=lerp(a.y,b.y,f),Z=lerp(a.z,b.z,f);
  if(X<0||X>=w||Y<0||Y>=h||depth[(Y|0)*w+(X|0)]>Z+.05)return;
  const r=max(3,.032*sc*5.5/(5.5-Z));
  g.save();g.translate(X,Y);g.scale(r,r);
  function disc(radius,stops){
    const grad=g.createRadialGradient(-.36,-.46,.03,0,0,radius);
    for(let [p,c] of stops)grad.addColorStop(p,c);
    g.fillStyle=grad;g.beginPath();g.arc(0,0,radius,0,tau);g.fill();
  }
  disc(1.24,[[0,'#fff4cd'],[.47,'#b0732e'],[.7,'#fff3ae'],[.94,'#6f3916'],[1,'#291311']]);
  disc(.91,[[0,'#ffede0'],[.21,'#f75329'],[.48,'#ae2c0c'],[.79,'#57160b'],[1,'#fc8e49']]);
  g.restore();
}
window.Ribbon=function(canvas,score,opts){
  opts=opts||{};
  const cfg={start:score.laps||[1,18,34,45],BQ:score.barq||4,SUBJ:score.subject_q||8,
    CODA:score.coda?score.coda.bar:0,CODAV:score.coda?score.coda.voices:[],INSCR:score.inscriptions||[]};
  use(cfg);
  let g=canvas.getContext('2d',{alpha:false});
  const notes=[],atlas=[0,1,2].map(i=>plate(score,i,notes));
  let bg,depth,frame,pixels,w,h,view,ctx;
  let yaw=0,pitch=0,zoom=1,when=0,lastBar=1,lastS=0,anim=0;
  const pointers=new Map(), hooks=[];
  const quiet=typeof matchMedia!=='undefined'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function draw(bar,seconds,playing){
    use(cfg);
    lastBar=bar=clamp(bar,1,start[3]);lastS=seconds;
    if(!canvas.width||!canvas.height)return;
    const factor=min(1.25,1050/sqrt(canvas.width*canvas.height));
    const W0=round(canvas.width*factor),H0=round(canvas.height*factor);
    if(!view||W0!==w||H0!==h){
      w=W0;h=H0;view=surface(w,h);ctx=view.getContext('2d',{alpha:false});
      bg=backdrop(w,h);depth=new Float32Array(w*h);
      frame=ctx.createImageData(w,h);pixels=new Uint32Array(frame.data.buffer);
    }
    const lap=bar<start[1]?0:bar<start[2]?1:2;
    const trav=timeline(bar,lap);
    const t=quiet?0:bar-1;
    const turn=-.12+.36*sin(.33*t)+yaw, tilt=.545+.118*sin(.285*t)+pitch;
    const roll=-.038-.126*cos(.24*t), twist=-.585+.49*sin(.296*t-.13);
    const size=min(w/3.67,h/2.43);
    const vertices=mesh(turn,tilt,roll,size,w,h,twist,zoom);
    depth.fill(-1e4);pixels.set(bg);
    print(vertices,atlas,trav,w,h,pixels,depth,1);
    ctx.putImageData(frame,0,0);
    leaf(ctx,vertices,trav,bar,notes,depth,w,h);
    garnet(ctx,vertices,trav,depth,w,h,vertices.scale);
    g.drawImage(view,0,0,canvas.width,canvas.height);
  }
  function reset(){zoom=1;yaw=pitch=0;draw(lastBar,lastS,false);}
  const touch=canvas.style?.touchAction;
  function destroy(){
    if(canvas.style)canvas.style.touchAction=touch;
    for(const [type,fn] of hooks)canvas.removeEventListener(type,fn);
    if(anim)cancelAnimationFrame(anim);
    if(view)view.width=view.height=1;
    atlas.length=0;
  }
  const on=(name,fn)=>{if(canvas.addEventListener){hooks.push([name,fn]);canvas.addEventListener(name,fn,{passive:false});}};
  function changed(){
    if(!anim)anim=requestAnimationFrame(()=>{anim=0;draw(lastBar,lastS,false);});
  }
  function distance(){
    const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y);
  }
  if(canvas.style)canvas.style.touchAction=opts.touchAction||'none';
  on('pointerdown',e=>{
    if(e.button!==0)return;
    canvas.setPointerCapture?.(e.pointerId);
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,time:e.timeStamp,start:e.clientX,top:e.clientY});
  });
  on('pointermove',e=>{
    const a=pointers.get(e.pointerId);if(!a)return;
    const dx=e.clientX-a.x,dy=e.clientY-a.y;
    const dist=pointers.size>1?distance():0;
    a.x=e.clientX;a.y=e.clientY;
    if(pointers.size>1){
      if(dist>1)zoom=clamp(zoom*distance()/dist,.67,3.2);
    }else{
      yaw+=dx*4.6/canvas.clientWidth/zoom;
      pitch=clamp(pitch+dy*3.6/canvas.clientHeight/zoom,-2.13,1.03);
    }
    changed();
  });
  on('pointerup',e=>{
    const a=pointers.get(e.pointerId);
    if(a&&pointers.size===1&&e.timeStamp-a.time<270&&abs(e.clientX-a.start)<8&&abs(e.clientY-a.top)<8){
      if(when&&e.timeStamp-when<330){zoom=zoom>1.2?1:1.9;changed();when=0;}
      else when=e.timeStamp;
    }
    pointers.delete(e.pointerId);
  });
  for(const type of ['pointercancel','lostpointercapture'])on(type,e=>pointers.delete(e.pointerId));
  on('wheel',e=>{
    if(!e.ctrlKey&&!e.altKey)return;
    e.preventDefault();zoom=clamp(zoom*Math.exp(-e.deltaY*.004),.67,3.2);changed();
  });
  return {draw,reset,destroy};
};
})();
