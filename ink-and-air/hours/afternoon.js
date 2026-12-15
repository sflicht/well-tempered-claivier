/* The west window. Two plates and a handful of moving things.
   All the marks here are in coordinates of a 1440 by 810 impression. */
(function () {
'use strict'
const W=1440,H=810,{sin,cos,PI,min,max,sqrt,abs,pow}=Math, tau=2*PI
const sat=t=>min(1,max(0,t)),smooth=t=>(t=sat(t),t*t*(3-2*t))
const range=(seed)=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)
const night='#111e22',ink='#202a25',gold='#ffdda0',bone='#fff1cd'
function line(g,x,y,u,v,c,w=1){
  g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.strokeStyle=c;g.lineWidth=w;g.stroke()
}
function oval(g,x,y,w,h,c,a=0){
  g.beginPath();g.ellipse(x,y,w,h,a,0,tau);g.fillStyle=c;g.fill()
}
function path(g,points){
  g.beginPath();g.moveTo(...points[0])
  for(let k=1;k<points.length;k++)g.lineTo(...points[k])
  g.closePath()
}
function fill(g,points,c){path(g,points);g.fillStyle=c;g.fill()}
function box(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function grad(g,y,z,...cs){
  const k=g.createLinearGradient(0,y,0,z)
  cs.forEach((c,i)=>k.addColorStop(i/(cs.length-1),c));return k
}
function glow(g,x,y,r,c){
  const k=g.createRadialGradient(x,y,0,x,y,r)
  k.addColorStop(0,c);k.addColorStop(1,c.slice(0,7)+'00');oval(g,x,y,r,r,k)
}
function trace(g,fn,a,b,d=4){
  const p=[]
  for(let x=a;x<=b;x+=d)p.push([x,fn(x)])
  return p
}
// Each pair has its own air, fields and low sun.
const hours=[
  ['#396d88','#a0c8c1','#fff1c9','#759393','#8e9f72','#9da766','#506237',863,112],
  ['#38546b','#87acb7','#ffe7b9','#727f83','#a39962','#96914c','#4c5b35',881,177],
  ['#5d8fa2','#e7dac1','#ffe3ab','#968574','#c5a564','#b9a052','#676638',927,204],
  ['#2b3d50','#687783','#f9bf81','#736b62','#847448','#8b7c47','#515334',893,288],
  ['#58677d','#d59e77','#ffd38a','#976e61','#b17946','#ac7732','#67472b',888,313],
  ['#28394e','#9f6261','#ffa35c','#7f5352','#8b5840','#865333','#4a3832',832,355]
]
function clouds(g,r,h,day,f){
  // Lay a train of clouds in the direction opposite to the sails.
  for(let j=0;j<17;j++){
    const x=-190+1700*r(),y=20+340*r(),w=100+360*r(),d=5+pow(r(),2)*(day===3?82:50)
    if(abs(x+w*.5-h[7])<175 && y>h[8]-35 && y<h[8]+70)continue
    let a=3+4*r(),b=4+6*r(),phase=r()*tau
    const crest=t=>y-d*pow(max(.001,sin(PI*t)),.74)*(.68+.14*sin(a*t*PI)+.08*sin(b*t*PI)+.049*sin(37*t+phase)+.02*sin(83*t+phase)+r()*.025)
    const p=[]
    for(let k=0;k<=126;k++)p.push([x+w*k/126,crest(k/126)])
    g.save()
    g.globalAlpha=day===3?.44:.28
    fill(g,p,grad(g,y-d,y,day>2?'#ffc98f':'#fffcef',day===3?'#213144':'#eee1c5'))
    g.clip()
    for(let l=0;l<d*1.4;l++){
      let u=x+r()*w,v=y-pow(r(),1.6)*d
      line(g,u,v,u+r()*w*.62,v-1,day===3?'#26323f99':'#68534e4d',r()*1.2)
    }
    g.restore()
    for(let l=0;l<16;l++){
      let u=x+w*r(),v=y+r()*3
      line(g,u,v,u+r()*w*.55,v-.5,day>3?'#ffb67166':'#f8edce66',r()*.9)
    }
  }
}
function hills(g,r,h,day){
  const horizon=x=>378-30*sin(x*.006+.5)-17*cos(x*.018)+9*sin(.025*x)+6*sin(.052*x)
  for(let i=0;i<5;i++){
    const col=[h[3]+'60',h[3]+'ab',h[3],h[4],h[4]][i]
    const top=i<2 ? x=>horizon(x+125*i)-27+i*23+r()*2 :
      x=>356+i*24+17*cos(x*.006+3*i)+10*cos(x*.015+2*i)-.00012*(x-750)**2+4*r()
    let a=trace(g,top,-10,W+15,2)
    if(i>1)for(let [x,y] of a){
      if(r()>.26)line(g,x,y+3,x+r()*2,y-2-r()*(i===4?18:7),col,r()*4)
    }
    fill(g,[...a,[W+14,625],[-14,625]],col)
    for(let k=0;k<1200;k++){
      let [x,y]=a[~~(r()*a.length)]
      y+=35*r()
      line(g,x,y,x+10+r()*38,y+(i>2?-4:0),r()<.56?'#f7e2a92f':'#2027381d',.4+r())
    }
    if(i===3){
      for(let j=0;j<330;j++){
        let x=r()*W,y=top(x)+3+r()*42
        oval(g,x,y,r()*4,r()*10,ink+'50')
      }
    }
  }
}
function cottage(g,x,y,w,h,c,spire=false){
  const b=y-h
  box(g,x-w/2,b,w,h,c);box(g,x-w/2,b,w*.65,h,'#ffdd9c9b')
  fill(g,[[x-w*.63,b+1],[x-w*.26,b-w*.4],[x+w*.32,b-w*.4],[x+w*.61,b+1]],'#763f30')
  fill(g,[[x-w*.63,b+1],[x-w*.26,b-w*.4],[x-w*.05,b+1]],c)
  line(g,x-w*.26,b-w*.4,x+w*.31,b-w*.4,gold,1)
  for(let j=0;j<4;j++)box(g,x+w*(j/4-.41),b+2,w*.08,h*.38,ink)
  if(!spire)return
  box(g,x-6,b-33,13,39,c);box(g,x-6,b-33,4,39,'#ffc88585')
  for(let j=-1;j<2;j++){
    let u=x+j*3.2
    oval(g,u,b-26,.9,2.2,night);box(g,u-.9,b-26,1.8,6,night)
  }
  fill(g,[[x-10,b-32],[x-5,b-39],[x-3,b-49],[x,b-77],[x+3,b-49],[x+5,b-39],[x+9,b-32]],night)
  line(g,x-6,b-37,x,b-74,gold,1)
  line(g,x,b-88,x,b-67,ink,1);line(g,x-4,b-83,x+4,b-83,ink)
  oval(g,x,b-9,3.6,3.6,gold);oval(g,x,b-9,2.8,2.8,c)
}
// A stream is visible in three places, at three different depths.
function water(g,r,h,day){
  for(let [x,y,rx,ry,skew] of [[794,428,143,4,-12],[823,441,229,11,5],[613,470,318,24,-4]]){
    g.save();g.translate(x,y);g.transform(1,0,skew*ry/100,1,0,0)
    oval(g,0,0,rx,ry,grad(g,-ry,ry,h[3],day>3?'#dfa46f':'#d7cfb0',h[3]))
    g.clip()
    for(let j=0;j<780;j++){
      let u=(2*r()-1)*rx,v=(2*r()-1)*ry
      line(g,u,v,u+2+r()*39,v,r()<.65?'#ffdf9977':'#2d394368',r()*1.4)
    }
    g.restore()
  }
}
function crown(g,x,y,k,r,dark,lit){
  // Leaves are cut in small groups along the tops of the branches.
  for(let i=0;i<7;i++){
    let a=tau*r(),d=r()*k,u=x+cos(a)*d,v=y+sin(a)*d*.72
    oval(g,u,v,k*.49,k*.37,dark,a)
    for(let j=0;j<6;j++){
      const t=r()*tau,dx=cos(t)*k*.56,dy=sin(t)*k*.42
      oval(g,u+dx,v+dy,k*(.059+r()*.13),k*.054,(dy<0&&r()<.52)?lit:dark,t-.5)
    }
  }
}
function elm(g,x,y,h,seed,dark,lit,lean){
  const r=range(seed),p=[]
  function branch(x,y,d,a,b,k){
    let c=a+.26*(r()-.5),u=x+sin(c)*d,v=y-cos(c)*d,m=(x+u)/2+(r()-.5)*b*1.5,n=(y+v)/2
    fill(g,[[x-b,y],[m-b*.9,n],[u-b*.57,v],[u+b*.58,v],[m+b*.8,n],[x+b,y]],dark)
    line(g,x-b*.8,y,m-b*.7,n,lit,max(.45,b*.16));line(g,m-b*.7,n,u-b*.4,v,lit,max(.41,b*.12))
    if(k===0){p.push([u,v]);return}
    branch(u,v,d*(.7+r()*.23),c+r()*.52-.31,b*.71,k-1)
    branch(u,v,d*(.47+r()*.34),c+(r()>.5?1:-1)*(.31+r()*.65),b*.48,k-1)
    if(k>2&&r()>.3)branch(m,n,d*.73,c-.82,b*.52,k-1)
  }
  branch(x,y,h*.28,lean,h*.039,h>150?5:3)
  for(let [u,v] of p)crown(g,u,v,h*(.064+r()*.067),r,dark,lit)
}
function pasture(g,r,h,day){
  const ridge=x=>477+22*sin(.008*x+1.6)+19*cos(.004*x)
  for(let j=0;j<3;j++){
    let edge=x=>ridge(x)+j*34+21*cos(.008*x+3*j)+2*r()
    const p=trace(g,edge,-2,W+5)
    fill(g,[...p,[W+4,765],[-2,765]],grad(g,443,650,j===1?h[5]:h[4],h[6]))
    for(let k=0;k<2100;k++){
      let x=r()*W,y=edge(x)+pow(r(),1.4)*70,w=r()*36
      line(g,x,y,x+w,y+edge(x+w)-edge(x),r()<.67?'#ffe19857':'#25372e52',r()*1.05)
    }
    if(j===0)for(let x=32;x<1250;x+=10+r()*84){
      if(x<546||x>918)crown(g,x,edge(x),5+r()*16,r,'#435138','#888449')
    }
  }
  const brink=x=>562+52*sin(x*.0062-2.1)+8*cos(.018*x)
  for(let x=0;x<W;x+=2+r()*12){
    if(x>605&&x<760||x<452)crown(g,x,brink(x),8+r()*21,r,'#344128','#8c8742')
  }
  fill(g,[...trace(g,brink,-4,W+10),[W+10,H],[-4,H]],grad(g,508,764,h[5],h[6],night))
  // A pair of cart ruts winding out from the foot of the mill.
  const road=t=>[433+325*t+120*sin(t*8.9),510+249*t]
  const left=[],right=[]
  for(let j=0;j<=110;j++){
    const t=j/110,[x,y]=road(t),d=10+108*t*t
    left.push([x-d+r()*3,y]);right.push([x+d+r()*3,y])
  }
  fill(g,[...left,...right.reverse()],grad(g,510,766,h[4],'#96704b','#4a3e2d'))
  for(let j=0;j<3600;j++){
    let t=r(),[x,y]=road(t),w=10+108*t*t,u=x+(r()*2-1)*w
    line(g,u,y,u+2+r()*w*.41,y-.5,r()<.47?'#ffd28f67':'#362d193a',r()*1.5)
  }
  for(let i=0;i<6400;i++){
    let x=r()*W,y=brink(x)+r()*215,u=(y-510)/249
    if(y<510 || abs(x-road(u)[0])<6+u*u*108)continue
    let d=2+(y-500)*.071*r()
    line(g,x,y,x-d*(.49+r()),y-d*.69,r()<.54?'#ffdc8861':'#14272b65',r()*1.1)
    if(r()<.06)oval(g,x-d,y-d*.7,1.7,.96,r()>.42?gold:'#db7c36')
  }
}


const MX=391, MY=362
function mill(g,r,day){
  g.save();g.translate(MX,MY)
  fill(g,[[-45,145],[-184-day*42,162],[-117-day*31,175],[47,150]],'#20232385')
  // The sloped tower, light striking from the right.
  fill(g,[[-51,154],[-33,5],[36,5],[52,154]],'#433530')
  fill(g,[[-14,154],[2,6],[36,5],[52,154]],grad(g,8,154,'#af8660','#f2c486','#bc9263'))
  fill(g,[[-15,154],[-27,154],[-9,5],[7,6]],'#8a6650')
  fill(g,[[-47,13],[-34,-6],[-18,-18],[12,-24],[28,-15],[45,13]],night)
  fill(g,[[12,-24],[28,-15],[45,13],[20,12]],'#6a4841')
  line(g,13,-24,28,-16,gold,1.6)
  for(let k=0;k<840;k++){
    let y=15+r()*139,d=31+.117*y,x=r()*(2*d-8)-d
    line(g,x,y,x+r()*8,y+.5,r()<.4?'#ffcc8655':'#281f2144',r())
  }
  for(let y of [34,75,118]){
    box(g,12,y,9,14,ink);line(g,12,y+14,22,y+14,gold,1.3)
    box(g,-29,y,6,12,night)
  }
  oval(g,-2,135,10,12,night);box(g,-12,135,20,20,night)
  for(let i=-9;i<8;i+=3)line(g,i,132,i,152,'#b4865359')
  for(let x=-63;x<68;x+=13){
    line(g,x,96,x,116,night,2)
    line(g,x,114,x*.68,135,night,2)
  }
  line(g,-66,96,67,96,night,2.6);line(g,-67,114,69,114,night,4)
  line(g,-67,112,69,112,'#ecba73',1)
  g.restore()
}
function sails(g,a,rise,day){
  g.save();g.translate(MX,MY);g.rotate(a)
  for(let i=0;i<4;i++){
    // Shadow and sewn upper edge change with the angle to the light.
    let lit=.45+.38*sin(a+i*PI/2)
    fill(g,[[0,-23],[19,-36],[24,-122],[0,-124]],'#755844')
    g.save();g.globalAlpha=.44+lit*.5+rise*.06
    fill(g,[[3,-28],[17,-37],[23,-121],[3,-123]],day>2?'#ffda98':bone)
    g.restore()
    line(g,1,-25,23,-121,'#694a37',1)
    for(let j=35;j<=124;j+=7.5)line(g,-4,-j,18+j*.06,-j+1,'#372921',1)
    line(g,17,-35,24,-122,night,2)
    line(g,0,0,0,-127,night,5);line(g,2,-11,2,-127,'#a67b47',1.5)
    g.rotate(PI*.5)
  }
  oval(g,0,0,9,9,night);oval(g,0,0,6,6,'#997057');oval(g,0,0,3,3,ink)
  g.restore()
}
function country(g,day,f,h){
  const r=range(9234)
  box(g,0,0,W,H,grad(g,0,405,h[0],h[1],h[2]))
  for(let i=0;i<1800;i++){
    let x=r()*W,y=r()*395
    line(g,x,y,x+5+r()*97,y+.25,r()>.6?'#22394815':'#ffeecc2a',r()*.8)
  }
  const sx=h[7]+(f?-25:23),sy=h[8]+(f?9:-4)
  glow(g,sx,sy,360,'#ffd98599');glow(g,sx,sy,135,'#ffe496ce')
  oval(g,sx,sy,19+day*1.2,19+day*1.2,'#fff5d6')
  clouds(g,r,h,day,f)
  hills(g,r,h,day)
  for(let i=0;i<42;i++){
    let x=458+r()*328,y=430+r()*7
    cottage(g,x,y,7+r()*16,4+r()*13,'#5c5250')
  }
  cottage(g,693,434,53,21,'#634f43',true)
  water(g,r,h,day)
  for(let j=0;j<12;j++){
    let x=903+r()*209,y=447+r()*10
    cottage(g,x,y,14+r()*27,8+r()*20,'#685040')
    if(r()>.51)elm(g,x+17,y,29+r()*51,j+16,'#41483a','#af934d',.05)
  }
  if(day===3){
    g.save();g.globalAlpha=.14
    for(let i=0;i<300;i++){
      let x=417+r()*315,y=260+r()*110
      line(g,x,y,x-20,y+70,'#f5d4be',.5+r()*.9)
    }
    g.restore()
  }
  glow(g,sx,sy,230,day>2?'#ffb355ab':'#fff9bf61')
  pasture(g,r,h,day)
  for(let j=0;j<12;j++){
    let x=125+r()*155,y=535+r()*18
    elm(g,x,y,58+r()*105,j+3,'#34432b','#a09550',-.12)
  }
  mill(g,r,day)
  for(let j=0;j<17;j++)crown(g,326+r()*90,516+r()*11,9+r()*7,r,'#37472c','#8d9046')
  for(let k=0;k<3;k++){
    const x=1020+k*36
    oval(g,x,466-k*18,8+r()*6,59+k*21,'#36412b')
    for(let i=0;i<48;i++)crown(g,x+4*sin(i),410+116*r()-k*28,4+r()*7,r,'#2b3728','#938048')
  }
  for(let i=0;i<2;i++){
    const x=202-i*91,y=681+i*29
    elm(g,x,y,279+i*70,231+i,'#172b22','#6b703f',-.08)
  }
  fill(g,[[1228,678],[728-32*day,743],[423,759],[1203,637]],'#151d1e77')
  elm(g,1229,684,426,984,'#192823','#777544',-.23)
  elm(g,1285,678,394,94,'#152321','#76703c',.22)
  // A broken fence and a field of long grass.
  for(let j=0;j<8;j++){
    let x=212+j*32,y=656+sin(x*.011)*29,z=y-26
    if(j<7)line(g,x-3,z,x+39,630+sin((x+38)*.011)*29,night,4)
    line(g,x,y,x-5,z-r()*17,ink,7);line(g,x+2,y,x-3,z-8,'#a4824d',1)
  }
  for(let i=0;i<1900;i++){
    let x=r()*W,y=750-r()*59,u=x-r()*17,v=y-r()*62
    if(x>480&&x<810)continue
    line(g,x,y,u,v,r()<.7?night:'#584a2f',1.1)
    if(r()<.2)oval(g,u,v,1.1,4,day>2?'#c3843b':'#b79e56',-.45)
  }
  if(day>2)box(g,0,0,W,H,grad(g,235,742,'#52254100','#67342710','#1e0f2780'))
}
function oak(g,r){
  const wood='#291c18',side='#392821',high='#ae7142'
  for(let i=0;i<2;i++){
    g.save()
    if(i){g.translate(W,0);g.scale(-1,1)}
    const w=i?125:172
    box(g,0,0,44,775,'#120f11');box(g,26,0,25,766,wood)
    // The open casements, with drawn lead and hand-blown diamond panes.
    fill(g,[[39,0],[w,0],[w,710],[39,748]],'#6ba2b634')
    g.save();g.clip()
    for(let y=-131;y<891;y+=103){
      for(let x=13;x<w+40;x+=57){
        const t=y+x*.1
        const p=[[x,t-51.5],[x+28.5,t],[x,t+51.5],[x-28.5,t]]
        path(g,p);g.fillStyle=['#a8d2c53b','#e5cc8432','#8e9d7531','#3d4b5135'][~~(r()*4)]
        g.fill();g.lineWidth=2.2;g.strokeStyle=night;g.stroke()
        line(g,x-26,t,x+1,t-49,'#ffebafaf',.85)
      }
    }
    g.restore()
    for(let [x,l] of [[35,14],[w-9,21]]){
      box(g,x,0,l,765,wood)
      for(let k=0;k<32;k++){
        let u=x+r()*l,y=r()*766
        line(g,u,y,u+.6,y+r()*295,r()<.43?'#945e36a0':'#0f0e15a6',r()*1.3)
      }
      line(g,x+l,0,x+l,748,i?high:gold,1.6)
      line(g,x+3,0,x+3,748,high,1)
      box(g,x-2,119,l+5,13,night);box(g,x-2,122,l+5,1,high)
      box(g,x-2,601,l+5,14,night);box(g,x-2,603,l+5,1,high)
    }
    // Hammered thumb catch, its loop and the two brass rivets.
    const d=428+i*71
    fill(g,[[w,d-44],[w+12,d-22],[w+9,d+33],[w+2,d+45],[w-6,d+26],[w-6,d-26]],night)
    for(let j of [-1,1]){
      oval(g,w+1,d+j*26,3.4,3.4,'#9c6439');oval(g,w+2,d+j*26-1,1.5,1.5,gold)
    }
    line(g,w+4,d,w+35,d+5,night,8);line(g,w+5,d-3,w+33,d+2,'#cd9359',1.2)
    oval(g,w+38,d+5,7,8,wood);oval(g,w+40,d+3,4,5,'#ae7040')
    oval(g,w+42,d,1.4,2,gold)
    for(let k=0;k<2;k++){
      const y=k?707:0
      fill(g,[[39,y+43],[w+11,y],[w+11,y+14],[39,y+61]],side)
      line(g,39,y+43,w+11,y,high,1.5)
    }
    g.restore()
  }
  box(g,0,740,W,70,grad(g,740,810,'#251c19','#684731','#4c3024','#241a16'))
  for(let i=0;i<850;i++){
    let x=r()*W,y=741+69*r()
    line(g,x,y,x+max(10,184*r()),y+1.7*r(),r()<.6?'#f6a85a40':'#120f1380',.3+r())
  }
  fill(g,[[372,741],[1263,741],[1124,810],[126,810]],'#ffce7b3d')
  line(g,0,740,W,740,'#ffda8b',2)
  line(g,0,744,W,744,'#120e11',4)
}
// The quiet still life on the ledge. One pear, one cut branch.
function pear(g,x,y,size,a,c,r){
  g.save();g.translate(x,y)
  oval(g,-35,0,size*1.82,size*.22,'#1f1213aa');g.scale(size/40,size/40);g.rotate(a)
  const k=g.createRadialGradient(14,-45,3,9,-55,61)
  k.addColorStop(0,'#fae199');k.addColorStop(.31,c);k.addColorStop(.71,'#905021');k.addColorStop(1,'#341819')
  g.beginPath();g.moveTo(-3,0);g.bezierCurveTo(-48,-1,-39,-35,-23,-49)
  g.bezierCurveTo(-16,-55,-18,-83,-4,-84);g.bezierCurveTo(14,-89,11,-64,23,-51)
  g.bezierCurveTo(52,-21,33,4,-3,0)
  g.fillStyle=k;g.fill()
  for(let i=0;i<110;i++){
    const x=r()*46-23,y=r()*41-48
    oval(g,x,y,.31+r()*.6,.66,r()>.27?'#44202491':'#ffe49799')
  }
  line(g,-3,-82,3,-96,woodbrown,3);line(g,3,-96,9,-101,woodbrown,2)
  fill(g,[[3,-97],[28,-103],[64,-96],[37,-86],[17,-88]],'#28382a')
  line(g,3,-97,58,-96,'#8b8943',1)
  g.restore()
}
const woodbrown='#3e291e'
function frame(g,day,f){
  const r=range(636)
  oak(g,r)
  pear(g,209,770,44,-.24,'#d59837',r)
  pear(g,288,775,37,.41,day===3?'#b08433':'#cb9d45',r)
  const vign=g.createRadialGradient(703,395,362,703,395,799)
  vign.addColorStop(0,'#110a1100');vign.addColorStop(1,'#110a117d')
  box(g,0,0,W,H,vign)
}


function walker(g,x,y,size,a,c,staff){
  g.save();g.translate(x,y);g.scale(size,size)
  oval(g,-40,1,51,3,'#17191e6a',-.09)
  for(let j of [-1,1]){
    let t=5*j*sin(a)
    line(g,j*3,-17,t,0,night,3)
    line(g,t,0,t-4,0,night,2)
  }
  fill(g,[[-5,-39],[-9,-26],[-8,-14],[8,-14],[5,-38]],c)
  line(g,5,-37,7,-15,gold,.9)
  fill(g,[[-7,-34],[-10,-12],[-2,-14],[-1,-36]],'#231e1ddf')
  fill(g,[[1,-37],[3,-27],[10,-15],[6,-14]],'#f4b26489')
  line(g,-7,-25,5,-24,night,1.75)
  line(g,3,-33,3,-25,'#f4b26498',.78)
  line(g,-5,-37,-14,-30,night,3)
  line(g,-5,-38,-11,-33,'#d99150',1)
  line(g,-12,-30,-14,-29,'#a87141',1.66)
  fill(g,[[-7,-37],[4,-37],[3,-40],[-6,-39]],'#d5b977')
  oval(g,-3,-43,4.5,6,'#462b1e')
  fill(g,[[-8,-45],[-9,-42],[-7,-42],[-7,-40],[-5,-40],[-4,-44]],'#dca065')
  oval(g,-3,-46,6,3.5,ink)
  line(g,-6,-46,2,-46,'#9c6732',.85)
  oval(g,-3,-45,10,1.7,night,-.12)
  if(staff){
    line(g,-17,1,-12,-53,night,1.4)
    line(g,-13,-53,-16,-51,night,2)
  }
  g.restore()
}
function sheep(g,x,y,s,a){
  g.save();g.translate(x,y);g.scale(s,s)
  oval(g,-21,1,29,1.8,'#20171991',-.1)
  for(let j=-1;j<=1;j+=2)line(g,j*5,-8,j*6,0,night,1.7)
  oval(g,0,-11,10,6.4,'#a89065')
  for(let j=0;j<5;j++)oval(g,-7+j*3.6,-13-sin(j*.7)*1.5,3.3,2.9,bone)
  oval(g,-10,-9+3*sin(a),3.4,4.5,night,.53)
  oval(g,-13,-11.5+3*sin(a),2,.7,ink,.3)
  oval(g,9,-11,1.4,3.4,gold,-.64)
  g.restore()
}
function bird(g,x,y,d,a,b){
  g.save();g.translate(x,y);g.scale(d,d);g.rotate(b)
  const k=8*sin(a)-3
  for(let j of [-1,1])fill(g,[[0,1],[j*5,k*.58-2],[j*13,k],[j*6,k*.55+.6],[0,3]],night)
  line(g,0,-1,3,5,night,1.2);g.restore()
}
function fritillary(g,r,s,mx,my){
  // The turn is answered on the sill. The insect finds the same leaf
  // again in the crab canon, exactly where it left it.
  const flight=smooth((r-.06)/.88)
  const x=330-mx*13+118*flight+93*sin(flight*PI)+22*sin(2*PI*flight)+8*flight*sin(s*.69)
  const y=682-my*8-124*flight-94*sin(PI*flight)-19*sin(4*PI*flight)+4*flight*cos(s*1.07)
  g.save();g.translate(x,y);g.rotate(flight?-.62:-.21)
  const beat=.52+.42*sin(s*13)
  for(let k of [-1,1]){
    g.save();g.scale(k*beat,1)
    oval(g,10,-9,8,13,night,.89);oval(g,9,-8,6,9,'#df852d',.89)
    oval(g,8,0,7,5,'#54251a',-.43);oval(g,8,0,5,3,'#c8782b',-.43)
    for(let j=0;j<3;j++)oval(g,14+j,-16+j*2,1,1,bone)
    oval(g,7,-8,2,1,night,.65)
    line(g,0,-6,4,-14,ink,.8)
    g.restore()
  }
  oval(g,0,-1,1.75,6,night);g.restore()
}
function plate(scale,fn){
  const c=document.createElement('canvas');c.width=W*scale;c.height=H*scale
  const g=c.getContext('2d');g.scale(c.width/W,c.height/H);fn(g);return c
}
window.Afternoon=function(canvas,piece){
  const code=piece.code,day=parseInt(code,10)-13,f=code.endsWith('f'),h=hours[day]
  const g=canvas.getContext('2d'),notes=piece.notes
  let landscape,ledge,selected=-1,mx=0,my=0
  function point(e){
    const b=canvas.getBoundingClientRect()
    if(b.width&&b.height){mx=2*(e.clientX-b.left)/b.width-1;my=2*(e.clientY-b.top)/b.height-1}
  }
  function reset(){mx=my=0}
  canvas.addEventListener?.('pointermove',point)
  canvas.addEventListener?.('pointerleave',reset)
  function draw(bar,t,playing){
    if(!landscape||canvas.width>landscape.width*1.55&&landscape.width<W*1.25){
      let scale=max(.55,min(1.25,canvas.width/W))
      landscape=plate(scale,g=>country(g,day,f,h))
      ledge=plate(scale,g=>frame(g,day,f))
    }
    let q=max(0,(bar-1)*piece.meter),p=sat(q/piece.end)
    // With the manuals and pedals absent, even the mill is becalmed.
    const wind=day===3&&f?q-max(0,min(2,q-154)):q
    const where=day===1&&!f ? min(q,68-q):wind
    let lo=0,hi=notes.length
    while(lo<hi){let k=(lo+hi)>>1;if(notes[k][0]<=t)lo=k+1;else hi=k}
    let sound=0
    for(let j=lo-1;j>=0&&notes[j][0]>=t-1.2;j--){
      let n=notes[j]
      if(selected<0||selected===n[5])sound=max(sound,sat(n[3]/69)*(1-(t-n[0])/1.2)**2)
    }
    g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0)
    // Different positions at the window. The glass does not move as
    // the closer studies disclose the church, the stream, or the flock.
    const [zoom,u,v]=[
      [1,0,0],[1.19,417,380],[1.08,717,355],[1.23,472,317],
      [1.32,792,536],[1.17,762,561],[1.35,385,291],[1.08,510,299],
      [1.69,1020,565],[1.37,827,522],[1.32,711,287],[1.04,837,320]
    ][day*2+Number(f)]
    g.save();g.translate(u*(1-zoom)-mx*3,v*(1-zoom)-my*2);g.scale(zoom,zoom)
    g.drawImage(landscape,-3,-2,W+6,H+4)
    if(day===5&&f){
      const dawn=smooth((q-268)/6)
      g.save();g.globalAlpha=dawn;glow(g,800,344,461,'#ffbd747d')
      glow(g,791,371,159,'#fff3ac8f');g.restore()
    }
    sails(g,-.28+(f?.34:0)+(.087+day*.002)*where,sound,day)
    // The stream only catches light in the strips below the village.
    for(let j=0;j<35;j++){
      let x=570+(j*139%339),y=439+5*sin(j*7.2)
      const k=sin(.92*t+j*5.37)
      if(k>0)line(g,x,y,x+k*(5+17*sound),y,'#fff6d37a',.9)
    }
    const cast=day===1&&!f?where/piece.end*2:p
    for(let j=0;j<(f?piece.voices.length:2);j++){
      const phi=day===1&&!f ? 3.3*cast : (t-j*(day===0?2.2:1.5))*.083
      let x=720+194*sin(phi-.74)+j*24,y=168+67*cos(1.64*phi)+j*10+max(0,(zoom-1.3)*570)
      if(day===1&&!f&&j){x=1440-x;y=380-y}
      bird(g,x,y,(j===selected?.91:.68)+.1*sin(j),phi*57+j,cos(phi)*.23)
    }
    const flock=day===2?13:6
    for(let j=0;j<flock;j++){
      const [sx,sy]=[[801,572],[862,579],[920,557],[890,592],[832,558],[950,546],[814,601],[854,554],[887,568],[839,594],[937,565],[874,606],[837,616]][j]
      const x=sx+sin(.1*t+j)*3,y=sy
      sheep(g,x,y,.6+.24*(j%3),t*.59+j*1.7)
    }
    const steps=day===4&&f?smooth((q-198)/18):.8
    if(day===4){
      for(let i=0;i<(f?4:1);i++)walker(g,743+23*i+101*steps,636+i*4,.58+.04*i,steps*48+i,'#933c23',false)
    }
    walker(g,959,656,day===4?1.45:1.2+day*.07,0,day===3?'#304453':'#763220',true)
    if(day===2)walker(g,921,654,1.02,0,'#465472',true)
    if(day===5){
      for(let j=0;j<12;j++){
        const u=519+j*15,y=424+3*sin(j*4)
        if(p>j/15)oval(g,u,y,1.4,2,gold)
      }
    }
    g.restore()
    // The observer can lean against the glass to move the near frame.
    g.drawImage(ledge,-18-mx*13,-9-my*8,W+36,H+18)
    if(day<=1)fritillary(g,day===1&&!f?where/34:sat((q-piece.cue+1.5)/16),where,mx,my)
    g.restore()
  }
  function destroy(){
    for(let c of [landscape,ledge])if(c){c.width=1;c.height=1}
    landscape=ledge=null
    canvas.removeEventListener?.('pointermove',point)
    canvas.removeEventListener?.('pointerleave',reset)
  }
  return {draw,reset,destroy,focus(i){selected=i==null?-1:i}}
}
})()
