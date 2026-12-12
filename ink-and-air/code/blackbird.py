from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess as sp,math,sys,os
root=Path(__file__).resolve().parent.parent
out=root/'rushes';out.mkdir(exist_ok=True)
bits=sys.argv[1] if len(sys.argv)>1 else '011'
windows=bits=='windows'
if windows:
    score=json.loads((root/'stage/data.json').read_text())['air'][-1]
    assert score['no']==31
    music=root/'air/31.mp3'
    title='Five Windows'
else:
    score=json.loads((root/'stage/routes.json').read_text())[bits]
    music=root/'garden'/(bits+'.mp3')
    title='The Forking Garden'
out=out/bits;out.mkdir(exist_ok=True)
w,h,fps=1600,900,24
N=math.ceil(score['seconds']*fps);jobs=int(os.getenv('JOBS',4))
def make(j):
    cmd=['node',root/'code/blackbird.cjs',bits,str(N*j//jobs),str(N*(j+1)//jobs),str(w),str(h),str(fps)]
    p=sp.Popen(cmd,stdout=sp.PIPE)
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out/f'tree{j}.mp4'],stdin=p.stdout,check=True)
    assert p.wait()==0
    print(j,flush=True)
with ThreadPoolExecutor(jobs) as ex:list(ex.map(make,range(jobs)))
(out/'tree.txt').write_text(''.join(f"file 'tree{j}.mp4'\n"for j in range(jobs)))
sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',out/'tree.txt','-i',music,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart','-metadata','title='+title+('' if windows else ' • '+bits),root/(title.replace(' ','-')+'.mp4')],check=True)
