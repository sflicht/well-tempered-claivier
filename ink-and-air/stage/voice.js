// The portable instrument. A note is rendered only once, at concert pitch, into
// a mono buffer. Independent panning, seating and room buses are applied later.
const Instrument=(()=>{
 const rate=32000, pi=Math.PI, tau=2*pi, wave=new Float32Array(16385);
 for(let i=0;i<wave.length;i++)wave[i]=Math.sin(tau*i/16384);
 function sin(x){const j=x|0,k=j&16383;return wave[k]+(x-j)*(wave[k+1]-wave[k])}
 function ease(x){return x<=0?0:x>=1?1:x*x*(3-2*x)}
 function rng(seed){return ()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed/2147483648}}
 const names=['Stopped pipe','Principal','Regal','Lute','Pizzicato','Flute','Viol','Posthorn','Sine','Carillon','Spiccato','Celesta','Positive','Reed','Trumpet','Hammer','Vowel','Psaltery'];
 const tunings={equal:Array(12).fill(0),mean:[10.265,-13.686,3.422,20.529,-3.422,13.686,-10.265,6.843,-17.108,0,17.108,-6.843],well:[5.865,3.91,1.955,3.91,-1.955,7.82,1.955,3.91,3.91,0,3.91,0]};
 // Harmonic weights, attack, release, vibrato depth, transient strength,
 // breath noise, pitch settling, decay. Stops 9/11/15/17 use individual modes.
 const recipes=[
 [[1,.058,.325,.046,.075,.018,.044,.008,.017],.035,.135,0,.14,.012,-.002,0],
 [[1,.63,.39,.203,.168,.102,.053,.034,.024,.012,.006,.004],.026,.145,0,.21,.01,-.001,0],
 [[.84,.27,.65,.146,.44,.05,.187,.12,.068,.12,.044,.034,.019],.021,.1,.00048,.13,.022,.003,0],
 [[1,.47,.376,.18,.085,.073,.091,.016,.036,.015,.026,.014],.003,.18,0,.93,.005,.009,1.85],
 [[1,.72,.34,.51,.26,.17,.05,.05,.12,.093,.059,.028,.031,.028,.022,.01],.002,.12,0,.81,.002,.005,4.6],
 [[1,.202,.112,.043,.034,.012,.007,.003],.041,.111,.00155,.23,.052,-.008,0],
 [[.77,.57,.49,.225,.318,.157,.16,.11,.104,.077,.068,.07,.051,.046,.038,.025,.016,.028,.013,.017],.052,.169,.0026,.57,.046,-.007,0],
 [[1,.834,.43,.31,.192,.106,.071,.045,.03,.018,.012,.006],.038,.159,.00054,.46,.017,-.014,0],
 [[1],.085,.72,0,0,0,0,0],null,
 [[.77,.57,.49,.225,.318,.16,.135,.11,.104,.077,.068,.07,.051,.046,.038,.025,.016,.028,.013,.017],.016,.088,.00144,.62,.048,-.006,.95],null,
 [[.76,.59,.128,.29,.078,.074,.026,.093,.026,.025,.009,.011],.014,.09,0,.37,.017,-.002,0],
 [[.99,.68,.71,.34,.194,.178,.243,.114,.064,.021,.028,.021,.018,.014,.01],.021,.093,.0014,.38,.031,-.004,0],
 null,null,
 [[1,.82,.74,.64,.55,.48,.43,.4,.37,.33,.28,.26,.24,.22,.2,.18,.16,.14,.13,.12,.11,.1,.09,.08,.07,.06,.05,.04],.071,.29,.0028,.12,.035,-.012,0],null];
 // Monophonic counterpart of the hybrid piano, evaluated once per note.
 // Approximate partial levels in dB at ten registers. The live version
 // models the impact too, so it can play without any bank or network.
 const scalePiano=[
   [24,-8,0,-3,-9,-7,-8,-14,-27,-14,-16,-10,-15,-17,-19,-27,-36,-32,-35,-26,-23,-23,-24,-26,-23],
   [36,-4,0,-2,-8,-6,-7,-14,-27,-12,-16,-11,-16,-17,-20,-24,-36,-32,-26,-25,-30,-28,-25,-27,-31],
   [48,0,-2,-3,-6,-11,-9,-7,-24,-24,-13,-15,-21,-20,-22,-28,-33,-33,-30,-32,-37,-30,-32,-34,-37],
   [55,0,-5,-8,-11,-7,-20,-13,-26,-23,-15,-25,-22,-27,-28,-29,-35,-43,-44,-37,-37,-36,-39,-41,-45],
   [61,-1,0,-7,-9,-9,-13,-15,-26,-25,-22,-27,-27,-29,-33,-39,-43,-46,-43,-40,-38,-39,-41,-44,-47],
   [68,0,-10,-8,-13,-15,-15,-31,-31,-39,-35,-35,-36,-40],
   [76,0,-5,-9,-16,-18,-24,-30,-39,-44,-46],
   [86,0,-15,-21,-26,-32,-37,-42],
   [96,0,-22,-29,-37,-46],
   [108,0,-30,-47]
 ];
 function livePiano(f,amp,d,u,rnd){
   const key=69+12*Math.log2(f/440), reg=Math.round(key);
   const wood=rng((reg+1)*59311+157),unit=x=>Math.max(0,Math.min(1,x));
   const bass=unit((55-key)/31),top=unit((key-75)/22);
   const release=reg>=88?.28:(.039+.019*bass+.022*top)*(1+.073*rnd());
   const samples=Math.ceil(Math.min(16,d+7*release)*rate);
   const out=new Float32Array(samples);
   const gain=amp*1.24*Math.max(.08,u)**.4*(f/325)**.143*(.90+.148*unit((key-53)/18));
   const colour=Math.max(-1.36,Math.min(1.2,(u*70-68)/39+.07*rnd()));
   const stiff=.000072+.000181*2**((key-60)/7.9)+.000041*2**((34-key)/7);
   let bank=1;
   while(bank<scalePiano.length-1 && scalePiano[bank][0]<key)bank++;
   const a=scalePiano[bank-1],b=scalePiano[bank],frac=unit((key-a[0])/(b[0]-a[0]));
   const weights=new Float64Array(a.length);
   let norm=0;
   for(let h=1;h<a.length;h++){
     if(h*f>10300)break;
     const db=a[h]+((b[h]??-48)-a[h])*frac-4*unit((h-1)*f/5500);
     const w=10**((db+wood()*1.8)/20)*Math.exp(colour*(.23*Math.log(h)+.39*unit((h-1)*f/2600)));
     weights[h]=w;norm+=w*w;
   }
   const scale=gain*Math.sqrt(2/Math.max(1e-10,norm));
   // A second-order real resonator is enough for each decaying mode.
   function ring(freq,phase,weight,decay){
     // The release damper adds to the loss after key-up. Skip any
     // continuation more than 64 dB below this strike, and ease the cut.
     const quiet=7.4+Math.log(weight);
     let seconds=quiet/decay;
     if(seconds>d)seconds=d+(quiet-d*decay)/(decay+1/release);
     const stop=Math.min(samples,Math.ceil(seconds*rate));
     if(stop<=0)return;
     const step=2*Math.PI*freq/rate, r=Math.exp(-decay/rate), A=2*r*Math.cos(step), B=r*r;
     let x=weight*scale*Math.cos(phase), y=weight*scale*Math.cos(phase-step)/r;
     let j=0;
     for(;j<stop-33;j+=2){
       out[j]+=x;y=A*x-B*y;
       out[j+1]+=y;x=A*y-B*x;
     }
     for(;j<stop;j++){out[j]+=x*(stop-j)/32;let z=A*x-B*y;y=x;x=z}
   }
   for(let h=1;h<weights.length && weights[h];h++){
     const freq=f*h*Math.sqrt((1+stiff*h*h)/(1+stiff));
     const phase=1.52*wood()+h*.945+.10*rnd();
     const decay=(.54+.38*(f/240)**.75+.27*(freq/530)**1.39+.071*(h-1))*(1+.21*wood());
     const split=(.16+.12*wood())*(freq/200)**.75*(key<34?.19:1);
     if(h<=5 && weights[h]>.067){
       let fast=.72+.092*wood()+.058*colour;
       ring(freq-.33*split,phase+.16*split,weights[h]*fast,1.82*decay);
       ring(freq+.67*split,phase-.31*split,weights[h]*(1-fast),.64*decay)
     }else ring(freq,phase,weights[h],1.28*decay)
   }
   // A short, low impact and the much shorter hard edge of the felt.
   let force=0,woodBody=0,thud=0;
   let knock=.93*(1+.12*rnd())*Math.exp(.2*colour);
   let tap=.185*(1+.2*rnd())*Math.exp(.64*colour);
   const knockLoss=Math.exp(-1/(rate*(.021+.005*bass))),tapLoss=Math.exp(-1/(rate*(.009+.003*bass)));
   const cutoff=.37+.12*colour;
   const gate=Math.min(samples,Math.ceil(d*rate));
   const rise=rate*(.0058+.011*bass-.0017*colour-.0014*top+.00085*rnd());
   for(let j=0;j<Math.min(samples,rate*.098);j++){
     force+=cutoff*(rnd()-force);woodBody+=.12*(force-woodBody);thud+=.043*(woodBody-thud);
     let t=unit(j/rise);
     out[j]=out[j]*t*t*(3-2*t)+gain*unit(j/47)*(tap*(force-woodBody)+knock*(thud-.25*woodBody));
     tap*=tapLoss;knock*=knockLoss
   }
   const damper=Math.exp(-1/(rate*release));
   let end=1;
   for(let j=gate;j<samples;j++){out[j]*=end;end*=damper}
   for(let j=1;j<=Math.min(160,samples);j++)out[samples-j]*=j/160;
   return out
 }

 function mallet(kind,f,amp,d,u,rnd){
   if(kind===15)return livePiano(f,amp,d,u,rnd);
   const bell=kind===9,glass=kind===11,ps=kind===17,piano=kind===15;
   let rel=bell?2.2:glass?.85:ps?1.39:Math.min(.65,.17+f/3700);
   let n=Math.ceil((d+rel)*rate),out=new Float32Array(n);
   let sh=bell?[1,2.003,3.008,4.17,5.43,6.79,.501,2.39,8.92,10.72]:glass?[1,2.003,3.006,4.01,5.016,6.022]:null;
   let w=bell?[1,.52,.288,.13,.085,.054,.25,.128,.075,.06]:glass?[1,.31,.16,.069,.045,.023]:ps?[1,.63,.53,.3,.09,.19,.21,.147,.09,.07,.01,.054,.041,.025]:[1,.56,.34,.19,.08,.035,.019,.037,.041,.032,.024,.018,.01];
   const stiff=.000088+.00019*(170/f)**1.8+.00042*(f/900)**1.7;
   for(let k=0;k<w.length;k++){
      const h=k+1,freq=f*(sh?sh[k]:h*Math.sqrt((1+stiff*h*h)/(1+stiff)));
      if(freq>13200)continue;
      let p=16384*(1+.09*rnd()+.12*k),inc=16384*freq/rate,det=inc*(1+(k%2?1:-1)*(.00048+.00032*rnd()));
      let b=w[k]*amp*(bell?1.13:glass?1.23:piano?1.53:1.22)*Math.pow(Math.min(1.4,u),.19*k)*Math.exp(-((freq/(piano?4800:8900))**2));
      let loss=bell?.42+.4*k:glass?.42+.63*k:ps?.84+.55*k:Math.pow(f/262,.47)*(.91+.65*k);
      let r=Math.exp(-loss/rate),atten=Math.exp(-4.86/(rate*rel)),a=0,dp=0;
      for(let j=0;j<n;j++){
        let y=sin(p+inc*j);
        if((piano||ps)&&k<5)y=.64*y+.36*sin(p+det*j);
        if(j>d*rate&&!bell)b*=atten;
        out[j]+=b*y;b*=r
      }
   }
   let h=0,k=0,bite=amp*(ps?.21:.32),fade=Math.exp(-1/(rate*.0083));
   for(let j=0;j<n;j++){
     if(piano||ps){h+=.33*(rnd()-h);k+=.084*(h-k);out[j]+=bite*(h-k);bite*=fade}
     out[j]*=ease(j/(rate*(glass?.011:.002)))*ease((n-j)/(rate*(bell?rel:.06)))
   }
   return out
 }
 // Clarino, after comedy.h. Air pressure opens the bell and
 // strengthens the high partials before the tongue lets go.
 function clarino(f,d,amp,u,shade,key,on){
    const rand=rng(7719391*(1+key)+1103515245*(1+Math.floor(on*1000)));
    const push=Math.max(.075,Math.min(.98,.53+.26*shade+.35*(u-1)));
    const level=.021*amp*u**1.36*(f/500)**.095;
    const s=new Float32Array(1025),b=new Float32Array(1025);
    for(let k=1;k<=34 && k*f<Math.min(15300,rate*.48);k++){
      const hz=f*k;
      const bell=.38+1.11*Math.exp(-(((hz-2280)/885)**2))+.146*Math.exp(-(((hz-1260)/520)**2));
      const warm=bell*Math.exp(-.31*(k-1)-(hz/3900)**2)*(k===1?1.49:1);
      const full=bell*Math.exp(-.106*(k-1)-(hz/6200)**2)*(k===1?.82:1.28);
      const phase=16384*(2+.04*rand()+.13*k+.055*Math.atan((hz-1140)/760));
      for(let j=0;j<1024;j++){const v=sin(j*16*k+phase);s[j]+=warm*v;b[j]+=(full-warm)*v}
    }
    s[1024]=s[0];b[1024]=b[0];
    const attack=(.030-.017*push)*(1+.18*rand());
    const tail=Math.min(.095,.043+.043*d-.010*push);
    const dip=.012+.017*(1-push)+.003*rand(),vibrato=.0021+.0006*rand(),vr=(4.6+.55*rand())*16384/rate;
    let fade=1,slow=1,lost=1,wind=0,air=0,puff=0,vib=16384*(1+rand()),ph=1024*(1+.3*rand());
    const a=Math.exp(-1/(rate*.012)),g=Math.exp(-1/(rate*.125)),c=Math.exp(-1/(rate*.035));
    const inc=f*1024/rate,n=Math.ceil(rate*(d+tail)),out=new Float32Array(n);
    for(let j=0;j<n;j++){
      const t=j/rate,open=ease(t/attack),close=ease((d+tail-t)/tail);
      const flutter=ease((t-.08)*6)*sin(vib);vib+=vr;
      const noise=rand();wind+=.005*(noise-wind);air+=.48*(noise-air);puff+=.113*(air-puff);
      const drift=-dip*fade+.0021*lost+vibrato*flutter+.0029*wind;
      ph+=inc*(1+drift-.004*(1-close));
      const pressure=push*ease(t/(attack*1.4))*close*(.80+.45*lost+.21*slow+.12*flutter+.49*wind);
      const tongue=(.038+.21*fade)*(air-puff);
      const m=ph|0,i=m&1023,p=ph-m;
      const body=s[i]+(s[i+1]-s[i])*p+pressure*(b[i]+(b[i+1]-b[i])*p);
      out[j]=level*close*(open*body*(.82+.19*slow+.11*lost+.053*flutter+.36*wind)+tongue*ease(t/.003));
      fade*=a;slow*=g;lost*=c;
    }
    return out
 }
 function note(e,speed=1,patch=-1,tuning='written'){
    // e = on, off, pitch, level, voice, quarter, length, theme, cents, stop, gain, position, colour
    let [on,off,key,power,voice,q,len,sub,cents,kind,amp,pan,shade]=e;
    const rnd=rng(378217*(key+1)+7331*(voice+1)+14711*(1+Math.floor(on*100)));
    if(tunings[tuning])cents=tunings[tuning][key%12];
    if(patch>=0&&patch!==kind){kind=patch;shade=-.04}
    const f=440*2**((key-69+cents*.01)/12),u=power/amp/70,d=(off-on)/speed;
    if(kind===14)return clarino(f,d,amp,u*70/73,shade,key,on);
    let vol=.024*amp*u*Math.sqrt(u)*(325/f)**.19;
    if(!recipes[kind])return mallet(kind,f,vol,d,u,rnd);
    let [w,A,R,V,F,N,L,D]=recipes[kind],harmonic=kind===8,choir=kind===16;
    if(harmonic&&shade>1)vol=.029*amp;
    if(kind===3)vol*=1.39;if(kind===4)vol*=1.12;
    if(choir)vol*=1.32;
    A=Math.min(A*(1.03-.19*shade+.093*rnd()),d*.25);R=Math.min(R,.08+.95*d);
    const colour=Math.max(.47,Math.min(1.54,1+.31*shade+.34*(u-1)));
    const t=new Float32Array(1025),b=new Float32Array(1025);
    const tr=[.12,.34,.18,.14,.12,.06,.04,.02,.018];
    for(let k=0;k<Math.max(9,w.length);k++){
      let h=f*(1+k);if(h>13700)break;
      let form=1;
      if(kind===6||kind===10)form=.74+.63*Math.exp(-(((h-515)/154)**2))+.53*Math.exp(-(((h-2020)/640)**2));
      if(choir)form=.14+.91*Math.exp(-(((h-615)/122)**2))+.83*Math.exp(-(((h-1090)/145)**2))+.47*Math.exp(-(((h-2620)/244)**2));
      const g=form*Math.exp(-((h/(4370*colour))**2))*colour**(.22*Math.sqrt(k));
      const base=(w[k]||0)*g,exc=(F*(tr[k]||0)+(k&&!choir?.28*(w[k]||0):0))*g;
      if(!base&&!exc)continue;
      const offset=harmonic?0:16384*(.64+.07*rnd()+.035*k*k+.031*voice);
      for(let j=0;j<1024;j++){let s=sin(j*16*(k+1)+offset);t[j]+=base*s;b[j]+=exc*s}
    }
    t[1024]=t[0];b[1024]=b[0];
    const inc=f*1024/rate,vr=16384/rate*(5.24+.51*rnd()),det=1.0015+.0022*rnd();
    let ph=1024*(1+.2*rnd()),p2=1191,vi=16384*(1+rnd()),h=0,l=0;
    let fast=1,slip=1,loss=1,bite=1,drift=1;
    const a=Math.exp(-1/(rate*(harmonic?.9:D?.108:.17))),r=Math.exp(-D/rate*(f/300)**.33),s=Math.exp(-1/(rate*.014)),z=Math.exp(-1/(rate*.036)),slow=Math.exp(-1/(rate*3.05));
    let blend=choir?.32:[6,10].includes(kind)?.18:D?.077:0;
    const n=Math.ceil((d+R)*rate),out=new Float32Array(n);
    for(let j=0;j<n;j++){
      const x=j/rate,st=on+x*speed;
      let env=ease(x/A)*ease((d+R-x)/R);
      const vib=V*sin(vi)*ease((x-.075)*3.25);vi+=vr;
      ph+=inc*(1+vib+L*slip);
      let u=ph|0,i=u&1023,f1=ph-u;
      let y=t[i]+(t[i+1]-t[i])*f1+fast*(b[i]+(b[i+1]-b[i])*f1);
      if(blend){p2+=inc*(det+.84*vib+L*slip);let r=p2|0,k=r&1023;y=(1-blend)*y+blend*(t[k]+(t[k+1]-t[k])*(p2-r))}
      if(!harmonic){
        h+=.54*(rnd()-h);l+=.086*(rnd()-l);
        y=y*(1+(D?.37:.1)*fast)+(h-l)*(N+bite*(D?.31:V?.164:.022));
        if(V)y*=.93+.144*ease(x/.39)-.13*ease((x-.66*d)/(.34*d))+.03*sin(vi)+.037*sin(16777+x*19331+voice*611);
        if(kind===7&&shade>1&&d>4)y*=.19+.81*drift
      }else if(shade>1){
        y*=(1+.34*fast)*(1+.125*ease((st-209)/9))*(1-ease((st-221)/12)*(.49+.017*(21-voice)))*(1-.97*ease((st-235)/13.1))
      }
      out[j]=vol*y*loss*env;fast*=a;loss*=r;slip*=s;bite*=z;drift*=slow
    }
    return out
 }
 return {note,rate,names,tunings,rng}
})();
if(typeof module!=='undefined')module.exports=Instrument;
