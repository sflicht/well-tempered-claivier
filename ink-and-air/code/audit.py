from pathlib import Path
import subprocess as sp
import json,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent.parent
data=json.loads((root/'stage/data.json').read_text())
def check(task):
 ed,track=task
 base=track.get('path') or str(track['no']).zfill(2); f=root/ed/(base+'.mp3')
 raw=sp.check_output(['ffprobe','-v','error','-show_entries','stream=sample_rate,channels:format_tags=title','-of','json',str(f)])
 info=json.loads(raw);assert info['streams'][0]['channels']==2 and info['streams'][0]['sample_rate']=='44100'
 title=info['format']['tags']['title']
 if ed=='garden':assert title==json.loads(f.with_suffix('.json').read_text())['title']
 else:assert title.endswith(track['key']),(ed,base)
 # Actual decoded sample count, excluding MP3 padding.
 n=len(sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(f),'-ar','8000','-ac','1','-f','s16le','-']))/16000
 assert abs(n-track['seconds'])<.001,(base,ed,n,track['seconds'])
 if track['no']<=24:
    assert len(track['m'])==2
    p=json.loads((root/ed/(base+'p.json')).read_text())
    if track['no'] in [6,8,20]:assert abs(p['scoreTime']-track['cut'])<.00003
    assert track['m'][0]['duration']==track['cut']
 for m in track['m']:
    assert max(o[1] for o in m['e'])<m['duration']+1.5
 return [ed,base,round(n,3),hashlib.sha256(f.read_bytes()).hexdigest()]
if __name__=='__main__':
 routes=json.loads((root/'stage/routes.json').read_text())
 with ThreadPoolExecutor(4) as ex:
    r=list(ex.map(check,[(ed,x) for ed in ['ink','air'] for x in data[ed]]+[('garden',x) for x in routes.values()]))
 assert len(set(x[-1]for x in r))==len(r)==66
 print(len(r),'stereo records verified.',sum(x[2]for x in r),'seconds')
 (root/'checksums.txt').write_text(''.join(f'{sh}  {ed}/{i}.mp3\n'for ed,i,n,sh in r))
