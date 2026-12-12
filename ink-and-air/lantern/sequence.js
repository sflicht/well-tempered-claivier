// One last crossing. While the strings of the keyboard decay, the moth
// flies from the rim of the dial to the centre of the glass.
window.paint=((dial,rose)=>{
  const {max,min,cos,sin,PI}=Math;
  const smooth=x=>{x=max(0,min(1,x));return x*x*(3-2*x)};
  function film(c,t,p){
    const d=p.main.seconds-t;
    if(d>3.52)return dial(c,t,p.main);
    if(d<=0)return rose(c,-d,p.encore);
    const u=1-d/3.52, x=smooth(u/.89), turn=smooth((u-.25)/.62), dwell=smooth((u-.53)/.46);
    c.save();
    c.translate(862+65*dwell,354+6*dwell);c.scale(1+.22*dwell,1+.22*dwell);c.translate(-862,-354);
    dial(c,t,p.main,'bare');
    c.restore();
    if(dwell>0){c.save();c.globalAlpha=dwell;rose(c,0,p.encore,'bare');c.restore()}
    c.save();
    const a=621+x*306, b=355+x*5-82*sin(x*PI), w=.2725+.086*sin(x*PI)-.02218*x;
    c.translate(a,b);
    const g=c.createRadialGradient(0,0,1,0,0,324);
    g.addColorStop(0,'#fefdcf');g.addColorStop(.25,'#ffe9a373');g.addColorStop(1,'#9bf5fd00');
    c.fillStyle=g;c.globalAlpha=.17+.64*sin(dwell*PI);
    c.fillRect(-324,-324,648,648);
    c.globalAlpha=1;c.scale(w,w);c.rotate(PI*.5*(1-turn)-.57*sin(2*x*PI));
    const flap=.079+.011*dwell+.29*(.5-.5*cos(10*PI*u))*sin(PI*u)**2;
    Moth(c,{t:-d,flap,glow:.49+.26*dwell,pulse:.65*dwell});c.restore()
  }
  film.prepare=async Image=>{await Promise.all([dial.prepare(Image),rose.prepare(Image)])};
  return film
})(window.paint,window.rose);
