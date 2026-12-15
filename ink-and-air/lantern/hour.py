"""The secret movement. A wind-up toy, heard by four viols."""
from music import *
import consort,subprocess as sp,tempfile
from record import save,scale,out,rms
import xml.etree.ElementTree as ET

def after():
    s,bars=manuscript('chime.txt')
    # Put the middle parts in their rather more usual order.
    s['voices'][1],s['voices'][2]=s['voices'][2],s['voices'][1]
    for w,name in zip(s['voices'],('Treble','Alto','Tenor','Bass')):w['name']=name
    s['metadata'].update(key='D',mode='major',score_layout={},tempo_text='Adagio',bpm=54,subtitle='The Thirteenth Hour')
    a=play(s,bars,[(1,54,59,49,46,49),(4,55,65,55,48,53),(6,54,62,53,54,49),
                   (8,53,57,48,49,47),(9,53,52,47,48,44),(11,54,69,57,56,57),
                   (12,52,61,54,50,53),(13,47,51,43,45,46),(14,41,40,40,40,40)])
    for n in a['notes']:
        q,d=n[10],n[12]
        n[1]=round(min(a['scoreTime'],n[0]+.993*(a['clock'][int(2*(q+d))]-a['clock'][int(2*q)])),6)
    a['seconds']+=.8
    return s,a
if __name__=='__main__':
    s,a=after()
    print(len(a['notes']),a['seconds'],flush=True)
    (out/'hour.json').write_text(json.dumps(a,separators=(',',':')))
    xml=out/'Thirteenth-Hour.musicxml'
    notation.engrave(s,xml,a)
    doc=ET.parse(xml)
    notation.mark_score(doc,a,False)
    doc.write(xml,encoding='utf-8',xml_declaration=True)
    sig=notation.verify_xml(xml,a)
    mid=xml.with_suffix('.mid')
    notation.write_midi(mid,a,sig)
    notation.verify_midi(mid,a)
    save(scale(instrument().render(a),.071),'Chorale','The Thirteenth Hour · Piano')
    with tempfile.TemporaryDirectory()as temp:
        exe=Path(temp)/'bow'
        sp.run(['g++','-std=c++17','-O3','-ffast-math',HERE.parent/'cantabile/code/bow.cpp','-o',exe],check=True)
        y=scale(consort.render(a,exe,wet=.39,rt=2.96,veil=.94),.075)
        y*=min(.899/abs(y).max(),1.0)
        save(y,'The-Thirteenth-Hour','The Thirteenth Hour · Viols')
        save(y,'The-Thirteenth-Hour','The Thirteenth Hour · Viols','wav')
