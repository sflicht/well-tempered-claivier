// Offline edition. Run node film.cjs score.json take.wav film.mp4 [start] [duration].
// Requires @napi-rs/canvas, FFmpeg with libx264, and FFprobe. FILM_JOBS limits
// worker processes. FILM_STAGE can substitute a local stage file for tests.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const {spawn, execFileSync} = require('node:child_process');
const {once} = require('node:events');

const width=1280, height=720, fps=24;
const ff=['-nostdin','-v','error','-xerror','-y'];
const read = file => fs.readFileSync(file,'utf8');
const streams = file => JSON.parse(execFileSync('ffprobe',
  ['-v','error','-show_streams','-of','json',file],{encoding:'utf8'})).streams;
const elapsed = start => ((performance.now()-start)/1000).toFixed(1);

async function part({score,stage,file,start,first,limit}) {
  // Each process constructs its own immutable plates. The clock is absolute,
  // so an entrance or a wing stroke can straddle a cut between processes.
  const {createCanvas,Image,Path2D,DOMMatrix,ImageData}=require('@napi-rs/canvas');
  for(const [font,file] of [['Book','Roman'],['Slant','Italic']])require('@napi-rs/canvas').GlobalFonts.registerFromPath(path.join(__dirname,'../type',file+'.woff'),font);
  const piece=JSON.parse(read(score));
  Object.assign(globalThis,{window:globalThis,piece,Path2D,Image,ImageData,DOMMatrix,
    document:{createElement(tag){
      if(tag!=='canvas')throw Error('Expected a canvas');
      return createCanvas(1,1);
    }}});
  const plates=['clock.js','moth.js'];
  if(piece.encore)plates.push('stage.js','chimes.js');
  for(const name of [...plates.map(f=>path.join(__dirname,f)),stage])
    vm.runInThisContext(read(name),{filename:name});
  for(const draw of [window.Clockwork,window.Moth,window.paint])await draw.prepare?.(Image);
  const canvas=createCanvas(width,height), ctx=canvas.getContext('2d');
  const enc=spawn('ffmpeg',[...ff,'-f','rawvideo','-pixel_format','rgba','-video_size',
    width+'x'+height,'-framerate',String(fps),'-i','pipe:0','-an','-filter_threads','1',
    '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd',
    '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-c:v','libx264','-threads:v','1','-profile:v','high','-level:v','3.1',
    '-preset','faster','-crf',String(process.env.FILM_CRF||22),'-g',String(fps*4),'-video_track_timescale','24000',file],
    {stdio:['pipe','ignore','inherit']});
  const done=once(enc,'close');
  let broken;
  enc.stdin.on('error',err=>{broken=err});
  try {
    for(let frame=first;frame<limit;frame++){
      if(broken)throw broken;
      ctx.clearRect(0,0,width,height);
      ctx.save();
      window.paint(ctx,start+frame/fps,piece,'both');
      ctx.restore();
      // Keep only one uncompressed frame in flight. Skia can reuse its surface
      // once this write completes. No individual frames go to disk.
      await new Promise((resolve,reject)=>enc.stdin.write(canvas.data(),
        err=>err?reject(err):resolve()));
    }
  } finally {
    enc.stdin.end();
    const [code,signal]=await done;
    if(code!==0)throw Error('Video encoder stopped ('+(signal||code)+')');
  }
}

