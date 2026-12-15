/* Vespers. Run node film.cjs after record.py.
   Requires @napi-rs/canvas, FFmpeg with libx264 and FFprobe.
   Optional stages: node film.cjs mirror, node film.cjs river, node film.cjs mux.
   FILM_JOBS=1 limits the number of simultaneous video encoders. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm');
const {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events');
const W=1280,H=720,fps=24,R=44100;
const local=f=>path.join(__dirname,f),edition=f=>local('edition/'+f),folder=edition('frames');
const file=n=>path.join(folder,'reel-'+n+'.mp4');
const read=f=>fs.readFileSync(f,'utf8'), data=name=>JSON.parse(read(edition(name+'.json')));
const ff=['-v','error','-xerror','-nostdin','-y'];
const clamp=t=>Math.min(1,Math.max(0,t)),ease=t=>(t=clamp(t),t*t*(3-2*t));
const names=['mirror','prelude','fugue','after'];
const takes=names.map(n=>data(n+'-take'));
// Same overlaps and breaths as record.py. The finished file is checked
// against the master's actual sample positions before muxing.
const cues=[Math.round(.38*R)];
for(let i=0;i<4;i++)cues.push(cues[i]+Math.round(R*takes[i].seconds)+Math.round(R*[.5,-3.5,.36,0][i]));
const total=cues[4]/R,count=Math.ceil(total*fps);
const reels=[0,49*fps,98*fps,Math.ceil(cues[1]*fps/R),190*fps,232*fps,280*fps,329*fps,373*fps,408*fps,count];
function position(take,t){
  const c=take.clock;
  if(t<=0)return 1;
  if(t>=c.at(-1))return 1+take.end/take.meter;
  let a=0,b=c.length-1;
  while(b>a+1){let k=(a+b)>>1;if(c[k]>t)b=k;else a=k;}
  return 1+(a+(t-c[a])/(c[b]-c[a]))/(2*take.meter);
}
function studio(){
  const {createCanvas,Image,ImageData,DOMMatrix,Path2D,GlobalFonts}=require('@napi-rs/canvas');
  for(const [font,file] of [['Book','Roman'],['Slant','Italic']]){
    if(!GlobalFonts.registerFromPath(local('../type/'+file+'.woff'),font))throw Error('Font '+file);
  }
  Object.assign(globalThis,{window:globalThis,Image,ImageData,Path2D,DOMMatrix,
    document:{createElement(tag){if(tag!=='canvas')throw Error('Unknown element');return createCanvas(1,1);}}});
  const sheets=[],canvas=createCanvas(W,H),g=canvas.getContext('2d');
  function draw(i,time,opacity){
    if(!sheets[i]){
      const source=local(i?'bank.js':'ribbon.js');
      if(!(i?window.Bank:window.Ribbon))vm.runInThisContext(read(source),{filename:source});
      const c=createCanvas(W,H),score=data(names[i]);
      const film=i?window.Bank(c,score,names[i]):window.Ribbon(c,score);
      sheets[i]={c,film};
    }
    const {c,film}=sheets[i];
    const t=Math.max(0,time);
    film.draw(position(takes[i],t),t,true);
    g.save();g.globalAlpha=opacity;
    g.drawImage(c,0,0);g.restore();
  }
  function title(i,t){
    const alpha=ease((t+.22)/.7)*ease((4.75-t)/1.42);
    if(alpha<=0)return;
    g.save();g.globalAlpha=alpha;
    const fade=g.createRadialGradient(78,20,25,70,10,495);
    fade.addColorStop(0,'rgba(12,21,26,.95)');fade.addColorStop(1,'rgba(12,21,26,0)');
    g.fillStyle=fade;g.fillRect(0,0,W,H);
    g.fillStyle='#ddb477';g.font='20px Book';
    g.fillText(i===0?'V E S P E R S    ·    The Well-Tempered clAIvier':
      ['','IX    ·    Prelude in E major','IX    ·    Fugue in E major','Postlude'][i],52,46);
    g.fillStyle='#ffefd5';g.font='38px Slant';
    g.fillText(takes[i].title.replace(/^IX · /,''),50,88);g.restore();
  }
  function paint(sec){
    let i=0;while(i<3&&sec>=cues[i+1]/R)i++;
    const t=sec-cues[i]/R,remaining=cues[i+1]/R-sec;
    g.fillStyle='#0d161c';g.fillRect(0,0,W,H);
    if(i===2&&t<1.7){
      draw(1,sec-cues[1]/R,1);
      draw(2,t,ease(t/1.7));
    }else{
      draw(i,t,ease((i===0?sec+.24:t)/1.15)*(i===1?1:ease(remaining/1.7)));
    }
    title(i,t);
    if(i===3&&remaining<6){
      g.save();g.globalAlpha=ease((6-remaining)/1.2)*ease(remaining/.85);
      g.font='21px Book';g.fillStyle='#f2dec1';g.textAlign='center';
      g.shadowColor='#10191e';g.shadowBlur=5;
      g.fillText('Salamander Grand Piano V3   ·   Alexander Holm   ·   CC BY 3.0',W*.5,H-43);
      g.restore();
    }
    return canvas;
  }
  return paint;
}
async function render(n){
  const paint=studio();
  const first=reels[n],limit=reels[n+1];
  const rate=n<3?2080:1250;
  const enc=spawn('ffmpeg',[...ff,'-f','rawvideo','-pixel_format','rgba','-video_size',W+'x'+H,
    '-framerate',String(fps),'-i','pipe:0','-an','-filter_threads','1',
    '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd',
    '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-c:v','libx264','-threads:v','1','-profile:v','high','-level:v','3.1',
    '-preset','fast','-b:v',rate+'k','-maxrate',rate*1.5+'k','-bufsize',rate*4+'k',
    '-g',String(fps*4),'-video_track_timescale','24000',file(n)],{stdio:['pipe','ignore','inherit']});
  const done=once(enc,'close');let broken;
  enc.stdin.on('error',e=>{broken=e});
  try{
    for(let k=first;k<limit;k++){
      if(broken)throw broken;
      const frame=paint(k/fps);
      await new Promise((resolve,reject)=>enc.stdin.write(frame.data(),err=>err?reject(err):resolve()));
    }
  }finally{
    enc.stdin.end();const [code,signal]=await done;
    if(code!==0)throw Error('Encoder '+n+' stopped with '+(signal||code));
  }
}
async function run(start,stop){
  let next=start;
  const jobs=Number(process.env.FILM_JOBS||3);
  if(!(Number.isInteger(jobs)&&jobs>=1&&jobs<=3))throw Error('FILM_JOBS must be 1 through 3.');
  const begin=Date.now();
  const worker=async()=>{
    while(next<stop){
      const i=next++;
      const child=spawn(process.execPath,[__filename,'--part',String(i)],
        {stdio:'inherit',env:{...process.env,UV_THREADPOOL_SIZE:'2',RAYON_NUM_THREADS:'1'}});
      const [code,signal]=await once(child,'close');
      if(code!==0)throw Error('Worker '+i+' exited with '+(signal||code));
      console.log('Reel '+i+' in '+((Date.now()-begin)/1000).toFixed(1)+' s');
    }
  };
  await Promise.all(Array.from({length:jobs},worker));
}
function inspect(f){
  return JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-show_chapters','-of','json',f],{encoding:'utf8'}));
}
function mux(){
  const master=edition('Vespers.flac'),markers=edition('chapters.txt');
  const [audio]=inspect(master).streams;
  const starts=Array.from(read(markers).matchAll(/^START=(\d+)/gm),m=>Number(m[1]));
  if(starts.length!==4||starts.some((n,i)=>Math.abs(n-cues[i])>16)||
    Math.abs(audio.duration-total)>.001||Number(audio.sample_rate)!==R||audio.channels!==2)
    throw Error('Timing changed. Check cues against the recorded master.');
  const list=path.join(folder,'reels.txt');
  let paths=[];
  for(let i=0;i<reels.length-1;i++){
    const [track]=inspect(file(i)).streams;
    if(Number(track.nb_frames)!==reels[i+1]-reels[i]||track.width!==W||track.height!==H)
      throw Error('Incomplete reel '+i);
    paths.push("file '"+path.basename(file(i))+"'\nduration "+((reels[i+1]-reels[i])/fps).toFixed(6));
  }
  fs.writeFileSync(list,paths.join('\n')+'\n');
  const out=path.join(folder,'Vespers.mp4');
  const title='The Well-Tempered clAIvier · Vespers';
  const note='Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). '+
    'Samples selected, tuned, voiced and mixed for this performance. https://archive.org/details/SalamanderGrandPianoV3';
  execFileSync('ffmpeg',[...ff,'-f','concat','-i',list,'-i',master,'-f','ffmetadata','-i',markers,
    '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','1',
    '-metadata','title='+title,'-metadata','comment='+note,
    '-c:v','copy','-tag:v','avc1','-c:a','aac','-b:a','288k',
    '-movie_timescale','24000','-movflags','+faststart',out],{stdio:'inherit'});
  const info=inspect(out);
  const v=info.streams.find(x=>x.codec_type==='video'),a=info.streams.find(x=>x.codec_type==='audio');
  if(!v||!a||Number(v.nb_frames)!==count||Math.abs(v.duration-count/fps)>.001||
    Math.abs(a.duration-audio.duration)>.001||a.channels!==2||Number(a.sample_rate)!==R||
    info.chapters.length!==4||info.chapters.some((c,i)=>Math.abs(c.start_time-(i?cues[i]/R:0))>.002))
    throw Error('Unexpected chapter or stream timing in the finished film.');
  execFileSync('ffmpeg',[...ff,'-i',out,'-map','0:v','-map','0:a','-f','null','-'],{stdio:'inherit'});
  const dest=edition('Vespers.mp4');
  fs.renameSync(out,dest);
  console.log('Verified '+dest+' · '+count+' frames, '+audio.duration+' seconds of sound and four chapters');
}
async function main([cmd,arg]){
  fs.mkdirSync(folder,{recursive:true});
  if(cmd==='--part')return render(Number(arg));
  if(cmd==='still'){
    const paint=studio();
    for(let sec of arg.split(',').map(Number))fs.writeFileSync(path.join(folder,'proof-'+sec+'.jpg'),paint(sec).toBuffer('image/jpeg',96));
    return;
  }
  if(!cmd||cmd==='mirror')await run(0,3);
  if(!cmd||cmd==='river')await run(3,reels.length-1);
  if(!cmd||cmd==='mux')mux();
}
main(process.argv.slice(2)).catch(error=>{console.error(error);process.exitCode=1});
