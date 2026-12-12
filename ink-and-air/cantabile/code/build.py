"""Recreate the listening edition from the score repository and a verified bank."""
import argparse,json,os,sys,subprocess as sp
import shutil,tempfile,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DEFAULT=ROOT/'edition'
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import featured,reading,notation,master,focus,programme

def originals(out):
    # Reuse the prior edition's score-writing code, without making either
    # of its albums, rendering sound or depending on their output folders.
    parent=ROOT.parent/'code'
    sys.path.insert(0,str(parent))
    try:
        import write_coda,performance,editions
        (out/'notation').mkdir(parents=True,exist_ok=True)
        for k in master.cycle:
            a=performance.compile_score(k,'air')
            (out/(k+'.json')).write_text(json.dumps(a,ensure_ascii=False))
            editions.notation(a,out/'notation'/(k+'.musicxml'))
    finally:
        sys.path.pop(0)

def prepare(dest):
    scores=featured.write(dest)
    with tempfile.TemporaryDirectory() as t:
        air=Path(t)
        originals(air)
        reading.main(air,dest/'performances')
        notation.build(dest,air,scores)

def viols(dest,name):
    with tempfile.TemporaryDirectory() as t:
        source=Path(t)/(name+'.wav')
        sp.run([sys.executable,HERE/'consort.py',dest/'performances'/(name+'.json'),source,'--veil','.94'],check=True)
        master.bowed(source,name,dest)

def record(dest,bank,jobs):
    sp.run([sys.executable,HERE/'fetch_grand.py',bank,'--check'],check=True)
    import cache
    cache.decode(bank)
    master.piano(master.order[:-2],bank,dest,jobs)
    focus.build(bank,dest,jobs)
    with ThreadPoolExecutor(min(2,jobs))as pool:
        list(pool.map(lambda k:viols(dest,k),('stay','eight')))

def check_track(item):
    file,secs=item
    result=sp.check_output(['ffprobe','-v','error','-show_entries','stream=sample_rate,channels,duration','-of','json',file])
    audio=json.loads(result)['streams'][0]
    if abs(float(audio['duration'])-secs)>.09 or audio['channels']!=2 or audio['sample_rate']!='44100':
        raise ValueError((file,audio,secs))
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',file,'-f','null','-'],check=True)
    return secs

def assemble(dest):
    tracks=programme.programme(dest)
    assert len(tracks)==55 and sum(len(t['score']['notes'])for t in tracks)==37580
    checks=[]
    for k,t in zip(master.order,tracks):
        perf=t['score']
        for typ in ('mid','musicxml'):
            assert (dest/'scores'/(k+'.'+typ)).stat().st_size>50
        assert all(a<b for a,b in zip(perf['clock'],perf['clock'][1:]))
        assert abs(perf['scoreTime']-perf['clock'][-1])<.0001
        assert all(0<=n[0]<n[1]<=perf['seconds'] for n in perf['notes'])
        media=list(t['takes'].values())+t.get('focus',[])
        if k in ('stay','eight'):
            media.append('lossless/'+k+'.flac')
        checks.extend((dest/i,perf['seconds'])for i in media)
    with ThreadPoolExecutor(4)as pool:
        list(pool.map(check_track,checks))
    print('Decoded',len(checks),'recordings. Grand programme length in seconds',sum(t['score']['seconds']for t in tracks))
    programme.build(dest)
    for f in ['CREDITS.txt','READING.md','CONSORT.md']:
        shutil.copyfile(HERE/f,dest/f)
    shutil.copyfile(ROOT/'LISTEN.md',dest/'README.md')
    (dest/'Grand.m3u8').write_text('#EXTM3U\n'+''.join(f"audio/{k}.mp3\n" for k in master.order[:-2]))
    for code,title in [('stay','Five-Windows'),('eight','Cantabile-VIII')]:
        shutil.copyfile(dest/'audio'/(code+'.mp3'),dest.parent/(title+'.mp3'))
    archive=dest.parent/'Cantabile.zip'
    with zipfile.ZipFile(archive,'w')as z:
        for path in sorted(dest.rglob('*')):
            if not path.is_file():continue
            mode=zipfile.ZIP_STORED if path.suffix in ('.mp3','.flac') else zipfile.ZIP_DEFLATED
            z.write(path,'Cantabile/'+str(path.relative_to(dest)),compress_type=mode)
    with zipfile.ZipFile(archive)as z:
        assert z.testzip() is None
        print('Verified',len(z.namelist()),'files in',archive)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['all','scores','record','album'],default='all',nargs='?')
    p.add_argument('--bank',type=Path,default=ROOT/'bank')
    p.add_argument('--dest',type=Path,default=DEFAULT)
    p.add_argument('--jobs',type=int,default=3)
    args=p.parse_args()
    if args.stage in ('scores','all'):prepare(args.dest)
    if args.stage in ('record','all'):record(args.dest,args.bank,args.jobs)
    if args.stage in ('album','all'):assemble(args.dest)
if __name__=='__main__':main()
