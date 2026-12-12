"""Compile the two listening rooms and the concert editions."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,shutil,subprocess as sp,tempfile,zipfile
import paths,session as s
from ui import page

sampler=[f'{i:02}{k}' for i in (4,17,18,19,22) for k in 'pf']
names={
'01':'The borrowed hands|The ladder', '02':'Five against four|The delayed step',
'04':'The unanswered cadence|The cross', '07':'Wachet auf|The quarrel',
'08':'The falling figure|Four voices', '11':'Two knocks|The last lesson',
'13':'Aria|Six canons', '15':'The pipes|The four lines',
'17':'The lullaby|The father', '18':'Knocking|Four watches',
'19':'Sarabande|The ball', '21':'Arioso|The last horn',
'22':'Sarabande|The mirror', '24':'Through the keys|The twenty-five'}
keys='C C C♯ C♯ D D E♭ E♭ E E F F F♯ F♯ G G A♭ G♯ A A B♭ B♭ B B'.split()
credit='In tempo  ·  The Well-Tempered clAIvier'
# Correspondence in quarters, including the end of each score. Some of
# these are formal parallels across entirely different metres or melodies.
landmarks={
'01p':([0,16,64,92,144,192,208,224],[0,16,68,108,148,196,212,228]),
'01f':([0,70,91,133,163,172,208],[0,70,83,125,143,152,180]),
'02p':([0,92,104,128,140,152],[0,92,96,108,116,128]),
'02f':([0,32,48,64,96,112,128,140,145,176],[0,32,40,56,80,96,104,116,120,144]),
'04p':([0,24,48,72,102,114,123],[0,24,54,78,99,105,114]),
'04f':([0,36,48,60,75,87,105,123,132,153],[0,36,48,57,75,87,102,120,138,150]),
'07f':([0,168,197,200],[0,168,181,184]),
'11p':([0,30,69,99,120],[0,30,66,96,126]),
'18f':([0,282,300,324],[0,282,288,312]),
'19p':([0,75],[0,88]),'21p':([0,92],[0,48]),
'22p':([0,15,36,60,72,78,84,99],[0,20,32,48,56,60,68,80]),
'22f':([0,128,168,200,336],[0,128,136,168,272]),
'24f':([0,249,276],[0,249,252])}
def item(dest,k):
    p=s.read(dest,k)
    take=dict(score=p,takes={'Grand':'audio/'+k+'.mp3'})
    if k in s.featured:
        first=json.loads((dest/'before'/(k+'.json')).read_text())
        take['takes']['Viols']='audio/'+k+'-viols.mp3'
        take['focus']=[f'focus/{k}-{i}.mp3'for i in range(len(p['voices']))]
        versions={'Revised':take}
        assert p['end']==first['end']
        if k=='eight':
            sub='E♭ minor · Three voices'
            foot='As long as you stay  ·  After Fugue VIII and J. S. Bach, BWV 853'
            pulse=s.read(dest,'pulse')
            assert pulse['clock']==p['clock']
            assert [(x[10],x[2],x[9],x[-1])for x in sorted(pulse['notes'],key=lambda n:(n[10],n[9]))]==[(x[10],x[2],x[9],x[-1])for x in sorted(first['notes'],key=lambda n:(n[10],n[9]))]
            versions['Pulse']=dict(score=pulse,takes={'Grand':'audio/pulse.mp3'})
            spots=[(45,'m. 16'),(78,'m. 27'),(108,'m. 37')]
            first['cues']=p['cues']
        else:
            sub='C minor · Five voices'
            foot='Before XXIV  ·  After the first fugue of The Well-Tempered clAIvier'
            spots=[(77,'First try'),(119,'Second try'),(134,'Ascent')]
        versions['First']=dict(score=first,takes={'Grand':'before/'+k+'.mp3'})
        return dict(title=s.titles[k],subtitle=sub,credit=foot,versions=versions,listen=spots,
                    group='The cycle' if k=='eight' else 'Before XXIV')
    n=int(k[:2])-1
    if n>=24:
        sub=['Canon in contrary motion','Tempo canon','Contrapunctus','A circular fugue','After I and XXI'][n-24]
        group='Five encores'
    else:
        sub=keys[n]+(' minor'if n%2 else ' major')
        if k[:2] in names and k!='08f':
            sub+=' · '+names[k[:2]].split('|')[k[-1]=='f']
        group='Alternative' if k=='08f' else 'The cycle'
    if k in s.revised:
        before=json.loads((dest/'before'/(k+'.json')).read_text())
        assert k in landmarks or p['end']==before['end']
        a,b=landmarks.get(k,([0,p['end']],[0,before['end']]))
        take['anchors']=a
        first=dict(score=before,takes={'Grand':'before/'+k+'.mp3'},anchors=b,subtitle=sub.split(' · ')[0]+' · Cantabile')
        if k in ('19p','21p'):
            first['description']='Earlier prelude · Relative position'
            take['description']='New prelude · Relative position'
        take=dict(versions={'Revised':take,'First':first})
    return dict(title=s.titles[k],subtitle=sub,group=group,credit=credit,finish=k in ('24f','29f'),**take)

def rooms(dest):
    tracks={k:item(dest,k)for k in s.sequence}
    page.build(list(tracks.values()),dest/'index.html')
    portable=page.build([dict(tracks[k],group='Two readings')for k in s.featured],dest/'In-Tempo.html',True)
    portable.replace(dest.parent/portable.name)
    return tracks

def verify(dest,tracks):
    checks={}
    for code,track in tracks.items():
        for v in track.get('versions',{'':track}).values():
            for path in list(v['takes'].values())+v.get('focus',[]):
                checks[dest/path]=v['score']['seconds']
    for k in s.sequence+['pulse']:
        a=s.read(dest,k)
        if k in s.featured:checks[dest/'lossless'/(k+'.flac')]=a['seconds']
        for ext in ('.mid','.musicxml'):
            assert (dest/'scores'/(k+ext)).stat().st_size>50
        s.notation.verify_xml(dest/'scores'/(k+'.musicxml'),a)
        s.notation.verify_midi(dest/'scores'/(k+'.mid'),a)
    assert len(tracks)==55 and len(checks)==70+len(s.revised),(len(tracks),len(checks))
    with ThreadPoolExecutor(5)as pool:list(pool.map(s.check_track,checks.items()))
    print('Verified',len(checks),'recordings and',len(s.sequence)+1,'pairs of score files.')

def playlist(dest,filename,order):
    rows=['#EXTM3U']
    for k in order:
        rows.extend([f"#EXTINF:{round(s.read(dest,k)['seconds'])},{s.titles[k]}",'audio/'+k+'.mp3'])
    (dest/filename).write_text('\n'.join(rows)+'\n',encoding='utf8')

def selection(dest):
    # Copy MP3 frames without a second generation of lossy encoding.
    out=dest.parent/'Five-Pairs.mp3'
    with tempfile.TemporaryDirectory() as tmp:
        m=Path(tmp)/'chapters'
        tracklist=Path(tmp)/'order'
        meta=[';FFMETADATA1','title=Five pairs · IV, XVII, XVIII, XIX, XXII',
              'album=Cantabile II · In tempo','artist=The Well-Tempered clAIvier',
              'comment=Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0']
        inputs=[]
        t=0
        for code in sampler:
            file=(dest/'audio'/(code+'.mp3')).resolve()
            dur=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',file]))
            inputs.append("file '"+str(file).replace("'","'\\''")+"'")
            print(f'{int(t//60)}:{int(t%60):02} {s.titles[code]}')
            meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(t*1000)),
                        'END='+str(round((t+dur)*1000)),'title='+s.titles[code]])
            t+=dur
        tracklist.write_text('\n'.join(inputs)+'\n')
        m.write_text('\n'.join(meta)+'\n',encoding='utf8')
        sp.run(['ffmpeg','-y','-nostdin','-v','error','-f','concat','-safe','0','-i',tracklist,
                '-i',m,'-map','0:a','-map_metadata','1','-map_chapters','1','-c:a','copy',out],check=True)
        s.check_track((out,t))

def tag(pair):
    # Use stream copy to retain the encoded samples and gapless information.
    path,collection=pair
    with tempfile.TemporaryDirectory(dir=path.parent)as tmp:
        out=Path(tmp)/path.name
        sp.run(['ffmpeg','-nostdin','-v','error','-i',path,'-map','0:a','-c:a','copy',
                '-metadata','album='+collection,out],check=True)
        out.replace(path)

def label(dest):
    jobs=[(path,'Cantabile II · In tempo')for d in ('audio','lossless') for path in (dest/d).iterdir()
          if path.suffix in ('.mp3','.flac')]
    jobs.extend((path,'Cantabile II · Study recordings')for path in (dest/'focus').glob('*.mp3'))
    with ThreadPoolExecutor(4)as pool:list(pool.map(tag,jobs))

def finish(dest):
    label(dest)
    tracks=rooms(dest)
    verify(dest,tracks)
    for name,k in [('VIII-In-Tempo','eight'),('Five-Windows-II','stay')]:
        shutil.copyfile(dest/'audio'/(k+'.mp3'),dest.parent/(name+'.mp3'))
    selection(dest)
    playlist(dest,'Concert.m3u8',s.concert)
    playlist(dest,'Five-Pairs.m3u8',sampler)
    playlist(dest,'Encores.m3u8',s.sequence[49:54])
    shutil.copyfile(paths.BOOK/'code/CREDITS.txt',dest/'CREDITS.txt')
    shutil.copyfile(paths.HERE/'LISTEN.md',dest/'LISTEN.md')
    target=dest.parent/'In-Tempo.zip'
    with zipfile.ZipFile(target,'w')as archive:
        for f in sorted(dest.rglob('*')):
            if f.is_file() and not f.name.startswith('.'):
                method=zipfile.ZIP_STORED if f.suffix in ('.flac','.mp3') else zipfile.ZIP_DEFLATED
                archive.write(f,'In-Tempo/'+f.relative_to(dest).as_posix(),method)
    with zipfile.ZipFile(target)as archive:
        assert archive.testzip() is None and 'In-Tempo/index.html' in archive.namelist()
    for group in (s.concert,s.sequence):
        print(len(group),'tracks,',round(sum(s.read(dest,k)['seconds']for k in group),2),'seconds,',
              sum(len(s.read(dest,k)['notes'])for k in group),'written attacks')
