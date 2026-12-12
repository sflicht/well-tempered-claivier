// Actias. A nocturnal specimen drawn in four leaves of translucent silk.
// The painting is done once. The two wing pairs have separate hinges and
// the narrow ribbons trail behind the hind wings as the moth banks.
window.Moth = (()=>{
  const {PI,sin,cos,abs,pow,min}=Math, turn=2*PI;
  const path=s=>new Path2D(s);
  const grade=(g,...colours)=>{
    colours.forEach((c,i)=>g.addColorStop(i/(colours.length-1),c));
    return g;
  };
  const radial=(c,x,y,r,...stops)=>grade(c.createRadialGradient(x,y,0,x,y,r),...stops);
  const linear=(c,x,y,X,Y,...stops)=>grade(c.createLinearGradient(x,y,X,Y),...stops);
  function ink(c,d,col,width=0){
    if(typeof d==='string')d=path(d);
    if(width){c.lineWidth=width;c.strokeStyle=col;c.stroke(d)}
    else {c.fillStyle=col;c.fill(d)}
  }
  function oval(c,x,y,r,h,tint,a=0){
    c.beginPath();c.ellipse(x,y,r,h,a,0,turn);c.fillStyle=tint;c.fill();
  }
  function line(c,x,y,X,Y,col,w){
    c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);
    c.strokeStyle=col;c.lineWidth=w;c.stroke();
  }
  let seed=10;
  const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  function plate(x,y,w,h,draw,ratio=3){
    let el=document.createElement('canvas');
    el.width=w*ratio;el.height=h*ratio;
    const c=el.getContext('2d');
    c.scale(ratio,ratio);c.translate(-x,-y);
    c.lineJoin=c.lineCap='round';draw(c);
    const stamp=g=>g.drawImage(el,x,y,w,h);
    // In native Skia a canvas source can be snapshotted at every blit.
    // Decode each immutable plate just once for offline movie rendering.
    stamp.prepare=async Image=>{
      if(!Image||!el.toBuffer){
        // Flush lazy rasterization before the playback clock starts.
        if(el.getContext)el.getContext('2d').getImageData(0,0,1,1);
        return;
      }
      const img=new Image();
      img.src=el.toBuffer('image/png');
      await img.decode();
      el=img;
    };
    return stamp;
  }
  function ocellus(c,x,y,size,angle){
    c.save();c.translate(x,y);c.rotate(angle);c.scale(size,size);
    oval(c,1,0,24,26,radial(c,1,0,24,'#f4dc91','#f1c67a87','#ffc25900'));
    oval(c,0,0,15,17.2,'#f1e8b0');
    oval(c,0,-.5,14.5,16.3,'#533b3a');
    oval(c,.2,.7,13.7,14.7,linear(c,0,-13,0,16,'#462d35','#a25d54','#cca160','#ffdd86'));
    for(let i=0;i<160;i++){
      const a=rnd()*turn,l=rnd()*4;
      line(c,(13-l)*cos(a),(14-l)*sin(a),(13+.6*rnd())*cos(a),(14+.7*rnd())*sin(a),rnd()<.48?'#743f486e':'#ffe9af9c',.36);
    }
    oval(c,.15,-1.3,11.1,12.6,'#252336');
    ink(c,'M-10 -6 Q-6 -14 3 -12 Q8 -11 10 -5 Q5 -10 1 -9 Q-5 -9 -10 -6','#758ead');
    oval(c,.55,1.05,7.75,9.35,'#edd8aa');
    oval(c,1,.6,6.9,8,linear(c,0,-8,1,8,'#347276','#b6efdc','#fff4cc'));
    ink(c,'M6 -5 C-2 -11 -8 2 0 7 C-3 3 -1 -4 6 -5','#fffdeb');
    oval(c,8,-4,1.22,1.05,'#fffbc9');
    oval(c,6,-7,.6,.62,'#fffbd5');
    c.restore();
  }
  const fore=path('M6 -23 C44 -64 124 -88 169 -103 Q188 -109 199 -117 C201 -99 192 -73 189 -57 Q186 -34 178 -28 Q176 -10 168 -7 Q165 10 155 13 Q150 28 138 28 Q128 41 116 38 Q107 45 97 41 C71 36 29 25 7 6 Z');
  const hind=path('M7 1 Q63 -19 113 11 Q138 18 130 43 Q133 59 124 65 Q125 79 114 85 Q111 99 101 99 Q95 111 85 111 Q76 116 72 127 L56 125 Q51 116 40 110 Q26 104 26 89 Q16 81 18 68 C10 53 12 31 7 20 Z');
  const lancets=[
    'M13 -20 Q65 -73 194 -112',
    'M20 -23 C76 -57 118 -73 188 -97',
    'M42 -26 C93 -54 150 -64 192 -80',
    'M40 -26 Q73 -38 99 -44 Q144 -54 190 -57',
    'M12 -17 Q52 -28 78 -30 Q127 -30 178 -28',
    'M94 -30 Q128 -21 168 -7',
    'M78 -30 Q105 -14 155 13',
    'M8 -13 Q57 -11 77 -2 Q106 12 138 28',
    'M58 -9 Q100 20 116 38',
    'M8 -6 Q61 8 98 41',
    'M69 -45 Q79 -36 78 -30 Q71 -20 71 -5'
  ];
  const fans=[
    'M10 6 C51 25 84 38 130 43',
    'M20 14 Q71 47 124 65',
    'M54 33 C68 57 87 67 114 85',
    'M9 13 Q44 50 59 64 Q76 82 101 99',
    'M54 59 C67 88 77 100 85 111',
    'M14 21 C38 53 56 88 67 127',
    'M9 19 C24 48 35 78 40 110',
    'M11 16 Q20 43 26 89',
    'M33 23 Q40 35 33 47'
  ];
  function silk(c,front){
    const edge=front?fore:hind,veins=front?lancets:fans;
    c.save();
    ink(c,edge,front?radial(c,106,-53,118,'#ffffd8','#cfefd3','#8cd2bf','#49a9a5'):
      radial(c,27,71,111,'#fff7cf','#c0eac0','#69ceb8','#2f7380'));
    ink(c,edge,front?linear(c,122,-90,150,25,'#fff6c474','#f4ffe600','#24a7ab42','#336d7a99'):
      linear(c,55,7,71,105,'#113c48c9','#073d4400','#baffec00','#32a8a83b'));
    const marks=front?
      ['M-4 -12 C39 -49 102 -70 168 -93 L205 -109 L204 -126 L29 -94Z',
       'M17 7 C114 7 148 31 172 -42 Q182 -78 199 -105',
       'M33 1 C116 -9 143 27 179 -98']:
      ['M17 6 L142 14 L147 49 Q59 31 17 6',
       'M27 31 Q50 121 100 81 Q125 56 123 22',
       'M15 21 Q48 98 98 72 Q110 63 121 28'];
    ink(c,marks[0],'#478d8337');
    ink(c,marks[1],'#258f913a',9);
    ink(c,marks[1],'#e6ffddaa',1.2);
    ink(c,marks[2],'#ffefae42',4.5);
    ink(c,marks[2],'#46747365',.7);
    // Long, irregular rays of pigment between the quills.
    for(let i=0;i<1450;i++){
      const a=(front?-.65:.16)+rnd()*(front?1.22:1.3);
      const r=21+rnd()*127,s=r+10+rnd()*111;
      const x=r*cos(a),y=r*sin(a)+(front?-13:3),X=s*cos(a),Y=s*sin(a)+(front?-13:3);
      line(c,x,y,X,Y,rnd()>.4?'#fff8cb0e':'#1d77740a',rnd()*1.5);
    }
    for(let i=0;i<veins.length;i++){
      const v=path(veins[i]);
      ink(c,v,'#ffffff37',6);
      ink(c,v,'#367b7177',2);
      c.save();c.translate(0,.5);
      ink(c,v,'#ffffcf',1.02);c.restore();
      c.save();c.setLineDash([.3,2.1]);ink(c,v,'#b38b4a88',.56);c.restore();
    }
    if(front){
      ink(c,'M6 -22 Q65 -46 91 -41 Q86 -39 81 -35 Q56 -37 6 -18','#7b4b43bb');
      ink(c,'M-2 -24 C39 -68 129 -94 208 -123 L202 -105 C138 -89 54 -65 14 -14 Z',
        linear(c,14,-25,182,-98,'#4e2431','#9d4947','#421829','#9c6452'));
      ink(c,'M11 -17 C49 -62 133 -85 196 -108','#b96844',2.4);
      ink(c,'M11 -17 C49 -62 133 -85 196 -108','#ffe9a5',1.1);
      ink(c,'M6 -22 C44 -62 125 -91 191 -110','#fed678',1.2);
      for(let i=0;i<310;i++){
        const u=rnd(),v=4*rnd();
        oval(c,17+172*u,-28-112*u+32*u*u+v,.25+rnd()*.6,.3,rnd()<.5?'#ffcf9984':'#391d3281',-.42);
      }
      ocellus(c,84,-36,.73,.17);
      ink(c,'M166 -90 Q189 -100 191 -106 Q186 -91 166 -90','#fffcdb');
    }else ocellus(c,54,52,1,-.55);
    ink(c,edge,'#1d594d3b',12);
    ink(c,edge,'#f9e5a6',5);
    ink(c,edge,'#704042',2.9);
    ink(c,edge,'#eebf74',1.1);
    if(!front){
      // Leave the root of the tail open. The moving part begins here.
      ink(c,'M53 118 Q66 115 77 118 L76 129 L53 129 Z',linear(c,0,118,0,124,'#8bcba900','#9bcfb1'));
    }
    c.restore();
    // Powder and scales. A different fixed pattern for each half.
    c.save();
    const width=front?202:132,height=front?162:127;
    const flecks=Array.from({length:12},()=>new Path2D());
    for(let i=0;i<(front?14700:9100);i++){
      const x=rnd()*width,y=rnd()*height-(front?117:0),a=Math.atan2(y+10,x);
      const shade=rnd()>.25?0:6;
      const X=x+cos(a)*rnd()*1.7,Y=y+sin(a)*rnd()*1.7;
      const dots=flecks[shade+Math.floor(rnd()*6)];
      dots.moveTo(x,y);dots.lineTo(X,Y);
    }
    flecks.forEach((dots,i)=>ink(c,dots,i<6?'#ffffee55':'#00464f29',.28+.06*(i%6)));
    const bumps=front?[[186,-56],[175,-28],[165,-8],[152,11],[136,25],[115,35],[97,38]]:
      [[125,43],[120,63],[110,83],[98,96],[84,107],[40,105],[30,88]];
    for(const [x,y] of bumps){
      oval(c,x,y,2.2,1.75,'#fff1bd');
      oval(c,x,y,1.43,1.21,'#815044');
      for(let j=0;j<6;j++){
        const u=5+2.3*j,a=Math.atan2(y,x);
        oval(c,x-u*cos(a),y-u*sin(a),.92-.09*j,.8-.09*j,'#ffffd7');
      }
    }
    // One final silhouette mask keeps each scale from having to be clipped.
    c.globalCompositeOperation='destination-in';
    ink(c,edge,'#fff');
    c.restore();
  }
  function feeler(c){
    for(let j=0;j<70;j++){
      const t=j/70,w=pow(sin(PI*t),.7),x=8*t+54*t*t,y=-78*t+11*t*t;
      const a=Math.atan2(22*t-78,8+108*t);
      for(const v of [-1,1]){
        const k=(1.2+6.8*w)*(v<0?.9:1.1);
        const tip=a+v*(1.25-.46*t),mid=a+v*1.48;
        c.beginPath();c.moveTo(x,y);
        c.quadraticCurveTo(x+cos(mid)*k*.68,y+sin(mid)*k*.68,x+cos(tip)*k+2*w,y+sin(tip)*k-3*w);
        c.strokeStyle=linear(c,x,y,x+cos(tip)*k,y+sin(tip)*k,'#eaba75','#fff1b5','#f2c784');
        c.lineWidth=.8-.4*t;c.stroke();
      }
    }
    ink(c,'M0 0 Q4 -39 62 -67','#d39e5f',1.68);
    ink(c,'M1 0 Q4 -38 62 -67','#fffae0',.95);
    oval(c,62,-67,1.4,.87,'#ffe1a8',-.51);
  }
  function abdomen(c){
    ink(c,'M-10 6 Q-13 32 -8 58 Q0 74 8 58 Q12 36 10 6 Z','#bb9969');
    for(let i=6;i>=0;i--){
      const y=13+i*7,w=12-i*.8;
      oval(c,0,y,w,10,linear(c,-w,0,w,0,'#89603f','#dec797','#fffde6','#e8d3a8','#72533f'));
      for(let j=0;j<160;j++){
        const z=rnd()*2-1,x=z*w,Y=5*Math.sqrt(1-z*z)+y;
        const end=5*rnd()+Y,a=1.03+rnd()*.2;
        line(c,x,Y-5,x*a,end,rnd()>.6?'#fffbd8e0':'#75473539',.25+rnd()*.7);
      }
    }
  }
  function head(c){
    oval(c,0,-31,11,11,'#e7b777');
    for(const side of [-1,1]){
      oval(c,9*side,-32,4.3,5,'#603137');
      oval(c,9*side,-33,3.2,4,'#233238');
      oval(c,9*side,-34,1.2,1.45,'#c2ecd4');
    }
    oval(c,0,-10,15,21,'#dcc489');
    for(let i=0;i<1700;i++){
      const x=2*rnd()-1,h=21*Math.sqrt(1-x*x),y=-11+h*(2*rnd()-1);
      const tint=abs(x)>.6?'#825136':abs(x)>.36?'#d79660':'#fdf2c8';
      const d=x*(14+rnd()*3),b=y+2+rnd()*9;
      line(c,x*9,y-4,d,b,rnd()<.53?'#ffffe7b7':tint+'a0',.4+rnd()*.57);
    }
    for(let i=0;i<390;i++){
      const x=rnd()*2-1,h=Math.sqrt(1-x*x);
      line(c,x*5,-23,x*(6+rnd()*3),-26-h*(10+8*rnd()),rnd()<.65?'#fffde7':'#e4c795',.58);
    }
  }
  let art;
  function paint(){
    const sides=[1,-1].map(()=>({
      fore:plate(0,-120,204,168,c=>silk(c,true)),
      hind:plate(0,-20,138,152,c=>silk(c,false)),
      feeler:plate(-10,-82,83,91,feeler)
    }));
    return {sides,head:plate(-22,-45,44,77,head),abdomen:plate(-16,-2,32,80,abdomen)};
  }
  function streamer(c,u,t,s,bank){
    // Silk has inertia. The end of the streamer remembers the previous stroke.
    const y1=213-8*cos(u-2.4);
    const left=[],right=[],strand=[],frill=[];
    for(let i=0;i<=25;i++){
      const v=i/25,y=122+v*(y1-122);
      const twist=1.6*PI*v-.69*sin(u-2*v)-.5;
      const x=64-v*(17+11*sin(3.5*v+.1)+10*sin(u-2.3*v)+s*bank*14+7*sin(t*2.4+s*.4));
      const a=1-v;
      const span=9.25*a*a*a+(3.8+4*abs(cos(twist)))*(1-a*a*a)*min(1,a*3.1);
      left.push([x-span,y]);right.push([x+span,y]);
      strand.push([x+span*.69*sin(twist),y]);
      frill.push([x-span*.65+span*.19*sin(2*twist),y]);
    }
    const ribbon=points=>{
      const p=new Path2D();for(const [x,y]of points)p.lineTo(x,y);return p;
    };
    const l=ribbon(left.concat(right.slice().reverse()));l.closePath();
    ink(c,l,linear(c,0,122,0,y1,'#9bcfb1','#dce9b6','#9edde0','#90b39e','#f5dc9e'));
    ink(c,ribbon(strand.concat(right.slice().reverse())),
        linear(c,0,122,0,y1,'#71554400','#855e4b87','#74554865','#9c5c3e8d'));
    ink(c,ribbon(left),'#f3d79c',1.1);ink(c,ribbon(right),'#eed299',1.05);
    ink(c,ribbon(strand),'#fbf0a6cf',.91);
    ink(c,ribbon(frill),'#ffedc388',.69);
    c.save();c.setLineDash([.25,2]);
    ink(c,ribbon(frill),'#fff5ba',.9);c.restore();
  }
  function Moth(c,o={}){
    if(!art)art=paint();
    const {t=0,flap=0,bank=0,pulse=0,glow=0}=o;
    const alpha=c.globalAlpha,u=turn*(flap%1),roll=.5*bank;
    c.save();c.lineCap='round';
    c.translate(0,-3*sin(u));
    const order=bank<0?[0,1]:[1,0];
    for(const front of [false,true]){
      for(const i of order){
        const s=1-2*i,p=art.sides[i],v=front?u:u-.42;
        const lift=(1-cos(v))*.5,angle=(front?1.38:1.3)*lift+s*roll-.025*sin(v*2);
        const pitch=front?-.14*lift-.055*sin(v):.1*lift+.04*sin(v);
        c.save();c.scale(s,1);c.translate(6,front?-15:9);
        c.rotate(pitch);c.transform(cos(angle),-.104*sin(angle),.024*bank*s,1,0,0);c.translate(-6,front?15:-9);
        (front?p.fore:p.hind)(c);
        if(!front)streamer(c,u,t,s,bank);
        const shine=.17*glow+.14*pulse+.075*(1+sin(v+.4*s));
        c.save();c.clip(front?fore:hind);
        // The changing normal of each leaf turns it crepuscular blue,
        // except where a band of lime and amber catches the lamp.
        const edge=abs(sin(angle));
        c.globalAlpha=alpha*(.22*lift+.19*edge*edge);
        c.fillStyle='#132343';c.fillRect(0,-125,205,260);
        c.globalCompositeOperation='screen';c.globalAlpha=alpha*shine;
        c.fillStyle=radial(c,32,front?-34:34,145,'#ffdda3','#feebb4b5','#ffffb200');
        c.fillRect(0,-125,205,260);
        const band=front?191-170*edge:95-117*edge;
        c.globalAlpha=alpha*(.13+.08*pulse+.18*edge);
        c.fillStyle=linear(c,band-26,-29,band+34,18,'#acfff600','#e6ffe3','#f6d67200');
        c.fillRect(0,-125,205,260);
        // A moving pinpoint of light in each crescent.
        const spot=front?[84,-36]:[54,52];
        c.globalAlpha=alpha*(.31*pulse+.18*glow);
        c.fillStyle=radial(c,spot[0],spot[1],22,'#fffbd7','#ffce6c93','#e1ee9e00');
        c.fillRect(spot[0]-23,spot[1]-23,46,46);
        c.globalAlpha=alpha*(.7+.3*pulse);
        oval(c,spot[0]+5*edge-1,spot[1]-3,1.5,1.2,'#fffedd');
        c.restore();
        c.restore();
      }
    }
    for(const i of order){
      const s=i?1:-1;
      c.save();c.scale(s,1);c.translate(5,-36);
      c.rotate(.076*sin(3.1*t+s)+.08*s*bank-.08*cos(u));art.sides[i].feeler(c);c.restore();
    }
    c.save();c.rotate(.052*sin(2*t)-bank*.18);c.scale(1,1-.056*cos(u-.4));art.abdomen(c);c.restore();
    art.head(c);
    c.globalCompositeOperation='screen';c.globalAlpha=alpha*(.24*glow+.27*pulse);
    c.fillStyle=radial(c,0,-8,77,'#ffe679','#f5c97d96','#d4ffef00');c.fillRect(-78,-86,156,158);
    c.restore();
  }
  Moth.prepare=async Image=>{
    if(!art)art=paint();
    const layers=[art.head,art.abdomen,...art.sides.flatMap(p=>[p.fore,p.hind,p.feeler])];
    await Promise.all(layers.map(layer=>layer.prepare(Image)));
  };
  return Moth;
})();
