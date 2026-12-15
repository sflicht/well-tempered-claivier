"""Read-only proof of a built Book of Hours, including all source and listening formats.

HOURS=/path/to/edition BANK=/path/to/bank python verify.py
Pass selected sections (audio albums notation pages changes counterpoint) or --details for a ledger.
Requires the build dependencies, FFmpeg, FFprobe, numpy, Pillow and PyMuPDF.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import md5
import json
import math
import os
from pathlib import Path
import subprocess as sp

import numpy as np
from house import ALL, PAIRS, TYPES, OUT, data, takes
from press import R, TITLES, BROWSING, span

WEB=OUT/'web'
DETAIL=False
JOBS=int(os.environ.get('JOBS','4'))

def check(test,*where):
    if not test:
        raise ValueError(' '.join(map(str,where)))

def log(*args):
    print(*args,flush=True)

def run(*cmd):
    proc=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE)
    check(proc.returncode==0 and not proc.stderr,cmd,proc.returncode,proc.stderr[:1000])
    return proc.stdout

def probe(path):
    info=json.loads(run('ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',path))
    s,=info['streams']
    check(s['codec_name']==path.suffix[1:] and int(s['sample_rate'])==R and s['channels']==2,path,'stream format')
    return s,info['format'],info['chapters']

def mp3(path,frames,kbps):
    s,h,chapters=probe(path)
    check(int(s['bit_rate'])==1000*kbps,path,'bit rate',s.get('bit_rate'))
    # A Xing duration includes encoder delay and final frame padding. Decode
    # with ffprobe and count the actual samples remaining after both trims.
    gap=round(float(s['duration'])*R)-frames
    check(0<=gap<3*1152,path,'invalid mp3 padding',gap)
    raw=run('ffprobe','-v','error','-select_streams','a:0','-show_entries','frame=nb_samples','-of','csv=p=0',path)
    count=sum(int(row.split(b',')[0]) for row in raw.splitlines() if row.strip())
    # The MP3 encoder can signal no more than one final frame to skip.
    # At the extreme frame boundary this leaves up to 47 samples of silence.
    extra=count-frames
    check(0<=extra<48 and (extra==0 or gap-extra==1105+1152),path,'decoded frames',count,'expected',frames)
    if extra:log(path.name,'encoder tail',extra,'samples')
    return gap,chapters,extra

def record(job):
    k,mode=job
    a=data('performances',k)
    stem=k+'-'+mode
    f=OUT/'audio'/(stem+'.flac')
    samples=round(R*a['seconds'])
    with f.open('rb') as h:
        header=h.read(42)
    check(header[:4]==b'fLaC' and (header[4]&127)==0 and int.from_bytes(header[5:8],'big')==34,stem,'streaminfo')
    field=int.from_bytes(header[18:26],'big')
    check((field>>44,(field>>41)&7,(field>>36)&31,field%2**36)==(R,1,15,samples),stem,'FLAC header')
    s,meta,_=probe(f)
    check(s['duration_ts']==samples and s['time_base']=='1/44100',stem,'FLAC duration')
    check(meta['tags']['title']==a['title']+' · '+TYPES[mode],stem,'FLAC title')
    raw=run('ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-')
    check(len(raw)==samples*4 and md5(raw).digest()==header[26:42],stem,'decoded length or MD5')
    y=np.frombuffer(raw,dtype='<i2').reshape(-1,2)
    low,high=int(y.min()),int(y.max())
    check(-32768<low<0<high<32767,stem,'silence or clipping',low,high)
    peak=max(-low,high)/32768
    rms=np.sqrt(np.einsum('ij,ij->j',y,y,dtype=np.float64)/samples)/32768
    check(np.all((.005<rms)&(rms<.24)),stem,'channel levels',rms)
    # Consecutive 50 ms windows with no sample above -70 dBFS. Distinguish
    # intentional rests and room decay from missing audio under written keys.
    size=R//20
    peaks=np.max(np.abs(y[:len(y)//size*size]).reshape(-1,size*2),axis=1)
    spans=np.flatnonzero(np.diff(np.r_[False,peaks<=10,False])).reshape(-1,2)
    warnings=[]
    for start,end in spans/20:
        if end-start<.5:continue
        attacks=[n for n in a['notes'] if start+.04<=n[0]<end-.11]
        if attacks:warnings.append(('inaudible onset',start,end,len(attacks)))
    check(not warnings,stem,warnings)
    last=int(np.abs(y[-44:]).max())
    check(last<128,stem,'nonzero tail',last)
    del y,raw
    gap,chapters,extra=mp3(WEB/'audio'/(stem+'.mp3'),samples,112)
    check(not chapters,stem,'unexpected chapters')
    if extra:
        # Confirm the residual samples really are at the extreme quiet tail.
        tail=run('ffmpeg','-nostdin','-v','error','-xerror','-sseof','-1','-i',
                 WEB/'audio'/(stem+'.mp3'),'-f','s16le','-')
        check(len(tail)>=extra*4 and int(np.abs(np.frombuffer(tail[-extra*4:],dtype='<i2')).max())<32,
              stem,'non-silent encoder tail')
    return stem,samples,peak,float(np.sqrt(np.mean(rms**2))),gap,extra,last

def audio():
    jobs=[(k,m) for k in ALL for m in takes(k)]
    stems={k+'-'+m for k,m in jobs}
    check(len(stems)==139,'registrations',len(stems))
    for path,ext in [(OUT/'audio','flac'),(WEB/'audio','mp3')]:
        files={p.stem for p in path.glob('*.'+ext)}
        check(files==stems,ext,'inventory mismatch',files^stems)
    with ThreadPoolExecutor(JOBS) as pool:
        rows=[]
        for row in pool.map(record,jobs):
            rows.append(row)
            if DETAIL:log('audio',row[0],row[1],f'peak {row[2]:.4f} RMS {row[3]:.4f} padding {row[4]} tail {row[6]}')
            elif len(rows)%25==0:log('decoded',len(rows),'of',len(jobs))
    log(len(rows),'stereo FLAC masters, MD5 and decoded samples match.',len(rows),'MP3s within 47 samples of the master.')
    log(sum(r[5]==0 for r in rows),'MP3s exact, maximum quiet tail',max(r[5] for r in rows),'samples.')
    log(sum(r[1] for r in rows),'frames. No clipped samples, silent channels or missing attacks in quiet runs of at least 0.5 s.')
    for j,label in [(2,'peak'),(3,'RMS'),(4,'MP3 encoder padding in samples'),(6,'last millisecond, PCM units')]:
        lo,hi=[fn(rows,key=lambda r:r[j]) for fn in [min,max]]
        log(label,round(lo[j],5),lo[0],'to',round(hi[j],5),hi[0])

def albums():
    for title,keys in TITLES.items():
        offsets=[0]
        labels=[]
        for index,k in enumerate(keys):
            a=data('performances',k)
            mode='P' if title=='At-the-Grand' else takes(k)[0]
            length=(a['seconds']+.6) if index==len(keys)-1 else span(k,a)
            offsets.append(offsets[-1]+round(R*length))
            labels.append(a['title']+' · '+TYPES[mode])
        gap,chapters,extra=mp3(OUT/(title+'.mp3'),offsets[-1],224)
        check(extra==0,title,'album encoder padding')
        check(len(keys)==len(chapters),title,len(keys),'chapters expected')
        for j,chapter in enumerate(chapters):
            check(chapter['tags']['title']==labels[j],title,j,'chapter title')
            for z,t in enumerate(['start_time','end_time']):
                check(abs(float(chapter[t])-offsets[j+z]/R)<=.00051,title,j,t,chapter[t],offsets[j+z]/R)
            if j:check(chapter['start']==chapters[j-1]['end'],title,'chapter gap',j)
        log(title,len(keys),'chapters',offsets[-1],'frames',f'{offsets[-1]/R:.3f} s',gap,'samples of padding')

def written(score):
    """Quarter, voice, MIDI key, written length. Exchange precision is 1e-4."""
    return Counter((round(e['t'],4),i,e['p'],round(e['d'],4))
                   for i,voice in enumerate(score['voices']) for e in voice['events'])

def played(a):
    return {(round(n[10],4),n[9],n[2],round(n[12],4)):n for n in a['notes']}

def settings(n):
    # The subject flag is metadata. Touch, release and pitch are audible.
    return tuple(round(x,6) for x in (n[0],n[1],n[3],n[4],n[5],n[6],n[7],n[8]))

def changes():
    import session
    total=Counter()
    keys=defaultdict(list)
    for k in PAIRS:
        old,prior=session.piece(k)
        current,a=data('scores',k),data('performances',k)
        left,right=written(old),written(current)
        before,after=played(prior),played(a)
        check(set(left)==set(before) and set(right)==set(after),k,'manuscript and take disagree')
        check(len(before)==left.total() and len(after)==right.total(),k,'repeated token')
        common=before.keys()&after.keys()
        pairs=[(before[t],after[t]) for t in common]
        diff=Counter(old=left.total(),new=right.total(),kept=len(common),
                     removed=(left-right).total(),added=(right-left).total(),
                     retouched=sum(settings(l)!=settings(r) for l,r in pairs))
        for field,name,precision in [(0,'attack',6),(1,'release',6),(3,'velocity',0),(4,'cents',4)]:
            diff[name]=sum(round(l[field],precision)!=round(r[field],precision) for l,r in pairs)
        # At the same score position, how many of those edits change pitch
        # versus just length? Unpaired onsets may include rewritten phrases.
        v1={x[:2]:x[2:] for x in before}
        v2={x[:2]:x[2:] for x in after}
        common_slots=v1.keys()&v2.keys()
        diff.update(pitch=sum(v1[slot][0]!=v2[slot][0] for slot in common_slots),
                    length=sum(v1[slot][1]!=v2[slot][1] for slot in common_slots),
                    new_slot=len(v2.keys()-v1.keys()),lost_slot=len(v1.keys()-v2.keys()))
        total.update(diff)
        for label,test in [('score',left!=right),('retouch',diff['retouched']>0),
                           ('clock',prior['clock']!=a['clock']),('pedal',prior.get('pedal')!=a.get('pedal')),
                           ('tail',abs(prior['seconds']-a['seconds'])>1e-6)]:
            if test:keys[label].append(k)
        if DETAIL:log('change',k,dict(diff))
    log('Cantabile II comparison for all',len(PAIRS),'numbered movements',dict(total))
    for label,group in keys.items():
        if len(group)>24:log(label,len(group),'changed. Unchanged:',*(k for k in PAIRS if k not in group))
        else:log(label,len(group),'changed:',*group)

def music():
    src=(WEB/'music.js').read_text().strip()
    check(src.startswith('window.Hours=') and src.endswith(';'),'invalid music script')
    body,sep,extra=src[13:-1].partition(';window.Echoes=')
    check(sep and json.loads(extra)==json.loads((OUT/'echoes.json').read_text()),'loose leaf data')
    doc=json.loads(body)
    check(doc['order']==BROWSING and doc['instruments']==TYPES,'player index')
    check(list(doc['works'])==ALL,'unexpected player codes')
    return doc['works']

def notation():
    import notation as exchange
    works=music()
    catalogue=json.loads((OUT/'index.json').read_text())
    check(len(catalogue)==len(ALL)==69,'catalogue count')
    count=0
    for k,entry in zip(ALL,catalogue):
        s,a,work=data('scores',k),data('performances',k),works[k]
        clock,notes=a['clock'],a['notes']
        check(entry==data('catalogue',k) and entry['code']==k and entry['instruments']==takes(k),k,'index')
        check(entry['notes']==len(notes) and entry['voices']==len(s['voices']),k,'counts')
        check(0<=entry['cue']<a['end'] and entry['seconds']==a['seconds'],k,'time')
        check(len(clock)==2*a['end']+1 and clock[0]==0 and abs(clock[-1]-a['scoreTime'])<1e-6,k,'clock endpoints')
        check(all(l<r for l,r in zip(clock,clock[1:])),k,'nonmonotonic clock')
        check(clock[-1]<=a['seconds'] and all(0<=n[0]<n[1]<a['seconds'] and all(map(math.isfinite,n))
            and 0<=n[2]<=127 and 0<n[3]<=127 and 0<=n[10]<n[10]+n[12]<=a['end']+.00005 for n in notes),k,'performance')
        check(written(s)==Counter(played(a).keys()) and len(played(a))==len(notes),k,'attack count or score mismatch')
        for field in ('clock','end','voices','meter','scoreTime'):
            check(work[field]==a[field],k,'score clock',field)
        for field,value in entry.items():
            if field not in ('notes','voices'):check(work[field]==value,k,'player catalogue',field)
        check(work['span']==span(k,a),k,'recital length')
        check(work['notes']==[[n[j] for j in (0,1,2,3,4,9,10,12)] for n in sorted(notes)],k,'player notes')
        if 'score' in work:
            check(all(work['score'][key]==s[key] for key in ('voices','subject_entries')),k,'study score')
        exchange.verify_xml(OUT/'xml'/(k+'.musicxml'),a)
        exchange.verify_midi(OUT/'xml'/(k+'.mid'),a)
        count+=len(notes)
        if DETAIL:log('clock',k,len(notes),'attacks',len(clock),'positions')
    check(count==43211,'unexpected total',count)
    log(len(ALL),'clocks, player scores, MusicXML and MIDI pairs.',count,'attacks.')

def pages():
    import fitz
    from PIL import Image
    from folios import measures
    works=music()
    mapping=json.loads((OUT/'books/pages.json').read_text())
    check(set(mapping)==set(ALL),'page manifest inventory')
    books=defaultdict(list)
    for k,d in mapping.items():
        books[d['file']].append(k)
    check(len(books)==6,'volume count')
    png=set()
    systems=0
    volume_pages=0
    for file,keys in sorted(books.items()):
        check((OUT/file).read_bytes()==(WEB/file).read_bytes(),'web PDF mismatch',file)
        with fitz.open(OUT/file) as doc:
            volume_pages+=len(doc)
            for k in keys:
                d=mapping[k]
                w=works[k]
                bars={round(float(q),4):i+1 for i,q in enumerate(measures(data('scores',k)))}
                check(all(w[key]==value for key,value in d.items()),k,'player page map')
                spans=defaultdict(list)
                lastq=-1
                for q,p,top,bottom in d['systems']:
                    check(lastq<q<w['end'] and round(q,4) in bars,k,'system downbeat',q)
                    check(0<top<bottom<1 and (not spans[p] or top>=spans[p][-1][-1]),k,p,'system bounds')
                    spans[p].append((q,top,bottom))
                    lastq=q
                    systems+=1
                check(d['systems'][0][0]==0 and [[ss[0][0],p] for p,ss in spans.items()]==d['pages'],k,'page starts')
                check(list(spans)==list(range(min(spans),max(spans)+1)),k,'page sequence')
                for p,rows in spans.items():
                    page=doc[p-1]
                    name=f'{Path(file).stem}-{p}.png'
                    check(name not in png,name,'duplicate map')
                    png.add(name)
                    with Image.open(WEB/'plates'/name) as im:
                        check(im.mode=='P' and im.format=='PNG',name,'image type')
                        check(abs(im.width-(2240 if page.rect.width>900 else 1600))<=1,name,'scale')
                        check(abs(im.height/im.width-page.rect.height/page.rect.width)<.002,name,'aspect')
                        im.load()
                        # Individual staff groups must be nonempty and agree
                        # with the actual PDF even if two PNGs have equal size.
                        pixels=np.asarray(im.convert('L'))
                        reduced=np.asarray(im.convert('L').resize((306,396),Image.Resampling.BOX),dtype=float)
                    pap=page.get_pixmap(matrix=fitz.Matrix(305.98/page.rect.width,395.98/page.rect.height),
                                         colorspace=fitz.csGRAY)
                    picture=np.frombuffer(pap.samples,dtype='uint8').reshape(pap.height,pap.width)
                    similarity=np.corrcoef(picture.ravel(),reduced.ravel())[0,1]
                    check(similarity>.8,name,'PDF mismatch',similarity)
                    rubrics=[(int(z['text']),z['bbox'][1]/page.rect.height)
                             for b in page.get_text('dict')['blocks'] for l in b.get('lines',[])
                             for z in l['spans'] if z['color']==0x99331a and z['text'].isdigit() and z['font'].endswith('Roman')]
                    for q,top,bottom in rows:
                        snippet=pixels[round(top*im.height):round(bottom*im.height)]
                        check(np.mean(snippet<200)>.004,name,'empty system',q)
                        if q:
                            bar=bars[round(q,4)]
                            check(any(n==bar and top-.012<=y<bottom for n,y in rubrics),name,'missing bar',bar,q,rubrics)
                    if DETAIL:log('page',name,len(rows),'systems, PDF correlation',round(similarity,4))
    check({p.name for p in (WEB/'plates').glob('*.png')}==png,'extra plate images')
    with fitz.open(OUT/'The-Book-of-Hours.pdf') as doc:
        check(len(doc)==volume_pages+1,'collected edition length')
        links=[link for page in doc for link in page.get_links()]
        check(all(link['kind']==fitz.LINK_GOTO and 0<=link['page']<len(doc) for link in links),'broken cross-reference')
        log(len(books),'volumes,',len(doc),'collected pages,',len(links),'internal links,',len(png),'score images,',systems,'systems.')

def counterpoint():
    # A diagnostic, not a pass/fail aesthetic judgement. The keyboard
    # assumption does not apply to quartets, choirs or multi-player music.
    import critic
    names=('parallels_error','parallels_weak','beat_parallels','dissonance_unresolved',
           'dissonance_unverified','bad_doublings','crossings','low_register_seconds','reach_errors')
    total=Counter()
    for k in ALL:
        result=critic.analyse(data('scores',k))
        counts={name:result['summary'].get(name,0) for name in names}
        total.update(counts)
        if DETAIL:log('counterpoint',k,{j:v for j,v in counts.items() if v})
    log('Counterpoint and piano diagnostics, all settings',dict(total))

def loose_leaf():
    import fitz
    from proofreader import echoes,check as harmonies
    doc=json.loads((OUT/'echoes.json').read_text())
    check(doc['pairs']==echoes(),'quotation source mismatch')
    harmonies(doc)
    times=doc['times']
    check(len(times)==15 and all(x<y for x,y in zip(times,times[1:])), 'loose leaf clock')
    for ext in ('mp3','pdf'):
        f=OUT/('The-Proofreader.'+ext)
        check((WEB/f.name).read_bytes()==f.read_bytes(),'loose leaf mismatch',ext)
    s,_,_=probe(WEB/'The-Proofreader.mp3')
    check(float(s['duration'])>times[-1]+4,'missing cadence')
    with fitz.open(WEB/'The-Proofreader.pdf') as pdf:check(len(pdf)==1,'proofreader page count')
    log('Four comparisons, eight bars, one loose leaf.')

def archive():
    import zipfile,base64
    with zipfile.ZipFile(OUT/'The-Book-of-Hours.zip') as z:
        names=z.namelist()
        check(len(names)==len(set(names)),'duplicate entries')
        check(z.testzip() is None,'corrupt compressed file')
        check(b'window.Portable=true' in z.read('index.html'),'missing local player')
        for p in (WEB/'audio').glob('*.mp3'):
            base='audio/'+p.stem
            script=z.read(base+'.js')
            head=('window.recording("'+p.stem+'","').encode()
            check(script.startswith(head) and script.endswith(b'")') and
                  base64.b64decode(script[len(head):-2],validate=True)==p.read_bytes(),p,'offline recording')
        for p in WEB.rglob('*'):
            if p.is_file() and p.parent.name!='audio' and p.name!='index.html':
                check(z.read(p.relative_to(WEB).as_posix())==p.read_bytes(),'offline copy',p)
        for ext in ['mid','musicxml']:
            check(len([n for n in names if n.endswith('.'+ext)])==70,'exchange inventory',ext)
        log('Offline player validated,',len(names),'files.')

def main():
    global DETAIL
    tasks={f.__name__:f for f in (notation,pages,changes,counterpoint,albums,audio,loose_leaf,archive)}
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--details',action='store_true')
    parser.add_argument('sections',nargs='*',metavar='SECTION',help=', '.join(tasks))
    args=parser.parse_args()
    DETAIL=args.details
    for name in args.sections or tasks:
        if name not in tasks:parser.error('unknown section '+name)
        tasks[name]()

if __name__=='__main__':
    main()
