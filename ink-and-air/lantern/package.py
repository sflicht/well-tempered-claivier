"""Bind an offline copy of the listening room and an edition for players."""
import sys, re, html, base64, json, zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
out=here/'edition'
fonts=here.parent/'type'
sources=['quill','moth','clock','The-Thirteenth-Hour','Chorale']

sources += ['near-'+v+str(i) for v in 'phqv' for i in range(2 if v=='q' else 0,4)]

def b64(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')

def room():
    data={'ROMAN':b64(fonts/'Roman.woff'), 'ITALIC':b64(fonts/'Italic.woff'),
          'LICENSE':html.escape((fonts/'OFL.txt').read_text()),
          'AUDIO':json.dumps({k:b64(out/(k+'.mp3')) for k in sources})}
    for k in ['clock','moth','stage','chimes','voices','room']:
        data[k.upper()]=(here/(k+'.js')).read_text()
    for k,f in [('SCORE','timing'),('HOUR','hour')]:
        data[k]=(out/(f+'.json')).read_text()
    content=re.sub('%([A-Z]+)%',lambda m:data[m.group(1)],(here/'salon.html').read_text())
    (out/'Lantern.html').write_text(content,encoding='utf8')

def bind():
    with zipfile.ZipFile(out/'Lantern-Edition.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ['Lantern.html','CREDITS.txt','The-Clock-and-the-Moth.pdf',
                     'The-Thirteenth-Hour.pdf','The-Clock-and-the-Moth.flac',
                     'The-Clock-and-the-Moth.mp3','Two-Grands.mp3',
                     'The-Thirteenth-Hour.mp3','Chorale.mp3','Lantern.musicxml',
                     'Thirteenth-Hour.musicxml','Lantern.mid','Thirteenth-Hour.mid']:
            z.write(out/name,'Lantern/'+name)
        for name in ['moth.mp3','quill.mp3','clock.mp3','timing.json','hour.json']:
            z.write(out/name,'Lantern/Separate parts/'+name)
        for name in ['README.md','folio.txt','chime.txt']:
            z.write(here/name,'Lantern/'+name)

if __name__=='__main__':
    room()
    if '--room' not in sys.argv:bind()
