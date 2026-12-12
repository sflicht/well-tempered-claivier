"""Build the offline webpage and its travelling, self-playing counterpart."""
import base64,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
src=ROOT/'stage'
def read(name):return (src/name).read_text()
def make(out,travel=False):
    body=read('player.html')
    for token,fragment in [('STYLE',read('room.css')),('THEATRE',read('scored.js')),('INSTRUMENT',read('voice.js')),('ENSEMBLE',read('ensemble.js')),('RECORDS',json.dumps(not travel)),('GARDEN',read('routes.json')),('LIBRARY',read('data.json').replace('</','<\\/')),('CONTROLS','\n'.join(read(f+'.js')for f in ('cover','notes','player','desks','bounce','control')))]:
        body=body.replace('/*'+token+'*/',fragment)
    if travel:
        for name in ['Italic','Roman']:
            key='type/'+name+'.woff';body=body.replace(key,'data:font/woff;base64,'+base64.b64encode((ROOT/key).read_bytes()).decode())
        body=body.replace('</body>', '<!--\n'+(ROOT/'type/OFL.txt').read_text()+'\n-->\n</body>')
    out.write_text(body)
def stage():
    codes=['cathedral','masque','atlas','garden','scala','windows']
    text=read('theatre.js').replace('/*SCENES*/','\n'.join(read(k+'.js') for k in codes))
    (src/'scored.js').write_text(text)
if __name__=='__main__':
    stage()
    make(ROOT/'index.html')
    make(ROOT/'Ink-and-Air-Live.html',True)
