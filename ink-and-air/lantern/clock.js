// The clockmaker's plate. All dimensions are measured on a 1000-unit dial.
// Plates are engraved only once. Each turn of a wheel is a function of beat,
// including its recoil, so a seek can go backward through the escapement.
window.Clockwork = (() => {
  const {sin,cos,PI,sqrt,floor,min,max}=Math, T=PI*2;
  let seed=79241, atlas;
  const plates=[];
  const rand=()=> (seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296;
  const ink='#020e16',deep='#0b2428',dark='#391c0e',bronze='#986134',brass='#d49a54',pale='#ffdfa0',ivory='#fff4cc';
  function grad(g,stops){
    stops.forEach((c,j)=>g.addColorStop(j/(stops.length-1),c));
    return g
  }
  function radial(g,x,y,r,...c){return grad(g.createRadialGradient(x,y,0,x,y,r),c)}
  function gold(g,r,c=[bronze,'#ffde8e','#8b4a23','#dca461','#7e4926','#efbd75','#fff6c8',bronze]){
    return grad(g.createLinearGradient(-r,-r*.44,r,r*.44),c)
  }
  function stroke(g,c,w){g.strokeStyle=c;g.lineWidth=w;g.stroke()}
  function fill(g,c){g.fillStyle=c;g.fill()}
  function ring(g,r,c,w=1,x=0,y=0){
    g.beginPath();g.arc(x,y,r,0,T);if(w)stroke(g,c,w);else fill(g,c)
  }
  function dot(g,x,y,r,c){ring(g,r,c,0,x,y)}
  function path(g,d,c,w=0){
    const p=new Path2D(d);if(w){g.strokeStyle=c;g.lineWidth=w;g.stroke(p)}
    else{g.fillStyle=c;g.fill(p)}
  }
  function line(g,x,y,X,Y,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);stroke(g,c,w)}
  function many(g,n,fn,phase=0){
    for(let i=0;i<n;i++){g.save();g.rotate(phase+i*T/n);fn(i);g.restore()}
  }
  function plate(r,paint,z=1.57,w=r){
    const c=document.createElement('canvas'),d=Math.ceil(r*z)*2;
    c.height=d;c.width=Math.ceil(w*z)*2;w=r*c.width/d;
    const g=c.getContext('2d');g.translate(c.width/2,d/2);g.scale(d/(2*r),d/(2*r));paint(g);
    let picture=c;
    plates.push(async Image=>{
      const img=new Image();
      img.src=c.toBuffer('image/png');
      await img.decode();
      picture=img
    });
    return function(ctx,x=0,y=0,a=0,k=1){
      if(a){ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.drawImage(picture,-w*k,-r*k,2*w*k,2*r*k);ctx.restore()}
      else ctx.drawImage(picture,x-w*k,y-r*k,2*w*k,2*r*k)
    }
  }
  function bead(g,x,y,r,col){
    dot(g,x+1.4,y+1.5,r+1,ink);
    dot(g,x,y,r,radial(g,x-r*.32,y-r*.5,r*1.59,...(col||[ivory,brass,bronze,dark])));
    dot(g,x-r*.32,y-r*.51,r*.14,ivory)
  }
  function star(g,x,y,r,c=pale){
    g.beginPath();
    for(let i=0;i<16;i++){
      const R=i%2?r*.16:(i%4?r*.48:r),a=i*T/16;
      g.lineTo(x+R*cos(a),y+R*sin(a))
    }
    g.closePath();fill(g,c)
  }
  function rail(g,r,w){
    ring(g,r,ink,w+4);
    ring(g,r,gold(g,r),w);
    ring(g,r+w*.5-1.2,'#ffebbc99',1);
    ring(g,r-w*.5+1.1,'#39200dcc',1.5);
    if(w>6){ring(g,r,dark,.85);ring(g,r+.9,'#fff8bfaa',.8)}
  }
  // A custom high-contrast, deeply serifed chapter ring.
  const types={
    I:'M-8 -23 H8 V-22 Q3 -22 3 -19 V19 Q3 22 8 22 V23 H-8 V22 Q-3 22 -3 19 V-19 Q-3 -22 -8 -22Z',
    X:'M-17 -23 H0 V-22 Q-6 -22 -4 -18 L3 -4 L11 -18 Q13 -22 7 -22 V-23 H20 V-22 Q16 -22 13 -18 L4 -2 L14 17 Q16 22 20 22 V23 H2 V22 Q10 22 7 17 L0 3 L-9 18 Q-11 22 -5 22 V23 H-19 V22 Q-14 22 -11 18 L-1 1 L-12 -19 Q-14 -22 -17 -22Z',
    V:'M-20 -23 H-3 V-22 Q-10 -22 -8 -17 L2 12 L13 -16 Q15 -22 8 -22 V-23 H22 V-22 Q18 -22 15 -16 L0 24 H-1 L-15 -17 Q-16 -22 -20 -22Z'
  };
  function hour(g,i){
    const word=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],width=c=>c==='I'?17:38;
    const span=[...word].reduce((s,c)=>s+width(c),0);
    let x=-span/2;
    for(let c of word){
      x+=width(c)/2;
      g.save();g.rotate(x/391);g.translate(0,-391);
      const metal=grad(g.createLinearGradient(-6,-23,6,23),['#b37b44','#ffe2a2','#fff0bf','#d1934f']);
      g.translate(1,2);path(g,types[c],ink,2);g.translate(-1,-2);
      path(g,types[c],metal);path(g,types[c],'#ffefbb',.72);
      g.restore();x+=width(c)/2
    }
  }
  function casework(g){
    const metal=gold(g,455);
    dot(g,0,0,498,radial(g,-186,-220,738,'#236364','#11393c','#13343a','#051d24','#030d17'));
    ring(g,471,metal,49);
    ring(g,467,'#442513',28);
    for(let [r,w] of [[492,12],[482,4],[451,7],[439,4],[433,1.5],[359,3],[333,9]])rail(g,r,w);
    // Counter-wound wire and pierced, leaf-shaped openings.
    many(g,180,i=>{
      g.beginPath();g.moveTo(-8,-462);g.bezierCurveTo(-3,-482,3,-482,8,-462);stroke(g,i%3?brass:pale,1.4);
      g.beginPath();g.moveTo(-8,-474);g.bezierCurveTo(-3,-454,3,-454,8,-474);stroke(g,'#dfac6b',1.4);
      dot(g,0,-468,1.55,pale)
    });
    many(g,12,i=>hour(g,i));
    many(g,60,i=>{
      const major=i%5===0;
      line(g,0,-431,0,major?-418:-423,i%5?brass:pale,major?3.7:1.8);
      dot(g,0,-441,major?3:1.5,major?ivory:brass);
      if(major){star(g,0,-348,8);bead(g,0,-425,3.4)}
      else line(g,0,-355,0,-343,brass,1.4);
    });
    many(g,240,i=>{if(i%4)line(g,0,-355,0,-350,'#d59c58',.8)});
    many(g,12,()=>{
      path(g,'M0 -418 L5 -396 L14 -391 L5 -386 L0 -364 L-5 -386 L-14 -391 L-5 -396Z',brass);
      path(g,'M0 -412 L1 -393 L11 -391 L1 -390 L0 -368 L-2 -390 L-11 -391 L-2 -393Z',pale);
      bead(g,0,-391,4.8)
    },PI/12);
    // Paired vine chasings beside the pierced rosettes.
    many(g,12,()=>{
      for(let d of [1,-1]){
        g.save();g.scale(d,1);
        path(g,'M8 -473 C23 -459 31 -456 48 -461 Q57 -465 57 -459 Q49 -450 29 -455 C17 -458 8 -459 8 -473',dark,2);
        path(g,'M8 -473 C23 -459 31 -456 48 -461 Q57 -465 57 -459 Q49 -450 29 -455 C17 -458 8 -459 8 -473',metal);
        path(g,'M12 -472 Q25 -450 52 -458','#ffe3a1',1.1);
        path(g,'M8 -470 C23 -476 34 -483 55 -477 Q67 -469 51 -468 C41 -467 33 -481 8 -470',dark,2);
        path(g,'M8 -470 C23 -476 34 -483 55 -477 Q67 -469 51 -468 C41 -467 33 -481 8 -470',metal);
        path(g,'M15 -472 Q41 -481 53 -472','#ffe3a1',1);
        g.restore()
      }
      bead(g,0,-468,14.2);dot(g,0,-468,11,deep);
      manyAt(g,0,-468,8,()=>path(g,'M0 -10 Q4 -4 0 0 Q-4 -4 0 -10',brass));
      bead(g,0,-468,3.8)
    });
    // Small marks left by the clockmaker's graver at the edge.
    many(g,720,i=>line(g,0,-445,0,-446-(i%3===0?3:1),'#efc584',.78));
    ring(g,328,ink,3);dot(g,0,0,327,radial(g,-95,-76,435,'#183438','#0b2632','#061220','#030810'));
    // Edge-darkening applied over the dial, under the star map.
    dot(g,0,0,498,radial(g,-115,-266,742,'#cfddce17','#efcb6a07','#010c1211','#0211123b','#00061467'));
    for(let i=0;i<6500;i++){
      const a=T*rand(),r=490*sqrt(rand());g.beginPath();g.arc(0,0,r,a,a+rand()*.06);stroke(g,i%2?'#fdd89815':'#10000031',rand()*.8)
    }
  }
  function manyAt(g,x,y,n,fn){g.save();g.translate(x,y);many(g,n,fn);g.restore()}
  function stars(g){
    for(let i=0;i<745;i++){
      const a=T*rand(), r=320*sqrt(rand()),x=r*cos(a),y=r*sin(a);
      if(i%27===0){dot(g,x,y,15,radial(g,x,y,15,'#fae89a50','#ffeea000'));star(g,x,y,3+rand()*6)}
      else dot(g,x,y,.25+1.3*rand(),['#abc5b6cc','#fdecbccc','#85b8b6aa'][i%3])
    }
    for(let i=0;i<11;i++){
      let a=i*T/11,r=146+rand()*135;
      g.beginPath();
      for(let j=0;j<6;j++){
        let x=r*cos(a),y=r*sin(a);g.lineTo(x,y);g.save();
        g.fillStyle=ivory;g.fillRect(x-1.3,y-1.3,2.6,2.6);g.restore();
        a+=.07+rand()*.05;r=min(319,max(76,r+rand()*84-48))
      }
      stroke(g,'#669395',.72)
    }
  }
  const arcY=582,A=516;
  function pit(g){
    g.save();g.beginPath();g.arc(0,0,326,0,T);g.clip();
    for(let k=-5;k<7;k++){
      g.beginPath();g.ellipse(0,92,385,118+k*19,0,0,T);stroke(g,'#548676a0',.8)
    }
    for(let k=-4;k<=4;k++){if(k)ring(g,Math.hypot(k*105,306),'#538c86a3',.86,k*105,54)}
    line(g,0,-336,0,91,'#c29056ba',1.3);
    for(let k=0;k<4;k++)ring(g,[103,195,268,304][k],'#bc9d68ad',.85);
    many(g,72,i=>line(g,0,-325,0,i%6?-318:-307,brass,i%6?1:2));
    // Trace of the moon. An oblique oval with 28 counted divisions.
    g.save();g.translate(0,-98);g.rotate(.19);
    for(let d of [-4,0,4]){
      g.beginPath();g.ellipse(0,0,244+d,121+d,0,0,T);
      stroke(g,d?'#c1945aab':'#f9d691',d?.9:1.4)
    }
    for(let i=0;i<112;i++){
      const a=T*i/112,x=244*cos(a),y=121*sin(a);
      if(i%4===0){dot(g,x,y,4,ink);bead(g,x,y,3.3)}
      else dot(g,x,y,1.3,'#be9957')
    }
    g.restore();
    dot(g,0,arcY,A,radial(g,-130,140,420,'#423019','#1b1a12','#060e0e','#1d190e'));
    ring(g,A,brass,2,0,arcY);ring(g,A-5,'#9b622f',3,0,arcY);
    // Engine-turning cut into the bedplate, glimpsed between the spokes.
    g.beginPath();g.arc(0,arcY,A-7,0,T);g.clip();
    for(let k=-5;k<=5;k++){
      for(let r=70;r<199;r+=9)
        ring(g,r,'#99703e4a',.86,k*80,255);
      for(let r=16;r<=36;r+=4)
        ring(g,r,'#e9b3663d',1,k*80,277)
    }
    manyAt(g,0,arcY,246,()=>line(g,0,-508,0,-502,'#e9cb93aa',2));
    for(let x of [0,155,-155]){
      const y=x===0?198:151,r=x===0?78:37;
      dot(g,x,y,r+1,'#13110e');ring(g,r-1,'#6b4427',3,x,y);
      for(let h=6;h<r;h+=7)ring(g,h,'#b99a5c4d',1,x,y);
      manyAt(g,x,y,x===0?60:30,()=>line(g,0,-r,0,2-r,'#efc987aa',2));
    }
    g.restore();
  }
  function wheel(z,rim=0){
    const r=z*3.01,root=r-4.6,spokes=z>=28?8:z>=13?6:4;
    return plate(r+9,g=>{
      const metal=gold(g,r,rim?['#6c3f20','#d2843c','#724524','#ffbf70','#8f5126']:undefined);
      const p=new Path2D();
      for(let i=0;i<z;i++){
        for(const [h,r0] of [[-.5,root],[-.25,root],[-.13,r+3.8],[.13,r+3.8],[.25,root],[.5,root]]){
          const a=T*(i+h)/z;p.lineTo(r0*cos(a),r0*sin(a))
        }
      }
      p.closePath();p.moveTo(root-9,0);p.arc(0,0,root-9,0,T,true);
      g.save();g.translate(1,3);g.strokeStyle='#090601';g.lineWidth=3;g.stroke(p);g.restore();
      g.fillStyle=metal;g.fill(p);g.strokeStyle='#ffe2a1b8';g.lineWidth=.87;g.stroke(p);
      ring(g,root-3,dark,1);ring(g,root-5,pale,.76);
      many(g,spokes,()=>{
        g.save();g.scale(r/100,r/100);
        const s='M-13 -13 C-4 -23 -3 -72 -16 -86 L16 -86 C3 -72 4 -23 13 -13 Z';
        path(g,s,metal);path(g,s,bronze,1.3);line(g,-4,-73,-6,-29,pale,1.3);
        if(z>=22)bead(g,0,-81,3.8);g.restore()
      });
      if(z>26){
        many(g,spokes,()=>{
          path(g,'M-6 -47 Q-4 -72 -22 -87 Q-8 -85 0 -74 Q8 -85 22 -87 Q4 -72 6 -47 Z',metal)
          path(g,'M-9 -19 Q-7 -48 0 -58 Q7 -48 9 -19',metal)
          line(g,-4,-23,0,-48,pale);line(g,0,-48,3,-23,dark);
          bead(g,0,-72,3)
        });
        ring(g,65,bronze,3);ring(g,65.8,pale,.85)
      }
      dot(g,0,0,r*.27,metal);ring(g,r*.235,dark,1.3);
      dot(g,0,0,r*.14,ink);bead(g,0,0,r*.105)
    },2)
  }
  function moon(g){
    const r=36;
    dot(g,0,0,r,gold(g,r));dot(g,0,0,r-2,radial(g,-15,-15,55,'#fffce2','#fbdfae','#b99863','#563721'));
    for(let i=0;i<270;i++){
      let a=T*rand(),d=sqrt(rand())*31;
      dot(g,d*cos(a),d*sin(a),rand()*2.6,'#623d1825')
    }
    g.beginPath();g.arc(0,0,r-2,-PI/2,PI/2);g.ellipse(0,0,7,r-2,0,PI/2,PI*1.5);fill(g,'#092230de')
  }
  function hand(g,long){
    const h=long?319:239;
    const s='M0 -'+h+' L7 -'+(h-44)+' Q1 -'+(h-35)+' 5 -'+(h-33)+' L4 64 Q13 74 0 102 Q-13 74 -4 64 L-5 -'+(h-33)+' Q-1 -'+(h-35)+' -7 -'+(h-44)+' Z';
    path(g,s,ink,5);path(g,s,long?pale:'#c88b42');line(g,-1,-h+15,0,89,'#885324',1.5);
    const y=-h+66;
    bead(g,0,y,13);dot(g,0,y,9,ink);star(g,0,y,8);
    ring(g,16,brass,3,0,y);
    if(!long)for(let k of [1,-1]){
      g.save();g.translate(0,y);g.scale(k,1);
      path(g,'M2 -29 C6 -7 33 -28 25 -9 Q22 -3 16 -7 Q25 -12 20 -13 Q6 -12 2 -22 M1 53 Q6 22 18 14 Q32 10 21 25 Q23 11 15 22 Q8 32 1 53',brass);g.restore()
    }
  }
  function planet(g){
    dot(g,0,0,27,radial(g,0,0,27,'#7abec844','#54abca00'));
    bead(g,0,0,10,['#f9ffe1','#77d7c5','#166562','#01091b']);
    g.beginPath();g.ellipse(0,0,23,4,-.49,0,PI);stroke(g,pale,1.8)
  }
  function lens(g){
    dot(g,0,0,43,ink);rail(g,37,9);
    many(g,24,i=>dot(g,0,-36.5,1.8,i%2?dark:pale));
    dot(g,0,0,29,radial(g,-10,-16,43,'#e7cca1','#a65c27','#3d170b','#160d08'));
    g.beginPath();g.arc(0,0,25,-2.84,-1.75);stroke(g,'#fff5de87',2.6)
  }
  // At each engagement the turns at the pitch point add to half a tooth.
  // The number of teeth advanced remains the same in every wheel.
  function train(){
    const gears=[{x:0,y:198,n:36,d:-1,a:0}];
    function mesh(parent,n,direction){
      const j=gears[parent],dist=(j.n+n)*3.01;
      gears.push({x:j.x+dist*cos(direction),y:j.y+dist*sin(direction),n,d:-j.d,
                  a:direction+PI+((direction-j.a)*j.n-PI)/n})
    }
    for(let f of [1,-1]){
      const id=gears.length,mirror=a=>f===1?a:PI-a;
      mesh(0,18,mirror(-.285));
      mesh(id,14,mirror(-.465));
      mesh(id,12,mirror(1.65));
      mesh(id,8,mirror(.45));
    }
    return gears.map(k=>({...k,draw:wheel(k.n,k.n!==36&&k.n!==18)}))
  }
  function make(){
    return {
      dial:plate(500,casework),sky:plate(326,stars),pit:plate(329,pit),
      gears:train(),planet:plate(28,planet,2),
      moon:plate(39,moon,2.5),long:plate(322,g=>hand(g,true),1.9,24),short:plate(241,g=>hand(g,false),2,33),lens:plate(45,lens,2.4),
      glow:plate(139,g=>{
        for(let i=0;i<64;i++){
          g.rotate(T/64);g.beginPath();g.moveTo(-2,0);g.lineTo(0,-40-rand()*89);g.lineTo(2,0);fill(g,'#ffac473f')
        }
        dot(g,0,0,139,radial(g,0,0,139,'#fff9d7','#ffbb434e','#ffb12316','#ff981200'));
        dot(g,0,0,28,radial(g,0,0,29,ivory,ivory,'#ffeeb6','#ffb540'))
      })
    }
  }
  function clock(ctx,o){
    if(!atlas)atlas=make();
    const p=atlas,beat=o.beat,light=o.light,pulse=o.pulse;
    const whole=floor(beat),part=beat-whole,step=whole+1-Math.exp(-16*part)*cos(25*part);
    ctx.save();const alpha=ctx.globalAlpha;
    p.dial(ctx);p.sky(ctx,0,0,beat*T/480);p.pit(ctx);
    for(let {draw,x,y,n,d,a}of p.gears)draw(ctx,x,y,a+d*(beat*.67+step*.33)*T/n);
    const a=beat*T/307-2.12,b=beat*T/145-.39,dx=244*cos(a),dy=121*sin(a);
    // The ringed planet sets behind the boundary of the movement.
    const x=195*cos(b),y=195*sin(b),horizon=arcY-sqrt(A*A-x*x);
    if(y<horizon+21){
      const occluding=y+21>horizon;
      if(occluding){
        ctx.save();
        ctx.beginPath();ctx.rect(-336,-336,672,672);ctx.moveTo(A,arcY);
        ctx.arc(0,arcY,A,0,T,true);ctx.clip('evenodd')
      }
      p.planet(ctx,x,y,b*.18);
      if(occluding)ctx.restore()
    }
    p.moon(ctx,cos(.19)*dx-sin(.19)*dy,-98+sin(.19)*dx+cos(.19)*dy,a+2.3);
    p.short(ctx,0,0,beat*T/720-.82);p.long(ctx,0,0,step*T/60+.32);
    p.lens(ctx);ctx.globalAlpha=alpha*min(1,max(0,light*.86+pulse*.2));p.glow(ctx,0,0,beat*T/530,1);
    ctx.restore()
  }
  // Optional conversion to immutable native images in the offline renderer.
  clock.prepare=async Image=>{
    if(!atlas)atlas=make();
    if(Image&&plates.length){
      await Promise.all(plates.map(fn=>fn(Image)));
      plates.length=0
    }
  };
  return clock
})();
