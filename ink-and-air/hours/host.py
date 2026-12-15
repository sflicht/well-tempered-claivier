"""Build a compact static copy for hosts with a 256 MiB unpacked limit.
Keep both recitals, all scores, and the portable package at full quality.
Use a lower bit rate only for selected alternate organ and quill readings.
"""
from house import *
from press import source
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp, shutil

def reduce_take(item):
    t,k,m=item
    dst=folder/'audio'/f'{k}-{m}.mp3'
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',source(k,m),'-ar','44100',
          '-c:a','libmp3lame','-b:a','96k','-joint_stereo','1',dst],check=True)
    n=sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
          '-show_entries','frame=nb_samples','-of','csv=p=0',dst])
    assert 0<=sum(int(l.split(b',')[0]) for l in n.splitlines() if l.strip())-round(t*44100)<48
if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve()
    assert folder!=(OUT/'web').resolve()
    shutil.copytree(OUT/'web',folder,dirs_exist_ok=True)
    items=sorted([(data('catalogue',k)['seconds'],k,takes(k)[1]) for k in ALL if takes(k)[1] in ('O','Q')],reverse=True)
    with ThreadPoolExecutor(4) as pool:list(pool.map(reduce_take,items[:23]))
    size=sum(p.stat().st_size for p in folder.rglob('*') if p.is_file())
    print(len(items[:23]),'compact alternate takes.',round(size/2**20,2),'MiB.')
    assert size<256*2**20
