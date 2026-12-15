"""The Long Day. The first two books use the piano, temperament and hands
of the third. The Last Watch can also be built and heard on its own.
"""
from pathlib import Path
import os, sys
from importlib import import_module
HERE=Path(__file__).resolve().parent
os.environ.setdefault('WATCH',str(HERE/'edition'))
sys.path.insert(0,str(HERE.parent/'third'))
import recital as r
sys.path.insert(0,str(HERE))
OUT,WEB,BANK,data=r.OUT,r.WEB,r.BANK,r.data
TITLE='The Long Day'
BOOKS=['The first call','At the meridian','The last watch']
RANGES=['I – VIII','IX – XVI','XVII – XXIV']
CODES=[f'{i:02d}{kind}' for i in range(1,25) for kind in 'pf']
SPELLINGS={
    '01':{10:'bes',8:'gis',6:'fis'},
    '02':{1:'des',6:'fis',11:'b',4:'e'},
    '03':{0:'bis',5:'eis',7:'fisis',2:'cisis',9:'gisis',11:'b'},
    '04':{0:'bis',2:'d',5:'eis',7:'fisis',10:'ais'},
    '05':{1:'cis',3:'dis',6:'fis',8:'gis',10:'ais'},
    '06':{1:'cis',3:'ees',6:'fis',8:'gis',10:'bes'},
    '07':{1:'des',3:'ees',6:'fis',8:'aes',10:'bes',11:'b'},
    '08':{1:'des',3:'ees',4:'fes',6:'ges',8:'aes',9:'a',10:'bes',11:'ces'},
    '09':{0:'bis',5:'eis',7:'fisis'},
    '10':{3:'dis',6:'fis',8:'gis',10:'ais'},
    '11':{1:'cis',3:'ees',6:'fis',8:'gis',10:'bes'},
    '12':{1:'des',3:'ees',4:'e',6:'ges',8:'aes',10:'bes',11:'b'},
    '13':{0:'bis',5:'eis',7:'fisis',2:'cisis',9:'gisis'},
    '14':{0:'bis',5:'eis',7:'fisis'},
    '15':{6:'fis',10:'bes',8:'gis',3:'dis'},
    '16':{1:'cis',3:'ees',6:'fis',8:'aes',10:'bes',11:'b'}
}
def spell(k,s):
    for i,v in enumerate(s['voices']):
        for e in v['events']:
            pc=e['p']%12
            name=SPELLINGS[k[:2]].get(pc)
            if k=='02f' and i==0 and pc==6 and e['t']==80.5:name='ges'
            if name:
                semis='c d ef g a b'.index(name[0])+name[1:].count('is')-name[1:].count('es')
                assert semis%12==pc,(k,e,name)
                e['spell']=name

def new(k):
    n=int(k[:2])
    if n>=17:return r.new(k)
    module=import_module(r.ROMAN[n-1].lower())
    w=module.build()[int(k[-1]=='f')]
    return dict(w,spell=spell)

def save(k):
    if int(k[:2])>=17:r.save(k)
    else:r.save(k,piece=new(k),edition=TITLE)

if __name__=='__main__':
    for key in sys.argv[1:] or CODES:save(key)
