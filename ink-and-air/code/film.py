"""A short film of the Air reading. Chapter inputs refer to the studio masters."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,subprocess as sp,math
ROOT=Path(__file__).resolve().parent.parent;data=json.loads((ROOT/'stage/data.json').read_text())['air']
out=ROOT/'rushes';out.mkdir(exist_ok=True)
# Pair, prelude or fugue, score beat, length in seconds
shots=[(3,0,0,15),(1,1,1,15),(8,1,96,17),(19,1,149,15),(28,0,61,16),(20,1,160,22),(21,1,232,47),(22,1,129,15),(24,1,207,55)]
W,H,FPS=1280,720,24
def make(x):
 k,(number,part,q,duration)=x;score=data[number-1];idx=score['m'][part]
 offset=idx['b'][q*2];seek=offset+(score['cut'] if part==1 else 0)
 mp3=ROOT/'air'/f'{number:02d}.mp3'
 dest=out/f'{k:02d}.mp4'
 args=[number,part,offset,duration,int(k==0),int(k==len(shots)-1),W,H,FPS]
 a=sp.Popen(['node',str(ROOT/'code/film.cjs'),*map(str,args)],stdout=sp.PIPE)
 cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(seek),'-t',str(duration),'-i',str(mp3),'-af',f'afade=in:d=0.38,afade=out:st={duration-1.04}:d=1.03,apad=whole_dur={duration}','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(duration),str(dest)]
 sp.run(cmd,stdin=a.stdout,check=True);assert a.wait()==0
 print(k,number,part,seek,duration,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(make,[r for r in enumerate(shots) if not sys.argv[1:] or str(r[0]) in sys.argv[1:]]))
 (out/'reel.txt').write_text(''.join("file '%02d.mp4'\n"%i for i in range(len(shots))))
 sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',str(out/'reel.txt'),'-c','copy','-movflags','+faststart',str(ROOT/'Air-in-Motion.mp4')],check=True)
