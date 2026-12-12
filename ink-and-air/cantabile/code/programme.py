"""Bind the performances, plates and recordings together."""
from pathlib import Path
import sys,json
import master,page
def programme(dest):
    tracks=[]
    for name in master.order[:-2]:
        s=json.loads((dest/'performances'/(name+'.json')).read_text())
        takes={'Grand':'audio/'+name+'.mp3'}
        extra={}
        if name in ('stay','eight'):
            group='Two recompositions'
            if name=='stay':
                sub='C minor · Five voices'
                credit='After the first fugue of The Well-Tempered clAIvier'
            else:
                sub='E♭ minor · As long as you stay'
                credit='Three voices · After Fugue VIII and J. S. Bach, BWV 853'
            takes['Viols']='audio/'+name+'-viols.mp3'
            extra['focus']=[f'focus/{name}-{i}.mp3'for i in range(len(s['voices']))]
        else:
            n=int(name[:2])-1
            if n<24:
                key='C C C♯ C♯ D D E♭ E♭ E E F F F♯ F♯ G G A♭ G♯ A A B♭ B♭ B B'.split()[n]
                group='The cycle'
                sub=key+(' minor' if n%2 else ' major')
                if name=='08f':sub+=' · Four voices'
            else:
                group='Appendix'
                sub=['Canon in contrary motion','Tempo canon','Contrapunctus','A circular fugue','After I and XXI'][n-24]
            credit='The Well-Tempered clAIvier  ·  '+('After I and XXI' if n==28 else 'Air, at the piano')
        tracks.append(dict(title=master.titles[name],subtitle=sub,credit=credit,group=group,takes=takes,score=s,**extra))
    return tracks

def build(dest):
    tracks=programme(dest)
    page.build(tracks,dest/'index.html')
    portable=page.build(tracks[:2],dest/'Cantabile.html',True)
    portable.replace(dest.parent/'Cantabile.html')
if __name__=='__main__':build(Path(sys.argv[1]))
