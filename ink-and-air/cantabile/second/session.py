"""Record individual works or the book. Reusable outputs in edition/."""
import paths
from paths import HERE
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import sys,importlib,shutil,subprocess as sp,json,os,tempfile,math
import xml.etree.ElementTree as ET
import master,notation,grand,focus,reading,performance,eight,stay,windows,pair08,interpret
from functools import lru_cache
from build import check_track

pairs=['01','02','04','07','11','13','17','18','19','21','22']
concert=[('eight' if k=='08f' else k) for k in master.cycle[:46]]+['stay','24p','24f']
sequence=concert+master.cycle[48:]+['08f']
featured=['eight','stay']
revised=[k for k in concert if k[:2] in pairs or k in ['08p','15p','15f','24p','24f']]
titles=dict(master.titles)
titles.update({'08f':'VIII · Four voices','pulse':'VIII · Pulse','first8':'VIII · First','first5':'Five Windows · First'})
def set_titles():
    master.order=sequence+['eight-viols','stay-viols','pulse','first8','first5']
    master.titles=titles

set_titles()

@lru_cache(None)
def pair(name):return importlib.import_module('pair'+name).build()

def piece(code):
    if code=='stay':return windows.build()
    if code=='eight':return pair08.build()
    if code=='pulse':return pair08.build({})
    if code[:2] in pairs:return pair(code[:2])[code]
    s,old=interpret.original(code)
    if code in ['08p','15p','15f','24p','24f']:
        import pages
        pages.change(code,s)
    return s,interpret.play(code,s,old)

def write(code,dest):
    s,a=piece(code)
    a['edition']='In tempo'
    assert a['notes'] and all(0<=n[0]<n[1]<a['seconds'] for n in a['notes'])
    assert all(l<r for l,r in zip(a['clock'],a['clock'][1:]))
    assert abs(a['clock'][-1]-a['scoreTime'])<.0002,(code,a['clock'][-1],a['scoreTime'])
    (dest/'performances'/(code+'.json')).write_text(json.dumps(a,separators=(',',':'),ensure_ascii=False))
    xml=dest/'scores'/(code+'.musicxml')
    mid=xml.with_suffix('.mid')
    notation.engrave(s,xml,a)
    doc=ET.parse(xml)
    notation.mark_score(doc,a,False)
    doc.find('work/work-title').text='The Well-Tempered clAIvier · Cantabile II'
    movement=doc.find('movement-title')
    movement.text=movement.text.removesuffix(' · Cantabile')+(' · Pulse' if code=='pulse' else ' · In tempo')
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    notation.write_midi(mid,a,sig)
    notation.verify_midi(mid,a)
    print(code,len(a['notes']),round(a['seconds'],2),flush=True)
    return a

def prior(dest,bank):
    (dest/'before').mkdir(exist_ok=True)
    for code,mod in [('eight',eight),('stay',stay)]:
        filename=dest/'before'/(code+'.json')
        a=mod.perform(mod.score())
        filename.write_text(json.dumps(a,separators=(',',':')))
        other='first8' if code=='eight' else 'first5'
        master.finish(grand.Grand(bank).render(a),other,dest)
        (dest/'audio'/(other+'.mp3')).replace(dest/'before'/(code+'.mp3'))

def archive(dest,bank):
    # Reconstruct the corresponding performances from the first Cantabile.
    # Keep their clocks with their audio, including the original release tails.
    (dest/'before').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/'performances').mkdir()
        for k in revised:
            a=reading.play(performance.compile_score(k,'air'))
            name=k+'.json'
            (root/'performances'/name).write_text(json.dumps(a,separators=(',',':'),ensure_ascii=False))
        master.piano(revised,bank,root,int(os.environ.get('JOBS','3')))
        for k in revised:
            for src,ext in [('audio','.mp3'),('performances','.json')]:
                shutil.copyfile(root/src/(k+ext),dest/'before'/(k+ext))

def string(args):
    dest,name=args
    with tempfile.TemporaryDirectory() as t:
        src=Path(t)/(name+'.wav')
        sp.run([sys.executable,paths.BOOK/'code/consort.py',dest/'performances'/(name+'.json'),src,'--veil','.94'],check=True)
        master.bowed(src,name,dest)

def special(dest,bank):
    prior(dest,bank)
    focus.build(bank,dest,3)
    with ThreadPoolExecutor(2)as pool:list(pool.map(string,[(dest,n)for n in featured]))

def prepare(dest,bank,keys,record):
    set_titles()
    for d in ('performances','audio','scores'):(dest/d).mkdir(parents=True,exist_ok=True)
    for name in keys:write(name,dest)
    if record:master.piano(keys,bank,dest,int(os.environ.get('JOBS','3')))

def read(dest,name):return json.loads((dest/'performances'/(name+'.json')).read_text())

if __name__=='__main__':
    set_titles()
    dest=HERE/'edition'
    bank=Path(os.environ.get('BANK',paths.BOOK/'bank')).resolve()
    step=sys.argv[1]
    if step not in ('render','scores','all','archive','special','album'):
        sys.exit('Choose scores, render, special, archive, album or all.')
    if step=='all':
        import cache
        sp.run([sys.executable,paths.BOOK/'code/fetch_grand.py',bank,'--check'],check=True)
        cache.decode(bank)
    if step in ['render','scores','all']:
        prepare(dest,bank,sys.argv[2:] or sequence+['pulse'],step!='scores')
    if step in ['special','all']:special(dest,bank)
    if step in ['archive','all']:archive(dest,bank)
    if step in ['album','all']:
        from album import finish
        finish(dest)
