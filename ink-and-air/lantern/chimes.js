// The rose has thirteen lights. Each viol sounds a ring, from inside out.
window.rose = (() => {
  const {PI,sin,cos,min,max,exp,floor}=Math, tau=PI*2, step=tau/13;
  const warm='#f2c682', paper='#fff5d0', lead='#08101c', cols=['#ffe5a2','#ff8980','#72efe1','#6a95fc'];
  const clip=x=>min(1,max(0,x)), ease=x=>clip(x)**2*(3-2*clip(x));
  let seed=1714;
  const rnd=()=> (seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296;
  function circle(c,x,y,r,k,w){
    c.beginPath();c.arc(x,y,r,0,tau);
    if(w){c.strokeStyle=k;c.lineWidth=w;c.stroke()}else{c.fillStyle=k;c.fill()}
  }
  function beam(c,x,y,r,col,strength){
    const g=c.createRadialGradient(x,y,0,x,y,r);
    [1,.53,.14,.025,0].forEach((n,i)=>g.addColorStop([0,.08,.32,.67,1][i],col+Math.round(255*clip(n*strength)).toString(16).padStart(2,'0')));
    c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
  }
  function line(c,d,col,w=1){
    c.strokeStyle=col;c.lineWidth=w;c.stroke(new Path2D(d))
  }
  function star(c,r){
    c.beginPath();for(let i=0;i<16;i++){
      const a=i*tau/16, h=r*(i%2?.1:i%4?.43:1);
      c.lineTo(h*cos(a),h*sin(a))
    }c.closePath();c.fillStyle=paper;c.fill();
  }
  const canvas=(w,h,draw)=>{
    const a=document.createElement('canvas');a.width=w;a.height=h;draw(a.getContext('2d'));return a
  };
  function plate(c){
    c.translate(640,360);c.fillStyle='#040813';c.fillRect(-640,-360,1280,720);
    for(let i=0;i<105;i++)
      beam(c,rnd()*1280-640,rnd()*720-360,150+rnd()*300,i%2?'#346182':'#5f395a',rnd()*.34);
    for(let j=0;j<45000;j++){
      c.fillStyle=j%4?'#c0ebff':'#f3db99';c.globalAlpha=(j%19?.05:.78)*rnd()**2;
      c.fillRect(rnd()*1280-640,rnd()*720-360,1+rnd(),1+rnd())
    }
    c.globalAlpha=1;
    for(let side of [-1,1]){
      c.save();c.scale(side,1);
      for(let j=0;j<5;j++)for(let s of [-1,1]){
        c.save();c.scale(1,s);
        circle(c,600,14,232+j*8,'#ddb07848',.9);
        circle(c,591,251,112+j*5,'#8ddcc646',.8);
        c.restore()
      }
      for(let j=0;j<26;j++){
        const x=370+rnd()*242, y=(rnd()-.5)*712;beam(c,x,y,20, warm,.31);
        circle(c,x,y,rnd()*1.2+.45,paper)
      }
      c.restore()
    }
  }
  function windowpane(c){
    c.translate(900,900);c.scale(2,2);
    circle(c,0,0,335,'#02101ceb');
    for(let i=0;i<13;i++){
      c.save();c.rotate(step*i);
      // The two returning ogees meet just beyond a roundel of blue glass.
      const d='M0 -65 Q-22 -115 -28 -176 C-42 -204 -89 -237 0 -313 C89 -237 42 -204 28 -176 Q22 -115 0 -65Z';
      const g=c.createLinearGradient(0,-69,0,-320);
      ['#7c524a','#644166','#2a8884','#183e8b','#4d84bd'].forEach((k,i)=>g.addColorStop(i/4,k));
      const path=new Path2D(d);c.fillStyle=g;c.fill(path);
      c.save();c.clip(path);
      for(let j=0;j<420;j++){
        const x=rnd()*114-57,y=-65-rnd()*250;
        c.fillStyle=rnd()<.5?'#c4e8ff18':'#04092732';
        c.beginPath();c.moveTo(x,y);c.lineTo(x+rnd()*17,y-rnd()*15);c.lineTo(x+rnd()*9,y+3+rnd()*10);c.fill()
      }
      for(let j=0;j<19;j++)circle(c,0,-168,10+12*j,lead,j%3?.55:1.76);
      for(let s of [-1,1]){
        c.save();c.scale(s,1);line(c,'M0 -55 Q0 -191 68 -216 M0 -188 Q52 -237 0 -307 M0 -250 Q30 -216 65 -231 M0 -115 Q45 -137 16 -203',lead,2.4);
        c.restore()
      }
      c.restore();
      line(c,d,lead,7);line(c,d,warm,1);
      circle(c,0,-243,30,lead,4);circle(c,0,-243,29,warm,1.4);
      circle(c,0,-243,23,'#a2e7ff',.9);circle(c,0,-243,13,'#daaa64',.85);
      line(c,'M0 -300 L13 -284 L0 -271 L-13 -284Z M0 -213 L17 -189 L0 -159 L-17 -189Z',warm,1);
      for(let j=0;j<47;j++)circle(c,0,-80-j*5,.62,warm);
      c.save();c.translate(0,-243);star(c,17);c.restore();
      c.rotate(step*.5);
      circle(c,0,-295,18,'#be9e5f',1);circle(c,0,-295,13,'#f8dfab',.5);
      for(let s of [-1,1]){
        c.save();c.scale(s,1);
        line(c,'M0 -200 Q0 -271 39 -304 Q33 -268 0 -263 L0 -214 M0 -276 Q3 -284 15 -287 M0 -314 Q5 -305 16 -303',warm,.75);
        circle(c,25,-286,4,'#f1daa1');c.restore()
      }
      c.restore()
    }
    for(let i=0;i<390;i++){
      c.rotate(tau/390);circle(c,0,-322,i%5?.68:1.89,warm);
      if(i%3===0)line(c,'M0 -325V-331','#d7b273',1.6)
    }
    for(let r of [72,74,77,311,316,318,326,332,336])circle(c,0,0,r,'#e5c185',r%2?.7:1.3);
    circle(c,0,0,70,'#0c2332');
    beam(c,0,0,147,'#bdfffa',.75);
    for(let j=0;j<60000;j++){
      const a=tau*rnd(),r=333*Math.sqrt(rnd());
      c.fillStyle=j%2?'#dffeff28':'#00041b38';c.fillRect(cos(a)*r,sin(a)*r,.9,.9)
    }
  }
  let plates;
  function prepare(){if(!plates)plates=[canvas(1280,720,plate),canvas(1800,1800,windowpane)]}
  function rose(c,t,p,mode){
    prepare();
    let j=0;while(j<p.clock.length-2&&p.clock[j+1]<t)j++;
    const b=min(13,(j+(t-p.clock[j])/(p.clock[j+1]-p.clock[j]))/6);
    const fade=ease((t-p.scoreTime)/4.36), title=1-ease((b-1.05)/1.6);
    const swell=ease((b-4)/4.3)-ease((b-8.5)/3.5), release=ease((b-11.72)/.9);
    const peaks=[0,0,0,0], notes=[0,0,0,0];
    for(const n of p.notes){
      if(n[0]>t)break;
      const v=n[9];peaks[v]=max(peaks[v],(.46+.54*exp((n[0]-t)*3))*exp(-1.8*max(0,t-n[1])));
      notes[v]=n[2]
    }
    c.save();c.drawImage(plates[0],0,0);
    if(title>0){
      c.save();c.globalAlpha*=title;c.textAlign='center';
      c.fillStyle=paper;c.font='italic 49px Slant';c.fillText('The',298,260);
      c.font='85px Book';c.fillText('Thirteenth',298,346);c.fillText('Hour',298,433);
      for(let v of [177,496]){line(c,'M200 '+v+'h76m44 0h76',warm,1);c.save();c.translate(298,v);star(c,14);c.restore()}
      c.restore()
    }
    c.translate(640+287*title+133*swell,360+53*swell);
    const z=1-.106*title+.63*swell-.093*release;
    c.scale(z,z);c.rotate(.29*sin(b*tau/13)**3);
    c.drawImage(plates[1],-450,-450,900,900);
    c.globalCompositeOperation='screen';
    for(let i=0;i<13;i++){
      c.save();c.rotate(step*i);
      const k=ease(1.5*(b-i)),lit=exp(-6*(i+.5-b)**2);
      for(let v=0;v<4;v++){
        const radius=109+v*46+5*sin(notes[v]*.53+i);
        beam(c,0,-radius,66+8*v,cols[v],peaks[v]*(.17+k*.21+lit*.67)*(.6+.4*cos(i*step*3+notes[v]*.49)))
      }
      beam(c,0,-243,118,warm,.82*lit+.11*k+.39*release);
      beam(c,0,-295,31,warm,.89*k);
      if(k>.001){c.translate(0,-295);c.rotate(.6*t);star(c,9*k+9*lit)}
      c.restore()
    }
    beam(c,0,0,336,'#f6c177',.85*release);
    c.globalCompositeOperation='source-over';
    const w=.28+.18*release+.055*swell;
    c.scale(w,w);
    if(mode!=='bare')Moth(c,{t,bank:sin(t)*.17,glow:.75,pulse:peaks[0]*.65,flap:.09+.062*sin(t*1.41)});
    c.restore();
    if(fade){c.fillStyle='rgba(1,6,15,'+fade+')';c.fillRect(0,0,1280,720)}
  }
  rose.prepare=async Image=>{
    prepare();if(!Image)return;
    plates=await Promise.all(plates.map(async p=>{const img=new Image();img.src=p.toBuffer('image/png');await img.decode();return img}))
  };
  return rose
})();
if(!window.paint)window.paint=window.rose;
