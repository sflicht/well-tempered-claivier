"""Publish the same listening room in a folder and in a single offline file."""
from pathlib import Path
from base64 import b64encode
from shutil import copyfile
import sys, json, zipfile
from record import works, OUT, HERE, durations
def b64(f):return b64encode(f.read_bytes()).decode()
details=[
 dict(title='The Name in the Fold',tag='Möbius fugue · C minor',head='At the two folds',
      note='The bass signs B–A–C–H. At the second fold, the highest voice reads the name upside down. Listen for the two hands meeting on a single E♭.',
      places=[[17,'The name'],[18,'Inversion'],[33,'The reply'],[34,'Stretto'],[43,'One key']]),
 dict(title='The Sinking Bell',tag='Prelude IX · E major',head='One note, two names',
      note='Follow the high E as the other voices fall away. A low B makes the held note sound like D♯. Choose Fixed to hear a player make the same turn by striking D♯.',
      gesture='The sun follows the tuning. The bell holds its ground.',
      places=[[9,'Second turn'],[13,'Alto'],[17,'Fourth turn'],[21,'The high E']]),
 dict(title='Ricercar in circulo',tag='Fugue IX · E major',head='The circle closes',
      note='The alto begins. When the soprano finally enters, it sings a different subject. Near the end, the soprano stretches those six notes over three close entries below.',
      gesture='Each swallow follows a voice. Choose one below to follow its flight.',
      places=[[11.5,'Fischer'],[20,'Echo'],[33,'Two choirs'],[48,'Stretto'],[57,'Amen']]),
 dict(title='The Last Swallow',tag='Canon at the octave · E major',head='Two bars behind',
      note='The pastorale has turned into a dance in three. The second bird retraces the first bird’s flight. Stay with the echo after the leader has gone.',
      gesture='The two birds follow the upper voices. The bass stays on the ground.',
      places=[[3,'First reply'],[12,'Ascent'],[19,'Return'],[25,'Farewell']])
]
def build(target=None):
    html=(HERE/'room.html').read_text()
    files=['Vespers.pdf']
    for i,(name,types) in enumerate(works.items()):
        a=json.loads((OUT/(name+'-take.json')).read_text())
        s=json.loads((OUT/(name+'.json')).read_text())
        s={k:s[k] for k in ['voices','subject_entries']}
        m,b=durations[name]
        labels=dict(grand='Grand',quill='Harpsichord',pipes='Organ',fixed='Fixed')
        details[i].update(id=name,options=[[k,labels[k]]for k in types],score=s,clock=a['clock'],meter=m,bars=b,
                 span=a['scoreTime']+[4,0,3.86,3.5][i])
        files.extend('audio/'+name+'-'+k+'.mp3' for k in types+list(map(str,range(len(s['voices'])))))
    data=dict(parts=details,license=(HERE.parent/'type/OFL.txt').read_text())
    for code in ['Roman','Italic']:
        html=html.replace('@'+code.upper()+'@','data:font/woff;base64,'+b64(HERE.parent/('type/'+code+'.woff')))
    for code in ['ribbon','bank','room']:html=html.replace('@'+code.upper()+'@',(HERE/(code+'.js')).read_text())
    def page(filepath):
        filepath.write_text(html.replace('@DATA@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
    page(OUT/'index.html')
    if target:
        target.mkdir(exist_ok=True,parents=True)
        (target/'audio').mkdir(exist_ok=True)
        for f in files+['index.html']:copyfile(OUT/f,target/f)
    data['files']={f:b64(OUT/f)for f in files}
    page(OUT/'Vespers.html')
    readme=HERE/'README.md'
    if readme.exists():
        with zipfile.ZipFile(OUT/'Vespers-Edition.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
            for f in ['Vespers.html','Vespers.pdf','Vespers.flac','Vespers-Grand.mp3','Vespers.mp3']:
                z.write(OUT/f,f)
            for f in ['Mirror.pdf','Prelude-IX.pdf','Fugue-IX.pdf','After.pdf']:
                z.write(OUT/f,'Score/'+f)
            for pattern in ['*.mid','*.musicxml','plates/*.ly','*.json']:
                for f in sorted(OUT.glob(pattern)):z.write(f,'Score/'+f.name)
            for f in [readme,HERE/'mirror.md',HERE/'organ.md',HERE.parent/'type/OFL.txt',HERE.parent/'cantabile/code/CREDITS.txt']:
                z.write(f,f.name)
if __name__=='__main__':build(Path(sys.argv[1]) if len(sys.argv)>1 else None)
