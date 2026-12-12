"""Assemble a self-contained player or the lighter in-folder player."""
import json,base64,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
src=ROOT/'stage'
def make(out,embed=False):
    body=(src/'player.html').read_text()
    body=body.replace('/*THEATRE*/',(src/'theatre.js').read_text()).replace('/*LIBRARY*/',(src/'data.json').read_text()).replace('/*CONTROLS*/',(src/'player.js').read_text())
    if not embed:out.write_text(body);return
    for name in ['Italic','Roman']:
        key='type/'+name+'.ttf';body=body.replace(key,'data:font/ttf;base64,'+base64.b64encode((ROOT/key).read_bytes()).decode())
    a,b=body.split('<script>',1)
    with out.open('wb') as h:
        h.write(a.encode())
        for ed in ['air','ink']:
            for f in sorted((ROOT/ed).glob('??.mp3')):
                h.write(('<script type="application/octet-stream" id="'+ed+'/'+f.name+'">').encode())
                h.write(base64.b64encode(f.read_bytes()))
                h.write(b'</script>\n')
        h.write(b'<script>');h.write(b.encode())
if __name__=='__main__':
    make(ROOT/'index.html')
    if '--embed' in sys.argv:make(ROOT/'Ink-and-Air.html',True)
