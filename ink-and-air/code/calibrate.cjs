// Render each movement once without room, gain-match on active 200 ms windows.
const fs=require('fs'),dir=__dirname+'/../stage/',data=require(dir+'data.json'),instrument=require(dir+'voice.js');
let gain={},rate=instrument.rate;
const offsets=[[-1.65,.29,-2.12,.6,.18,.1,-1.14,-1.96,-1.83,-.52,-.32,-2.22,-2.35,-1.52,-1.59,.05,-2.5,-2.74,-.74,-.18,-2.1,-2.4,-1,-.45],
[.15,.2,.36,-.8,.1,-.92,.25,-.27,-1.26,-.31,.34,-.26,-.42,-.84,-.28,.45,-.62,-.52,.4,.24,-.51,-1.2,.18,.55,-1.3,-.9,-.48,-.77,-1.25,0,-.65]];
for(let ed of ['air','ink'])for(let p of data[ed])for(let m of p.m){
 let samples=new Float32Array(Math.ceil((m.duration+3)*rate)),ms=0,max=0,windows=[];
 for(let e of m.e){let a=instrument.note(e),i=Math.round(e[0]*rate);for(let j=0;j<a.length&&i+j<samples.length;j++)samples[i+j]+=a[j]}
 let s=0,l=0;
 for(let i=0;i<samples.length;i++){
   let v=samples[i];l+=.014*(v-l);max=Math.max(Math.abs(v),max);s+=(v-l)**2;
   if((i+1)%(rate/5)===0){windows.push(s*5/rate);ms+=s*5/rate;s=0}
 }
 let good=windows.filter(x=>x>.092*ms/windows.length),level=Math.sqrt(good.reduce((a,b)=>a+b,0)/good.length);
 if(!isFinite(max)||!level)throw Error(m.id);
 gain[m.id]=+Math.min(.102*10**(offsets[m.pre?0:1][p.no-1]/20)/level,1.12/max).toFixed(5);
 console.log(m.id,level,max,gain[m.id])
}
fs.writeFileSync(dir+'levels.json',JSON.stringify(gain));
