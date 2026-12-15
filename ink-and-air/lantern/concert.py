"""Make the continuous film and album track with one unbroken audio clock."""
from pathlib import Path
import os, sys, subprocess as sp, json
root=Path(__file__).resolve().parent
out=root/'edition'
def concert():
    a,b=(json.loads((out/(k+'.json')).read_text()) for k in ['timing','hour'])
    (out/'concert.json').write_text(json.dumps(dict(main=a,encore=b,seconds=a['seconds']+b['seconds'])))
    title='The Clock and the Moth · The Thirteenth Hour'
    tag=['-metadata','album=The Well-Tempered clAIvier','-metadata','title='+title,'-metadata',
         'artist=OpenAI Codex for Sam','-metadata','comment=Grand from Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0. Modeled harpsichord and viols.']
    sp.run(['ffmpeg','-y','-v','error','-i',out/'The-Clock-and-the-Moth.wav','-i',out/'The-Thirteenth-Hour.wav',
            '-filter_complex','[0:a][1:a]concat=n=2:v=0:a=1[ab]','-map','[ab]','-c:a','pcm_s24le',*tag,out/'Lantern.wav'],check=True)
    sp.run(['ffmpeg','-y','-v','error','-i',out/'Lantern.wav','-b:a','256k',*tag,out/'Lantern.mp3'],check=True)
    if '--audio' in sys.argv:return
    env=dict(os.environ,FILM_STAGE=str(root/'sequence.js'))
    env.setdefault('FILM_CRF','24')
    sp.run(['node',root/'film.cjs',out/'concert.json',out/'Lantern.wav',out/'concert.mp4'],env=env,check=True)
    split=round(a['seconds']*1000)
    (out/'chapters.ffmeta').write_text(';FFMETADATA1\n'+''.join(
       f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={i}\nEND={j}\ntitle={p["title"]}\n'
       for i,j,p in [(0,split,a),(split,round(1000*(a['seconds']+b['seconds'])),b)]))
    sp.run(['ffmpeg','-y','-v','error','-i',out/'concert.mp4','-i',out/'chapters.ffmeta','-map_metadata','1',
            '-map_chapters','1','-c','copy','-movflags','+faststart',*tag,out/'Lantern.mp4'],check=True)
    (out/'concert.mp4').unlink()
if __name__=='__main__':
    concert()
