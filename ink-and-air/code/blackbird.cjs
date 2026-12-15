// Parallel film slices are pure functions of the performance time.
const {createCanvas}=require('@napi-rs/canvas'),art=require('../stage/scored.js'),paths=require('../stage/routes.json');
const [path,...opt]=process.argv.slice(2),[begin,end,w,h,fps]=opt.map(Number),windows=path==='windows',m=windows?require('../stage/data.json').air.at(-1).m[0]:paths[path].m[0];
const canvas=createCanvas(w,h),g=canvas.getContext('2d');
function frame(i){
 const t=i/fps;
 art.draw(g,w,h,m,t,'Theatre',-1,0);g.save();g.scale(w/1440,h/810);
 if(windows){
    const opacity=Math.max(0,Math.min(1,(6.4-t)/1.5,(t+.1)/.65));
    const finish=m.duration-t;
    g.textAlign='center';g.globalAlpha=opacity;
    let bg=g.createLinearGradient(0,638,0,810);
    bg.addColorStop(0,'#040a1d00');bg.addColorStop(.66,'#040a1ddb');bg.addColorStop(1,'#040a1d');
    g.fillStyle=bg;g.fillRect(0,638,1440,172);
    g.font='italic 56px "Cormorant Garamond",serif';g.fillStyle='#ffdfa1';g.fillText('Five Windows',720,733);
    g.font='17px "DM Mono",monospace';g.fillStyle='#f0f2ea';
    g.fillText('A   C H A C O N N E   F O R   F I V E   C H O I R S',720,774);
    if(finish<3.8){g.globalAlpha=Math.min(1,(3.8-finish)/3.4);g.fillStyle='#040915';g.fillRect(0,0,1440,810)}
    g.restore();return
 }
 let j=Math.min(4,Math.floor(art.at(t,m.b)/24)),u=t-m.b[j*48];
 let fade=Math.min(1,Math.min(.15+u/.33,m.duration-t));
 let caption=j===0?'The Forking Garden':m.cues[j][1];
 g.fillStyle='#081a1f';g.globalAlpha=.34;
 g.fillRect(0,0,1440,76);g.globalAlpha=.98*fade;g.fillStyle='#ffe6b0';
 g.font='italic 41px "Cormorant Garamond",serif';g.fillText(caption,44,52);
 g.textAlign='right';g.fillStyle='#f3d597';g.globalAlpha=.89;
 g.font='17px "DM Mono",monospace';g.fillText('I N K   &   A I R    /    G   M I N O R',1395,45);
 let s=m.duration-t;
 if(s<2.1){g.fillStyle='#071622';g.globalAlpha=1-Math.max(0,(s-.19)/1.91);g.fillRect(0,0,1440,810)}
 g.restore()
}
let j=begin;
function more(){while(j<end){frame(j++);if(!process.stdout.write(canvas.data())){process.stdout.once('drain',more);return}}}more()
