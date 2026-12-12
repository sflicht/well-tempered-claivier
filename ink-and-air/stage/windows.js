// Five lancets, each with five independently lit registers from top to
// bottom. All glass, lead lines and masonry are drawn by the score viewer.
// Cache only the fixed cartoons. No frame depends on a previous frame.
function fiveWindows(){
 const gold='#f4c67a',paper='#fff2cb',ink='#080d1d',lead='#0a132b';
 const hues=['#f3c078','#ee9b94','#7ecdfa','#9bd7ac','#c7a7ff'];
 const pulse=(a,d=1)=>ease((q-a)/d),span=(a,b,c,d)=>pulse(a,b-a)*(1-pulse(c,d-c));
 const soloist=solo>=0?F(solo/5):-1;
 const audible=(m.audible??-1)&(solo>=0?1<<solo:-1);
 const heard=i=>!!(audible&(31<<(5*i)));
 const grouped=hues.some((_,i)=>!heard(i));
 function gr(x,y,u,w,...cs){let r=g.createLinearGradient(x,y,u,w);cs.forEach((c,i)=>r.addColorStop(i/(cs.length-1),c));return r}
 function box(x,y,w,h,c,a=1){g.fillStyle=c;g.globalAlpha=lim(a);g.fillRect(x,y,w,h)}
 function shape(p,c,a=1,r=0,col=lead){
  g.beginPath();g.moveTo(...p[0]);
  for(let j=1;j<p.length;j++){
   const u=p[j];if(u.length===2)g.lineTo(...u);else if(u.length===4)g.quadraticCurveTo(...u);else g.bezierCurveTo(...u)
  }
  g.closePath();g.fillStyle=c;g.globalAlpha=lim(a);g.fill();if(r>0)stroke(col,r,a)
 }
 function oval(x,y,r,s,c,a=1,w=0,edge=lead){
   g.beginPath();g.ellipse(x,y,r,s,0,0,T);g.fillStyle=c;g.globalAlpha=lim(a);g.fill();if(w)stroke(edge,w,a)
 }
 function star(x,y,r,c=paper,ang=0,n=8,a=1){
  let p=[];for(let j=0;j<2*n;j++){
   let u=ang+PI*j/n,r0=r*(j%2?.235:j%4?.64:1);
   p.push([x+C(u)*r0,y+S(u)*r0])
  }
  shape(p,c,a,r*.036);
  point(x,y,.13*r,paper,a)
 }
 function roselet(x,y,r,c,a=1){
  point(x,y,r,ink,a);ring(x,y,r,gold,a,.67);ring(x,y,r*.92,c,a,.75);
  for(let j=0;j<8;j++){
    g.save();g.translate(x,y);g.rotate(j*T/8);oval(.54*r,0,.26*r,.149*r,j%2?gold:c,a);g.restore()
  }
  point(x,y,r*.17,paper,a)
 }
 function lancet(w=106,bottom=592,tip=0){
   g.beginPath();g.moveTo(-w,bottom);g.lineTo(-w,143);
   g.bezierCurveTo(-w,91,-.54*w,tip+34,0,tip);
   g.bezierCurveTo(.54*w,tip+34,w,91,w,143);
   g.lineTo(w,bottom);g.closePath()
 }
 function sunGlass(){
  // A sunburst pieced from rhombi above a folded red mountain range.
  const x=0,y=212;
  const colors=['#ffc653','#ff9833','#cf3439','#f4652c','#fbde74','#a83745'];
  for(let j=0;j<42;j++){
   let a=j*T/42;
   g.save();g.translate(x,y);g.rotate(a);
   let h=106+74*noise(j+27);
   shape([[0,-60],[-6,-80],[0,-h],[6,-79]],colors[j%6],.93,1.3);
   shape([[0,-60],[0,-h],[6,-79]],j%2?paper:'#ce4034',.59,.54);
   g.restore()
  }
  point(x,y,72,'#d33926');ring(x,y,72,lead,1,3);ring(x,y,68,gold,.94,1.92);
  point(x,y,57,gr(-33,173,31,259,'#ffffe0','#ffe17a','#f57b20'));ring(x,y,57,lead,1,2.2);
  for(let j=0;j<24;j++){let a=T*j/24;diamond(62*C(a),y+62*S(a),5,3,paper,.92,a+PI/2)}
  star(0,y,44,'#fffada',0,12);ring(0,y,28,gold,.94,1.7);
  for(let k=0;k<3;k++){
   let y=309+k*47;
   for(let j=-2;j<=2;j++){
    let x=j*55-17*k,h=y-5-noise(j+7*k)*51;
    shape([[x-91,y+65],[x,h],[x+92,y+65]],['#a63541','#842341','#3d244b'][k],1,2);
    shape([[x-91,y+65],[x,h],[x-7,h+29],[x+6,h+49],[x-14,y+65]],['#ff973b','#df413a','#be4651'][k],.91,1.74);
    shape([[x-34,h+(y+65-h)*.38],[x,h],[x+27,h+(y+65-h)*.294],[x+8,h+15],[x-4,h+27]],paper,.89,1.1)
   }
  }
  for(let k=0;k<16;k++){
   let y=420+k*11;
   shape([[-114,y],[-36,y+14,24,y-18,115,y],[115,y+16],[-114,y+17]],['#c55127','#992540','#e36825','#972a41'][k%4],1,1.43);
   diamond(12*C(.58*k),y+7,24+noise(k)*42,4.3,k%3?gold:paper,.91,PI/2)
  }
 }
 function birdsGlass(){
  // The leading edges of the wings are single curves. Individual
  // primaries take separate panes, ivory in light, plum in shadow.
  function swallow(x,y,k,a,s){
    g.save();g.translate(x,y);g.rotate(a);g.scale(k*s,k);
    shape([[-2,15],[-95,-54,-69,-127,-45,-165],[-39,-134,-28,-87,11,-26],[8,2]],'#d8deed',1,2.6);
    for(let j=0;j<7;j++){
     let h=j*9.4;
     shape([[0,5-j*4],[-53+h*.34,-27-j*9,-70+h*.4,-92-j*9,-48+.61*h,-154+j*21],[-47+.67*h,-113+j*13,-8+j,-43,7,-12]],j%2?'#fff8e7':'#ffd4b2',.98,1.5)
    }
    shape([[-46,5],[-41,24],[-91,90],[-52,29],[-117,47]],'#ffd4a9',1,2.16);
    shape([[-59,21],[-42,0,-19,-15,24,-6],[39,-20,57,-24,65,-9],[97,2],[57,3],[12,35,-21,33,-59,21]],paper,1,2.45);
    shape([[-59,21],[6,31,32,2,50,-3],[49,10],[5,38,-22,32,-59,21]],'#d78077',.91,1.37);
    shape([[63,-9],[96,1],[59,1]],gold,1,1.34);
    point(54,-8,3.7,ink);point(54.6,-9,.9,paper);
    shape([[13,-3],[-6,1,-7,42,-9,84],[-34,66,-59,21,-19,-4]],'#ae627f',1,2.31);
    for(let j=0;j<4;j++)bez(-14+j*7,-2,-41+j*7,23,-19+j*3,55,-9+j*3,65-j*4,paper,.69,1.92);
    g.restore()
  }
  for(let j=0;j<12;j++){
    let y=82+j*43;
    bez(-117,y,-30,y-43,20,y+54,117,y,j%2?paper:'#ea6f6d',.8,1.8)
  }
  swallow(-11,189,.87,-.32,1);swallow(7,342,.89,.19,-1);swallow(-7,480,.68,-.34,1)
 }
 function rainGlass(){
  // Three banks of cloud. Double curved drops cut into a blue pool.
  for(let y=420;y<603;y+=13)shape([[-119,y],[-30,y-14,31,y+22,119,y],[119,y+21],[-119,y+21]],y%2?'#164897':'#236597',1,1.92);
  for(let i=0;i<12;i++){
   let r=122-i*9.2;
   oval(0,458,r,r*.42,'#113576',.68,2,i%3?'#6dd9ee':paper)
  }
  for(let i=-4;i<=4;i++){
    let x=i*21;
    seg(x+13,112,x,421,ice,.63,1.1);
    if(!i)continue;
    for(let j=0;j<3;j++){
     let y=196+j*92+noise(i+j*55)*57;
     let w=5+noise(i*j)*5;
     shape([[x,y-3*w],[x-w*.61,y-w,x-w,y-w*.7,x-w,y],[x-w,y+w*1.47,x+w,y+w*1.47,x+w,y],[x+w,y-w*.7,x+w*.61,y-w,x,y-3*w]],j%2?ice:'#137caf',.99,1.4);
     point(x+1,y,.38*w,paper)
    }
  }
  for(let j=0;j<3;j++)for(let i=0;i<9;i++){
   let x=i*27-108,y=91+j*28+11*C(i*2.3+.6*j);
   oval(x,y,28,34,gr(x,y-27,x,y+36,paper,'#77bbdd','#224f98'),1,2)
  }
  shape([[0,204],[-10,316,-62,361,-62,398],[-62,469,62,469,62,398],[62,359,16,316,0,204]],gr(-18,250,13,442,'#0c3176','#328bce','#26d6df','#89e9f2'),1,3.3);
  shape([[0,245],[-14,324,-48,363,-48,402],[-47,417,-35,426,-22,431],[-40,357,5,302,0,245]],paper,.86,1.1);
  for(let j=0;j<6;j++)ring(0,397,8+5*j,j%2?paper:ink,.77,j%2?2:.94);
  star(0,397,25,paper);
  for(let j=0;j<6;j++)diamond(8*S(j),475+j*15,38-j*3,3,j%2?'#aadee8':ice,.9,PI/2)
 }
 function vineGlass(){
  const leaves=['#8fcf60','#118d73','#356c42','#56b76c','#0f735e','#b8d760'];
  function flower(x,y,r,a){
   g.save();g.translate(x,y);g.rotate(a);
   for(let j=0;j<9;j++){
    g.rotate(T/9);
    shape([[0,0],[-r*.38,-r*.53,-r*.46,-r*.84,0,-r],[r*.46,-r*.84,r*.38,-r*.53,0,0]],j%2?'#ff8f5f':'#e03950',1,1.72)
   }
   point(0,0,r*.38,gold);ring(0,0,r*.38,ink,1,1.49);star(0,0,r*.25,paper);g.restore()
  }
  for(let j=0;j<11;j++){
    let y=87+j*48,sign=j%2?1:-1;
    g.save();g.translate(0,y);g.scale(sign,1);
    bez(-5,63,64,35,42,11,-13,-7,lead,1,11);
    bez(-5,63,64,35,42,11,-13,-7,'#c1b24c',1,5);
    for(let k=0;k<4;k++){
      g.save();g.translate(28,14+k*7);g.rotate(-.88+k*.51);
      let w=43+noise(j*k+25)*30;
      shape([[0,0],[23,-24,w*.65,-21,w,0],[w*.65,20,29,23,0,0]],leaves[(j+k)%6],1,1.92);
      seg(0,0,w,0,paper,.81,1.3);
      for(let n=1;n<4;n++)seg(10*n,0,10*n+12,-11,lead,.88,1.36);
      g.restore()
    }
    g.restore()
  }
  for(let j=0;j<5;j++)flower(22*C(j*2.53),123+j*95,26+j*1.7,.42*j)
 }
 function starsGlass(){
   for(let n=0;n<7;n++){
    g.save();g.translate(0,306);g.rotate(n*.41);
    oval(0,0,67,242,'#091938',.21,1.24,'#ffdba4');g.restore()
   }
   for(let j=0;j<56;j++){
    let x=noise(j+56)*190-95,y=91+noise(j+940)*464;
    star(x,y,4+noise(j+935)*11,j%2?paper:'#94c2f4',j*.7,5)
   }
   let moon=gr(-60,150,43,285,paper,gold,'#ec8c45');
   for(let j=0;j<5;j++)ring(0,219,75+5*j,j%2?paper:ice,.75,j%2?1.2:.78);
   shape([[29,154],[-64,129,-102,246,-37,279],[23,311,63,265,71,220],[49,252,6,249,-9,216],[-18,189,-10,168,29,154]],moon,1,2.4);
   star(34,198,28,paper,.27);star(-28,344,37,gold,0);
   star(49,414,28,paper,-.4);
   star(-21,475,24,paper,.095);star(17,534,19,gold,-.58)
 }
 const ice='#a3efef';
 function plate(i){
  let c;
  if(typeof OffscreenCanvas!=='undefined')c=new OffscreenCanvas(520,1232);
  else{
    if(typeof document!=='undefined')c=document.createElement('canvas');
    if(!c||!c.getContext)c=new g.canvas.constructor(520,1232);
    else{c.width=520;c.height=1232}
  }
  let main=g;
  try{
   g=c.getContext('2d');g.scale(2,2);g.translate(130,12);
   g.lineJoin='round';g.lineCap='round';
   let colors=[['#241544','#80182f','#e8501c','#f99d23','#be2440'],['#423771','#982f5d','#e54a58','#f57487','#a93a6c'],['#093561','#142d85','#1f5fba','#1585a4','#304585'],['#082a30','#0c3d45','#14565e','#138772','#1f6847'],['#0a1643','#211560','#57238b','#362977','#342a93']][i];
   g.save();lancet();g.clip();
   box(-116,0,232,600,colors[0]);
   for(let y=0;y<620;y+=24){
    for(let x=-136;x<131;x+=24){
     let r=F(5*noise(15*y+x+14*i));
     let off=12*(F(y/24)%2);
     shape([[x+off,y],[x+12+off,y+24],[x+off,y+48],[x-12+off,y+24]],colors[r],.71+.29*noise(3*y-x),1.35)
    }
   }
   ;[sunGlass,birdsGlass,rainGlass,vineGlass,starsGlass][i]();
   // Flecks in the glaze sit above the lead and the individual panes.
   for(let j=0;j<5100;j++){
    let x=204*noise(j+339)-102,y=596*noise(j*17+51);
    box(x,y,1+noise(j+300),1+noise(j+400)*1.6,j%2?paper:night,j%2?.12:.16)
   }
   g.restore();
   for(let j=0;j<=6;j++){
    let d=j*2.58;
    lancet(106+d,592+d*.5,-d*.72);stroke([lead,gold,lead,'#4b464a',lead,'#c7945a',lead][j],j%2?1.35:3.5,1)
   }
   for(let s of [-1,1]){
    for(let j=0;j<34;j++){
     let x=s*101,y=144+j*13;
     diamond(x,y,6,3.9,j%3?gold:hues[i],.86)
    }
    for(let j=0;j<6;j++){
     let y=110+j*94,x=y<142?91*s:98*s;
     roselet(x,y,11.4,hues[i])
    }
   }
   roselet(0,69,24,hues[i]);
   for(let k=-5;k<=5;k++)diamond(k*17,581,6.3,4.1,k%2?gold:paper,.95)
  }finally{g=main}
  return c.transferToImageBitmap?c.transferToImageBitmap():c
 }
 const night='#03091a';
 if(!fiveWindows.plates)fiveWindows.plates=hues.map((_,i)=>plate(i));
 // The player in the foreground really moves every four beats during
 // the superposition. Read the balance from the rendered event velocity.
 const notes=Array.from({length:25},(_,i)=>{
   const e=last[i];if(!e)return {x:0,y:0,p:0,fire:0,note:null};
   const age=t-e[0],after=M(0,t-e[1]);
   const f=(audible&(1<<i))?1:0,power=lim(e[3]/75,.12,1.22);
   const p=f*X(-2.48*after)*(.22+.73*power);
   const pitch=k=>lim((k-[84,74,67,59,49][i%5]+(i===24?13:0))/12,-1,1);
   let pos=pitch(e[2]);
   if(age<.18){
    const row=m.lines[i],prev=row[row.indexOf(e)-1];
    if(prev&&e[0]-prev[1]<.34)pos=mix(pitch(prev[2]),pos,ease(age/.18))
   }
   return {x:pos*66,y:117+94*(i%5)-pos*15,p,fire:f*X(-4.3*age)*power,note:e}
 });
 const summit=span(102,108,110,112);
 const inside=span(109.4,112.1,118.1,122.3),finish=pulse(136,6);
 const macro=grouped?0:span(18.4,21.2,57.8,61);
 const fold=span(107.5,112.2,116.9,122.6)*(grouped?.025:1);
 function energy(i){
   let heat=0,on=0;
   for(let j=i*5;j<i*5+5;j++){
    const u=notes[j];heat+=u.p;on+=u.fire
   }
   return lim(.43*heat+.19*on)
 }
 function illumination(i){
  if(!heard(i))return .14;
  if(soloist!==-1)return 1;
  let wash=span(19.9+i*8,20.45+i*8,27.81+i*8,28.39+i*8);
  let first=span(-.8+i*4,i*4+.54,3.9+i*4,4.91+i*4);
  return lim((grouped?.56:.29)+.46*energy(i)+.35*first+.29*wash+.23*summit+.18*finish)
 }
 function stone(){
   // The sixth panel on either end is blank, so perspective can carry
   // the camera towards an outer choir without revealing an edge.
   for(let i=-2;i<=6;i++){
    let x=254*(i-2);
    if(i<0||i>4){
     g.save();g.translate(x,0);
     for(let j=0;j<9;j++){
      lancet(100-8*j,584-j*13,j*17);stroke(j%3===0?gold:hues[2],j%3===0?1.67:.85,j%3===0?.29:.22)
     }
     for(let j=0;j<17;j++){
      let a=j*T/17;seg(0,308,34*C(a),308+33*S(a),gold,.22)
     }
     g.restore()
    }
    let c=x-127;
    box(c-20,-521,40,1597,gr(c-20,0,c+20,0,ink,'#344352','#132138','#080f1d','#061223','#303e50',ink));
    for(let h of [-14,-11,6,12])box(c+h,-181,1,1006,h===-11?gold:'#7ea9c3',.26);
    for(let y of [94,546,593]){
     for(let j=-3;j<=3;j++)box(c-23+2*A(j),y+j*3.8,46-4*A(j),3.5,j%2?ink:'#9e7653',j%2?.86:.39)
    }
    for(let j=0;j<26;j++){
     let r=5.8+j%2;
     diamond(c,127+15.5*j,r,3.2,gold,.38);
     if(j%3===0)point(c,127+15.5*j,1.06,paper,.82)
    }
    for(let h of [-1,1]){
     for(let j=0;j<5;j++){
      bez(c+h*j*5,95,c+h*(j*8+6),7,c+h*46,-72,c+h*235,-190,j%2?gold:'#516a82',j%2?.38:.44,j%2?1:5.1)
     }
    }
    roselet(c,63,15,gold,.5)
   }
   for(let j=0;j<12;j++){
    let c=j%3===0?gold:ink;
    box(-1160,609+j*3.5,2320,j%3===0?1.3:2,c,j%3===0?.43:.88)
   }
 }
 function render(i){
   let brightness=illumination(i),active=energy(i),c=hues[i],x=(i-2)*254;
   g.save();g.translate(x,0);
   haze(0,293,420,c,.09+.24*active);
   g.globalAlpha=brightness;
   g.drawImage(fiveWindows.plates[i],-130,-12,260,616);
   g.save();lancet(105);g.clip();
   for(let j=0;j<5;j++){
    const k=5*i+j,u=notes[k],y=117+j*94,h=lim(u.p+.3*u.fire);
    if(h<.016){
     box(-107,y-46,214,94,ink,(audible&(1<<k))?.12:.41);continue
    }
    const light=lim(.75*h+.26*u.fire);
    g.globalCompositeOperation='lighter';
    let z=gr(0,y-56,0,y+56,c+'00',c,c+'00');
    box(-111,y-56,222,112,z,.26*light);
    let a=lim(.55*u.p+.68*u.fire);
    haze(u.x,u.y,87,c,.61*a);
    for(let sign of [-1,1]){
     let xx=sign*(j===0?91:98);
     haze(xx,y-7,53,c,.86*a);
     point(xx,y-7,3.36+3.1*u.fire,paper,a);
     bez(xx,y-7,xx*.74,y+sign*22,u.x-34*sign,u.y-sign*18,u.x,u.y,paper,a*.74,1.26);
     seg(xx,y-7,xx,y+59,c,.76*a,1.25)
    }
    g.globalCompositeOperation='source-over';
    // A coloured core and dark halo keep repeated notes readable in glass.
    const b=lim(1.01*u.p+.39*u.fire);
    haze(u.x,u.y,23,ink,b*.83);
    ring(u.x,u.y,8+u.fire*9,ink,b*.9,3.01);
    ring(u.x,u.y,8+u.fire*9,paper,b,1.44);
    spark(u.x,u.y,2.81+u.fire*4,c,b);
    if(u.fire>.1)diamond(u.x,u.y,12*u.fire,2.33,paper,b)
   }
   g.restore();
   // Each side of a window lights in answer to a travelling attack.
   for(let sign of [-1,1]){
     let x0=sign*110;
     let sum=0;
     for(let j=0;j<5;j++)sum+=notes[i*5+j].fire;
     let a=lim(active*.31+sum*.17);
     seg(x0,142,x0,588,c,a,2.38);haze(x0,448,116,c,a*.41);
   }
   // A strip of coloured light, scattered over the sill.
   let y=598;
   for(let j=0;j<5;j++){
    let u=notes[i*5+j],x=(j-2)*37;
    diamond(x,y,5.1+4*u.p,4,c,.36+.62*u.p,PI/2);
    if(u.p>.18)haze(x,y,27,c,u.p*.82)
   }
   g.restore()
 }
 // Eight-beat portraits. The camera settles for each solo, with one short
 // turn into the next. In the dialogue, musical entrances travel between
 // the panels, and never mark a hidden playhead.
 let desk=-2;for(let j=1;j<=4;j++)desk+=pulse(18.86+j*8,2.48);
 let z=1+.029*S(q*.086)+macro*.36+.06*span(80,91,102,106)+fold*2.64;
 let dx=-desk*173*macro+14*S(q*.11)*(1-fold);
 let dy=mix(-295+24*C(q*.106)+macro*(24*C((q-20)*.46)),-397,fold);
 function viewPt(i,x,y){return [720+dx+z*((i-2)*254+x),399+z*(dy+y)]}
 g.save();
 box(0,0,W,H,gr(0,0,0,810,'#09091d','#152b3e','#040d18'));
 g.save();g.translate(720+dx,399);g.scale(z,z);g.translate(0,dy);
 stone();
 for(let i=0;i<5;i++)render(i);
 g.restore();
 g.globalCompositeOperation='lighter';
 for(let i=0;i<5;i++){
  let c=hues[i],a=energy(i),[x,y]=viewPt(i,0,288);
  if(a<.01)continue;
  let u=x+(720-x)*.62;
  let shade=gr(x,y-196,x,H,c+'00',c,c+'00');
  for(let j=0;j<15;j++){
   let offset=180*noise(j+36*i)-90,w=6+23*noise(j+211);
   let x1=x+offset,x2=u+offset*1.46+84*S(t*.18+j*.06+i);
   shape([[x1,y-210],[x1+w,y-176],[x2+w*1.77,H],[x2,H]],shade,a*(.016+.026*noise(j+48)))
  }
  let b=span(59.8,62,79,80);
  if(b>.01&&a>.01){
   // As two statements overlap, an arc joins their pediments.
   for(let k=i+1;k<5;k++){
    let d=energy(k);if(d<.06)continue;
    let [x1,y1]=viewPt(i,0,69),[x2,y2]=viewPt(k,0,69);
    for(let j=0;j<5;j++){
     let arc=44+j*12;
     bez(x1,y1,x1+(x2-x1)*.32,y1-arc,x1+(x2-x1)*.69,y2-arc,x2,y2,j%2?c:hues[k],a*b*d*.54,1.35)
    }
   }
  }
 }
 for(let j=0;j<217;j++){
  let x=noise(j+463)*W+31*C(j*.71+t*.37),y=745-(noise(j+82)*810+t*(2+noise(j+133)*7))%815;
  let u=.42+.31*S(t*1.47+j);
  point(x,y,.65+.87*noise(j+567),hues[j%5],u);
  if(j%11===0)haze(x,y,11,gold,u*.61)
 }
 // The five registers in each window become five illuminated compartments
 // of a rose. The four shared pulses move the rose, once per chord.
 function aperture(){
  let charge=0;
  for(let i=0;i<25;i++)charge+=notes[i].p;
  charge=lim(charge/8);
  const beat=F(q/2),roll=.11*t+beat*.18+.18*ease((q%2)/.82);
  const conv=span(105.1,111.95,118.3,122.6),chord=span(111.2,112.2,119.3,121);
  const [heartX,heartY]=viewPt(2,0,397);
  const cx=mix(heartX,720,inside),cy=mix(heartY,399,inside);
  g.globalCompositeOperation='source-over';
  box(0,0,W,H,night,inside*.976);
  g.globalCompositeOperation='lighter';
  if(conv<.005)return;
  haze(cx,cy,618,'#456bba',.54*inside);
  for(let k=0;k<6;k++)ring(cx,cy,269+15*k,gold,conv*(.16+.21*charge),1.3);
  for(let i=0;i<5;i++){
   const c=hues[i],theta=roll+i*T/5-PI*.5,r0=166-31*chord*(.5-.5*C(PI*q));
   const aura=conv*inside*(heard(i)?1:.15);
   const x0=cx+r0*C(theta),y0=cy+r0*S(theta);
   let r=103+11*C(t*.63+i);
   for(let j=0;j<5;j++){
    const u=notes[i*5+j],a=conv*(.23+.72*u.p)*((audible&(1<<(i*5+j)))?1:.1),rot=theta+j*T/5;
    const x=x0+.65*r*C(rot),y=y0+.65*r*S(rot);
    const [oldX,oldY]=viewPt(i,u.x,u.note?u.y:117+j*94);
    let xx=mix(oldX,x,conv),yy=mix(oldY,y,conv);
    for(let h of [-1,1]){
     bez(cx,cy,cx+113*C(theta+h*.22),cy+113*S(theta+h*.22),xx+76*C(rot+h),yy+76*S(rot+h),xx,yy,c,a*.49,1.36)
    }
    if(inside>.005){
      g.save();g.translate(xx,yy);g.rotate(rot);
      const span=31+8*u.fire,amp=a*inside;
      for(let h=0;h<4;h++){
       ring(0,0,span+h*3.2,c,amp*(.52-h*.09),1.23);
       g.rotate(PI/4);diamond(0,0,span+4,8,c,.23*amp)
      }
      for(let k=0;k<12;k++){
       const ph=k*T/12;point(30*C(ph),30*S(ph),1.62,paper,amp)
      }
      starGlow(0,0,c,amp,u.fire);
      g.restore()
    }
   }
   if(inside>.015){
    ring(x0,y0,r*1.05,c,aura*.74,1.31);
    ring(x0,y0,r,c,aura*.43,.86);
    for(let j=0;j<5;j++){
     ring(x0+r*.53*C(theta+j*T/5),y0+r*.53*S(theta+j*T/5),r*.49,gold,.41*aura,1.48)
    }
    star(x0,y0,17,c,theta,5,aura)
   }
  }
  function starGlow(x,y,c,a,h){haze(x,y,46,c,.64*a);star(x,y,13+11*h,c,0,8,a);point(x,y,4,paper,a)}
  const r=36+24*X(-2.3*(q%2));
  haze(cx,cy,217,paper,conv*.7);
  star(cx,cy,r,paper,roll,10,conv);ring(cx,cy,81,gold,.8*conv,1.29)
 }
 aperture();
 g.globalCompositeOperation='source-over';
 const shade=g.createRadialGradient(720,390,194,720,390,820);
 shade.addColorStop(0,night+'00');shade.addColorStop(.65,night+'21');shade.addColorStop(1,night+'dc');
 box(0,0,W,H,shade);g.restore()
}
