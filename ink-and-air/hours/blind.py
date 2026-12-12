"""Build the blind listening room from the two complete sets of performances."""
from blind_takes import HALL, CODES
from house import HERE, OUT, Path, data, put
from passages import EXTRA, PASSAGES
from concurrent.futures import ThreadPoolExecutor
import base64, json, math, os, shutil, subprocess as sp, sys

R=44100
CUTS=HALL/'cuts'
WEB=OUT/'web'
def encoded(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')

def level(path,offset,count,fade_in,fade_out):
    # Measure the two buffer fades and the 22 ms playback ramp in blind-audio.js.
    # EBU R128 reports cumulative integrated loudness and linear true peak every
    # 100 ms. Use the final readings at native rate, without normalizing the file.
    fx=(f'atrim=start_sample={offset}:end_sample={offset+count},asetpts=PTS-STARTPTS,'
        f'afade=t=in:d={fade_in},afade=t=out:st={count/R-fade_out}:d={fade_out},'
        'afade=t=in:d=0.022,ebur128=metadata=1:peak=true,ametadata=print:file=-')
    output=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1',
            '-i',path,'-af',fx,'-f','null','-'],text=True)
    readings=dict(line.split('=',1) for line in output.splitlines() if line.startswith('lavfi.r128.'))
    return [float(readings['lavfi.r128.I']),20*math.log10(float(readings['lavfi.r128.true_peak']))]

def extract(item):
    from folios import measures
    k,first,last,hint=item
    catalog=data('catalogue',k)
    grid=list(map(float,measures(data('scores',k))))
    bars=[q-first for q in grid if first<=q<last]
    assert bars[0]==0 and first<last
    prior=EXTRA[k][3] if k in EXTRA else 'Cantabile II'
    entry=dict(code=k,previous=prior,label=catalog['label'],title=catalog['title'],key=catalog['key'],
               first=grid.index(first)+1,bars=bars,q=last-first,hint=hint,takes=[])
    for i,root in enumerate((HALL,OUT)):
        a=json.loads((root/'performances'/(k+'.json')).read_text())
        assert last<=a['end']
        clock=a['clock'][first*2:last*2+1]
        assert len(clock)==(last-first)*2+1 and all(x<y for x,y in zip(clock,clock[1:]))
        start=max(0,round((clock[0]-.068)*R))
        release=last==a['end']
        stop=round((min(a['seconds']-.01,clock[-1]+.98) if release else clock[-1]-.027)*R)
        fi,fo=(.032 if start else .002),(.28 if release else .092)
        take=dict(clock=[round(x-start/R,6) for x in clock],offset=start/R,
                  duration=(stop-start)/R,fi=fi,fo=fo)
        src=root/'audio'/(k+'-P.flac')
        dst=CUTS/f'{k}-{i}.mp3'
        sp.run(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-y','-i',src,
                '-map_metadata','-1','-af',f'atrim=start_sample={start}:end_sample={stop},asetpts=PTS-STARTPTS',
                '-c:a','libmp3lame','-b:a','112k','-joint_stereo','1',dst],check=True)
        take['clip']=level(dst,0,stop-start,fi,fo)
        take['live']=level(WEB/'audio'/(k+'-P.mp3'),start,stop-start,fi,fo) if i else take['clip']
        entry['takes'].append(take)
    for key in ('clock','duration','fi','fo'):
        assert entry['takes'][0][key]==entry['takes'][1][key],(k,key)
    return entry

def prepare():
    import folios
    assert CODES==[x[0] for x in PASSAGES]
    CUTS.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(int(os.environ.get('JOBS',4))) as pool: trials=list(pool.map(extract,PASSAGES))
    put(HALL/'levels.json',trials)
    print(len(trials),'pairs.',sum(p.stat().st_size for p in CUTS.glob('*-0.mp3'))/2**20,'MiB hosted.')

def scores(portable):
    trials=json.loads((HALL/'levels.json').read_text())
    for t,(k,q,e,h) in zip(trials,PASSAGES,strict=True):
        assert k==t['code'] and t['q']==e-q
        t['hint']=h
        levels=[v['clip' if portable else 'live'] for v in t['takes']]
        # One scalar per excerpt. Preserve the pianist's entire expressive range.
        # Allow 0.05 dB for meter rounding and differences between resamplers.
        target=min(-19,*(loud-peak-1.55 for loud,peak in levels))
        for i,(v,(loud,peak)) in enumerate(zip(t['takes'],levels)):
            v.pop('clip')
            v.pop('live')
            v['gain']=round(10**((target-loud)/20),7)
            assert math.isfinite(v['gain']) and 0<v['gain']<6
            if portable or not i:v['offset']=0
            v['src']=('data:audio/mpeg;base64,'+encoded(CUTS/f'{k}-{i}.mp3') if portable
                      else f'audio/{k}-P.mp3' if i else f'blind/{k}.mp3')
    return 'window.Trials='+json.dumps(trials,separators=(',',':'),ensure_ascii=False)+';'

def program(portable):
    credits='\n\n'.join((WEB/f).read_text() for f in ('credits.txt','OFL.txt'))
    return ('window.Standalone='+json.dumps(portable)+';window.Credits='+
            json.dumps(credits)+';'+scores(portable))

def portable():
    css=(HERE/'blind.css').read_text()
    for name in ('Roman.woff','Italic.woff'):
        css=css.replace('url('+name+')','url(data:font/woff;base64,'+encoded(WEB/name)+')')
    css=css.replace('url(blind-plate.svg)','url(data:image/svg+xml;base64,'+encoded(HERE/'blind-plate.svg')+')')
    html=(HERE/'blind.html').read_text().replace('<link rel="stylesheet" href="blind.css">','<style>'+css+'</style>')
    for f in ('trials.js','blind-audio.js','blind.js'):
        script=program(True) if f=='trials.js' else (HERE/f).read_text()
        assert '</script' not in script.lower()
        html=html.replace(f'<script src="{f}"></script>','<script>'+script+'</script>')
    path=HALL/'Blind-Listening.html'
    path.write_text(html)
    print(path,path.stat().st_size,'bytes')

def host(dest):
    import compact
    dest=Path(dest).resolve()
    assert dest!=WEB.resolve() and (dest/'audio').is_dir()
    shutil.copyfile(HERE/'room.js',dest/'room.js')
    shutil.copyfile(HERE/'room.css',dest/'room.css')
    compact.stage(WEB,dest,cache=os.environ.get('PLATE_CACHE'))
    html=(HERE/'room.html').read_text().replace('id="blind" hidden','id="blind"')
    (dest/'index.html').write_text(html)
    for f in ('blind.html','blind.css','blind-audio.js','blind.js','blind-plate.svg'):
        shutil.copyfile(HERE/f,dest/f)
    (dest/'trials.js').write_text(program(False))
    (dest/'blind').mkdir(exist_ok=True)
    for k in CODES:
        assert (dest/'audio'/f'{k}-P.mp3').read_bytes()==(WEB/'audio'/f'{k}-P.mp3').read_bytes()
        shutil.copyfile(CUTS/f'{k}-0.mp3',dest/'blind'/f'{k}.mp3')
    size=sum(p.stat().st_size for p in dest.rglob('*') if p.is_file())
    print('Hosted site',size/2**20,'MiB')
    assert size<256*2**20

if __name__=='__main__':
    if 'cut' in sys.argv:prepare()
    if 'portable' in sys.argv:portable()
    if 'host' in sys.argv:host(sys.argv[sys.argv.index('host')+1])
