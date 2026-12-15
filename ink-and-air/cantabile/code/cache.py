"""Decode the original stereo samples once. Subsequent pieces can memory-map them."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp,sys,os
def decode(root):
    root=Path(root)
    cache=root/'cache'
    cache.mkdir(exist_ok=True,parents=True)
    def one(file):
        dest=cache/(file.stem+'.f32')
        if dest.exists() and dest.stat().st_size>0 and dest.stat().st_mtime>=file.stat().st_mtime:return
        tmp=dest.with_suffix('.tmp')
        sp.run(['ffmpeg','-nostdin','-y','-v','error','-threads','1','-i',file,'-ar','44100','-ac','2','-f','f32le',tmp],check=True)
        tmp.replace(dest)
    sources=sorted(root.glob('*/*.mp3'))
    assert len(sources)>=150
    with ThreadPoolExecutor(5) as pool:list(pool.map(one,sources))
    print(len(sources),'stereo samples decoded.')
if __name__=='__main__':decode(sys.argv[1])
