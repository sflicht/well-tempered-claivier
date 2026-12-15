"""Read the scores, bound edition and final media back from disk."""
import base64, json, re, subprocess as sp, zipfile
import fitz
import numpy as np
from music import manuscript, play, notation, R
from hour import after
from package import out, sources

def stream(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',file]))

def samples(file):
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',file,'-vn','-f','f32le','-'])
    info=stream(file)['streams'][0]
    assert int(info['sample_rate'])==R
    y=np.frombuffer(raw,'<f4').reshape((-1,info['channels']))
    assert np.isfinite(y).all() and .04<np.max(abs(y))<1, file
    return y

def check():
    main=play(*manuscript())
    _,hour=after()
    for p,name,fn,count in [(main,'timing','Lantern',1090),(hour,'hour','Thirteenth-Hour',152)]:
        assert p==json.loads((out/(name+'.json')).read_text())
        assert len(p['notes'])==count
        assert np.all(np.diff(p['clock'])>0)
        notation.verify_xml(out/(fn+'.musicxml'),p)
        notation.verify_midi(out/(fn+'.mid'),p)
        print(p['title'],count,'notes')
    # Four complete statements of the spring, two bars apart.
    for j,v in enumerate([2,3,0,1]):
        q=96+6*j
        pitches=[n[2] for n in main['notes'] if n[9]==v and q<=n[10]<q+3]
        assert list(np.diff(pitches))==[-5,5,3,-1,-2],pitches
    assert all(n[9]<2 for n in main['notes'] if 144<=n[10]<156)
    assert [n[2] for n in hour['notes'] if n[9]==0][:6]==[74,69,74,78,76,74]
    for title,pages in [('The-Clock-and-the-Moth',11),('The-Thirteenth-Hour',1)]:
        with fitz.open(out/(title+'.pdf')) as pdf:
            assert len(pdf)==pages
            if pages>1:assert all(0<=link['page']<pages for link in pdf[1].get_links())
    room=(out/'Lantern.html').read_text(encoding='utf8')
    assert not re.search('%[A-Z]+%',room)
    shelf=json.loads(room.split('id="assets">')[1].split('</script>')[0])
    assert set(shelf)==set(sources)
    for name in sources:
        file=out/(name+'.mp3')
        assert base64.b64decode(shelf.pop(name))==file.read_bytes()
        audio=samples(file)
        short=name in ['The-Thirteenth-Hour','Chorale'] or name.startswith(('near-h','near-v'))
        assert audio.shape==(round(R*(hour if short else main)['seconds']),1 if name.startswith('near-') else 2),name
        del audio
    # The assembled stereo music should null to within the MP3 coding error.
    moth=samples(out/'moth.mp3')
    for stem,mix in [('quill','The-Clock-and-the-Moth'),('clock','Two-Grands')]:
        take=samples(out/(mix+'.mp3'))
        delta=take-moth-samples(out/(stem+'.mp3'))
        residual=10*np.log10(np.mean(delta**2)/np.mean(take**2))
        print(mix,round(float(residual),2),'dB residual')
        assert residual < -25
    del take, moth, delta
    total=main['seconds']+hour['seconds']
    file=out/'Lantern.mp4'
    v=stream(file)
    assert abs(float(v['chapters'][1]['start_time'])-main['seconds'])<.001
    assert all(abs(float(s['duration'])-total)<1/24 for s in v['streams'])
    assert int(v['streams'][0]['nb_frames'])==int(np.ceil(total*24))
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',file,'-f','null','-'],check=True)
    assert abs(len(samples(out/'Lantern.mp3'))/R-total)<1/R
    with zipfile.ZipFile(out/'Lantern-Edition.zip') as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(set(z.namelist()))
        assert z.read('Lantern/Lantern.html')==room.encode('utf8')
    print('Verified both scores, MIDI, player, isolated lines, film, audio and archive.')

if __name__=='__main__':check()
