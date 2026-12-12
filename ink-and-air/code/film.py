"""The Stolen Crown. One music stream and a frame-accurate picture edit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,subprocess as sp,math,os
ROOT=Path(__file__).resolve().parent.parent;data=json.loads((ROOT/'stage/data.json').read_text())
out=ROOT/'rushes';out.mkdir(exist_ok=True)
# Ending beat omitted = let the last note die away in the room.
fragments=[
 ('ink',1,0,32,'Atlas','The chase'),
 ('air',7,96,124,'Theatre','The stolen crown'),
 ('air',7,174,None,'Theatre','One last E-flat'),
 ('air',11,146,182,'Theatre','The jammed press'),
 ('air',11,222,None,'Theatre','The last lesson'),
 ('air',16,19,88,'Theatre','Two feet'),
 ('air',18,258,None,'Theatre','Daybreak'),
 ('air',24,166,None,'Theatre','The strangers know the tune')]
W,H,FPS=1600,900,24
def shot(k):
 ed,n,q,last,view,title=fragments[k];o=data[ed][n-1];m=o['m'][1]
 begin=m['b'][q*2];end=m['b'][last*2] if last else m['duration']
 frames=round((end-begin)*FPS)
 return ed,n,view,begin,begin+o['cut'],frames,title
def file(k):return out/f'{k:02}.mp4'
def make(k):
 ed,n,view,start,seek,frames,title=shot(k)
 args=[ed,view,n,start,frames,W,H,FPS,int(k==0),int(k==len(fragments)-1)]
 a=sp.Popen(['node',str(ROOT/'code/film.cjs'),*map(str,args)],stdout=sp.PIPE)
 cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-threads','2','-pix_fmt','yuv420p',str(file(k))]
 sp.run(cmd,stdin=a.stdout,check=True);assert a.wait()==0
 print('Done',k,title,frames,flush=True)
def finish():
 meta=';FFMETADATA1\ntitle=Ink & Air — The Stolen Crown\nartist=The Well-Tempered clAIvier\n'
 cur=0
 with (out/'mix.pcm').open('wb')as f:
    for k in range(len(fragments)):
      ed,n,view,start,seek,frames,title=shot(k)
      length=frames/FPS
      print(f'{cur/FPS:.3f}',title,flush=True)
      meta+=f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={cur}\nEND={cur+frames}\ntitle={title}\n'
      cur+=frames
      filt=f'afade=in:d={.024 if k==0 else .43},afade=out:st={length-.72}:d=0.71,aresample=48000,apad,atrim=end_sample={frames*2000}'
      inp=ROOT/ed/f'{n:02}.mp3'
      sp.run(['ffmpeg','-loglevel','error','-nostdin','-ss',str(seek),'-i',str(inp),'-af',filt,'-f','f32le','-ac','2','-'],stdout=f,check=True)
 assert (out/'mix.pcm').stat().st_size==cur*2000*8
 (out/'film.txt').write_text(meta)
 (out/'reel.txt').write_text(''.join("file '%02d.mp4'\n"%i for i in range(len(fragments))))
 sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',str(out/'reel.txt'),'-f','f32le','-ar','48000','-ac','2','-i',str(out/'mix.pcm'),'-i',str(out/'film.txt'),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(ROOT/'The-Stolen-Crown.mp4')],check=True)
if __name__=='__main__':
 picks=[int(i)for i in sys.argv[1:] if i.isdigit()] if len(sys.argv)>1 else list(range(len(fragments)))
 with ThreadPoolExecutor(int(os.getenv('JOBS',4))) as pool:list(pool.map(make,picks))
 if '--finish'in sys.argv or len(sys.argv)==1:finish()