async function film(args) {
  if(args.length<3||args.length>5)
    throw Error('Usage: node film.cjs score.json take.wav film.mp4 [start in seconds] [duration in seconds]');
  const [score,wav,target]=args.slice(0,3).map(s=>path.resolve(s));
  const stage=process.env.FILM_STAGE?path.resolve(process.env.FILM_STAGE):path.join(__dirname,'stage.js');
  const total=Number(JSON.parse(read(score)).seconds);
  const start=Number(args[3]??0), duration=Math.min(total-start,Number(args[4]??total));
  if(!Number.isFinite(start+total+duration)||start<0||duration<=0)
    throw Error('The requested time range must lie inside the score');
  if(!/\.mp4$/i.test(target)||[score,wav,stage].includes(target))throw Error('Specify a separate .mp4 output');
  fs.accessSync(stage,fs.constants.R_OK);
  const track=streams(wav).find(s=>s.codec_type==='audio');
  if(!track||track.channels!==2)throw Error('Expected a stereo recording');
  const rate=Number(track.sample_rate);
  const a=Math.round(start*rate), z=Math.round((start+duration)*rate);
  if(z<=a||z>Math.round(track.duration*rate)+1)throw Error('Score extends beyond the supplied audio');
  const frames=Math.ceil((z-a)*fps/rate);
  const count=Number(process.env.FILM_JOBS||Math.max(1,Math.min(6,Math.ceil(os.availableParallelism()*.6))));
  if(!Number.isInteger(count)||count<1||count>32)throw Error('FILM_JOBS must be an integer from 1 to 32');
  const jobs=Math.min(count,Math.ceil(frames/(fps*6)));
  const dir=fs.mkdtempSync(path.join(path.dirname(target),'.film-'));
  const begin=performance.now(), files=[], workers=[];
  let completed=0;
  try {
    console.log(frames+' frames at '+fps+' fps in '+jobs+' parts');
    // Whole-second boundaries also eliminate rounding in the concat demuxer.
    for(let i=0;i<jobs;i++){
      const first=fps*Math.floor(i*frames/(jobs*fps));
      const limit=i+1===jobs?frames:fps*Math.floor((i+1)*frames/(jobs*fps));
      const name='part'+i+'.mp4', file=path.join(dir,name);
      files.push("file '"+name+"'");
      const data={score,stage,file,start:a/rate,first,limit};
      const worker=spawn(process.execPath,[__filename,'--part',JSON.stringify(data)],
        {stdio:'inherit',env:{...process.env,UV_THREADPOOL_SIZE:'2',RAYON_NUM_THREADS:'1'}});
      workers.push(worker);
    }
    await Promise.all(workers.map(async(worker,i)=>{
      const [code,signal]=await once(worker,'close');
      if(code!==0)throw Error('Part '+i+' stopped ('+(signal||code)+')');
      console.log(++completed+'/'+jobs+' parts in '+elapsed(begin)+' s');
    }));
    // Join encoded pictures only. Trim the continuous stereo master in samples
    // and encode it just once, including all the resonance at the very end.
    const list=path.join(dir,'parts.txt'), result=path.join(dir,'final.mp4');
    fs.writeFileSync(list,files.join('\n')+'\n');
    execFileSync('ffmpeg',[...ff,'-f','concat','-i',list,'-i',wav,'-map','0:v:0',
      '-map','1:a:0','-c:v','copy','-tag:v','avc1','-af',
      'atrim=start_sample='+a+':end_sample='+z+',asetpts=PTS-STARTPTS',
      '-c:a','aac','-b:a','320k','-movflags','+faststart','-movie_timescale','24000',result],
      {stdio:'inherit'});
    const tracks=streams(result);
    const v=tracks.find(s=>s.codec_type==='video'), u=tracks.find(s=>s.codec_type==='audio');
    if(!v||!u||Number(v.nb_frames)!==frames||Math.abs(v.duration-frames/fps)>.001||
        Math.abs(u.duration-(z-a)/rate)>.001||u.channels!==2||Number(u.sample_rate)!==rate)
      throw Error('The muxed film has unexpected timing or channels');
    fs.renameSync(result,target);
    console.log(target+' · '+elapsed(begin)+' s to render');
  } finally {
    for(const worker of workers)if(worker.exitCode===null&&worker.signalCode===null)worker.kill();
    fs.rmSync(dir,{recursive:true,force:true});
  }
}

const args=process.argv.slice(2);
(args[0]==='--part'?part(JSON.parse(args[1])):film(args)).catch(err=>{
  console.error(err);process.exitCode=1;
});
