// The same six divisions read from two different downbeats. The moving
// hairline follows performed time. A tied note has a single continuous mark.
window.voices = (() => {
  const {floor, min, max, PI, exp}=Math;
  const colours=['#a3fff0','#63cfc8','#ffe5a7','#efaa69'], paper='#fff7df';
  const font=(c,s,x,y,f,col)=>{c.font=f;c.fillStyle=col;c.fillText(s,x,y)};
  const dot=(c,x,y,r,k)=>{c.fillStyle=k;c.beginPath();c.arc(x,y,r,0,2*PI);c.fill()};
  function stroke(c,x,y,u,v,k,w){
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=k;c.lineWidth=w;c.stroke()
  }
  function score(p){
    return p.voices.map((name,i)=>{
      const nn=p.notes.filter(n=>n[9]===i), pit=nn.map(n=>n[2]);
      return {name,nn,lo:min(...pit),hi:max(...pit)}
    })
  }
  const cache=new WeakMap();
  function voices(c,t,p,mode,focus){
    if(!cache.has(p))cache.set(p,score(p));
    const lines=cache.get(p), b=paint.bars(t,p), ch=p===hymn;
    const pin=496, span=ch?288:228;
    const place=m=>pin+span*(m-b);
    c.save();const wash=c.createLinearGradient(0,0,0,720);
    wash.addColorStop(0,'#0e2934');wash.addColorStop(.49,'#0a1d2a');wash.addColorStop(1,'#211d21');
    c.fillStyle=wash;c.fillRect(0,0,1280,720);
    const g=c.createLinearGradient(pin-142,0,pin+90,0);
    g.addColorStop(0,'#b7d6dd00');g.addColorStop(.6,'#b7d6dd11');g.addColorStop(1,'#b7d6dd00');
    c.fillStyle=g;c.fillRect(pin-142,0,232,720);
    if(focus!==null){
      c.fillStyle=colours[focus]+'10';c.fillRect(0,68+157*focus,1280,154);
      c.fillStyle=colours[focus];c.fillRect(0,68+157*focus,6,154)
    }
    c.textAlign='left';
    font(c,'Bar  '+min(floor(b)+1,p.end/3),41,52,'italic 37px Slant',paper);
    c.save();c.beginPath();c.rect(198,0,1082,720);c.clip();
    for(let m=max(0,floor(b)-2);m<=min(p.end/3,floor(b)+4);m++){
      const x=place(m);
      stroke(c,x,63,x,688,'#edf8fc42',1);
      if(m===p.end/3)break;
      font(c,String(m+1),x+6,50,'26px Book',m===floor(b)?paper:'#a3b0af');
      for(let i=1;i<6;i++){
        const u=x+i*span/6;
        if(i%2===0)stroke(c,u,69,u,ch?670:372,'#a4ebde1b',1.5);
        if(i===3&&!ch)stroke(c,u,381,u,681,'#f9d89121',1.5)
      }
    }
    stroke(c,pin,63,pin,688,'#fff6cfad',2);
    for(let i=0;i<4;i++){
      const yc=145+i*157, k=colours[i], mute=!ch&&(i<2?mode==='clock':mode==='moth');
      const {nn,lo,hi}=lines[i], y=n=>yc+57-114*(n[2]-lo)/(hi-lo);
      c.save();c.globalAlpha=mute?.18:focus!==null&&i!==focus?.35:1;
      let last;
      for(const n of nn){
        const x=place(paint.bars(n[0],p)), x2=place(paint.bars(n[1],p)), v=y(n);
        if(x>1370)break;
        if(x2<55)continue;
        if(last&&n[10]===last[10]+last[12]){
          const u=place(paint.bars(last[1],p)), h=y(last);
          c.beginPath();c.moveTo(u-4,h);c.bezierCurveTo(u+10,h,x-8,v,x+2,v);
          c.lineWidth=2;c.strokeStyle=k+'91';c.stroke()
        }
        const live=n[0]<=t&&n[1]>t;
        c.lineCap='round';
        stroke(c,x+3,v,x2-3,v,k+(live?'ff':n[0]>t?'ae':'60'),live?12:8);
        if(live){
          c.save();c.shadowBlur=21;c.shadowColor=k;dot(c,pin,v,8+7*exp(-8*(t-n[0])),paper);c.restore()
        }else dot(c,x+2,v,4,k);
        last=n
      }
      c.restore()
    }
    c.restore();
    for(let i=0;i<4;i++){
      const y=145+157*i, k=colours[i], meter=ch||i<2?3:2, beat=floor((b%1)*meter);
      c.save();
      if((!ch&&(i<2?mode==='clock':mode==='moth'))||(focus!==null&&focus!==i))c.globalAlpha=.44;
      font(c,lines[i].name,42,y,'38px Book',k);
      for(let j=0;j<meter;j++)dot(c,51+32*j,y+29,j===beat?8:5,j===beat&&b<p.end/3?paper:k+'66');
      c.restore();
      if(i!==3)stroke(c,42,y+77,1250,y+77,y===302?'#f8d18b61':'#b6cfd424',y===302?2:1)
    }
    c.restore()
  }
  return voices
})();
