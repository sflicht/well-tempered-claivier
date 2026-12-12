"""Shared catalogue and locations. No recordings or scores built at import."""
from pathlib import Path
import sys, os, json
HERE=Path(__file__).resolve().parent
AIR=HERE.parent
ROOT=AIR.parent
OUT=Path(os.environ.get('HOURS', HERE/'edition')).resolve()
BANK=Path(os.environ.get('BANK',ROOT/'bank')).resolve()
sys.path[:0]=[str(ROOT/'tools')] + [str(AIR/p) for p in ('cantabile/second','cantabile/code','lantern','vespers')]
os.environ.setdefault('CLAVIER_REPO',str(ROOT))
ROMAN='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split()
KEYS=[k+(' major' if i%2==0 else ' minor') for i,k in enumerate(
    'C C C♯ C♯ D D E♭ E♭ E E F F F♯ F♯ G G A♭ G♯ A A B♭ B♭ B B'.split())]
PAIRS=['eight' if i==8 and k=='f' else f'{i:02}{k}' for i in range(1,25) for k in 'pf']
CABINET='08f stay panes 25f 26f 27f 28f mirror lantern hour after 29f return'.split()
GARDENS=[f'garden{i:03b}' for i in range(8)]
ALL=PAIRS+CABINET+GARDENS
# The second instrument of each pair. Dances on the quill, a chest of pipes
# for the cantus firmus, and room to sustain the slower suspensions on gut.
COLOUR=dict(zip(PAIRS,'QQ QQ OQ OO QQ QO OO VV OO OO QQ OO QQ QO OO OO VV OO QQ VV VO OO QO OO'.replace(' ','')))
COLOUR.update(dict(zip(CABINET,'VVOQOQ VQLVOQQ'.replace(' ',''))))
COLOUR.update(dict.fromkeys(GARDENS,'Q'))
TYPES=dict(O='Organ',Q='Harpsichord',V='Viols',P='Grand',L='Two keyboards',F='Fixed organ')
# The concert follows one plausible line through the different readings.
OTHER=set('03f 04f 06p 07p 07f 09p 09f 10f 11p 12f 13p 13f 15f 16p 16f 18f 19f 20p 20f 21f 23f 24f panes 25f 26f 27f 28f lantern hour'.split())
def takes(code):
    keys=[COLOUR[code],'P'] if code in OTHER else ['P',COLOUR[code]]
    return keys+(['F'] if code=='09p' else [])
def data(sub,k):
    return json.loads((OUT/sub/(k+'.json')).read_text())
def put(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
def tag(k):
    if k in PAIRS:
        i=PAIRS.index(k)
        return ('Fugue ' if i%2 else 'Prelude ')+ROMAN[i//2],KEYS[i//2]
    if k in GARDENS:return 'The Forking Garden','G minor'
    return {
       '08f': ('Fugue VIII · Four voices','E♭ minor'), 'stay':('Five voices','C minor'),
       'panes':('Five choirs','C minor'), '25f':('Table canon','Two voices'),
       '26f':('Canon per tempora','Four speeds'),'27f':('Contrapunctus','All 24 keys'),
       '28f':('Möbius · Quartet','C minor'),'mirror':('Möbius · Keyboard','C minor'),
       'lantern':('Double invention','D minor'),'hour':('Chorale','D major'),
       'after':('Canon at the octave','E major'),'29f':('Postlude','C major'),
       'return':('Canon perpetuus','C major')}[k]
