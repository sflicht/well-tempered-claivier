"""Build the live player with the Python standard library and the score repository."""
from pathlib import Path
import os,sys,json
import assemble,live
ROOT=assemble.ROOT
def score():
    import performance,garden,windows
    for ed in ['ink','air']:
        out=ROOT/ed;out.mkdir(exist_ok=True)
        for i in range(1,29+(ed=='air')):
            for suffix in ('pf' if i<=24 else 'f'):
                key=f'{i:02}'+suffix
                s=performance.compile_score(key,ed)
                (out/(key+'.json')).write_text(json.dumps(s,ensure_ascii=False,separators=(',',':')))
    garden.build()
    windows.build()
def build():
    if '--stored' not in sys.argv:
        import write_coda
        score()
    live.build('--calibrate' in sys.argv)
    assemble.stage()
    assemble.make(ROOT/'Ink-and-Air-Live.html',True)
    if '--studio' in sys.argv:assemble.make(ROOT/'index.html')
    print('Ready',ROOT/'Ink-and-Air-Live.html')
if __name__=='__main__':build()
