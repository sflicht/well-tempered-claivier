"""La porta stretta. The last two voices meet again a semitone higher."""
from pathlib import Path
import json
names=['Treble','Companion','Postilion','Ground']
voices=[{'name':n,'events':[]} for n in names]
def line(i,q,text,v=67):
    # Scientific pitches in semitones, duration in eighths. Ties are single spans.
    start=q
    unit=.25 if start>=15.5 else .5
    for token in text.split():
        p,_,d=token.partition('/')
        d=int(d or '1')*unit
        if p!='-':
            pitch=int(p)
            voices[i]['events'].append(dict(t=q,p=pitch,d=d,v=int(v+(2 if q%2==0 else -1 if q%.5==0 else 0)),gate=.957))
        q+=d
    assert (q-start)%4==0,(i,start,q,text)
# The horn's 4 6 5 4 over B. C natural interrupts, changing the meaning of the seventh.
line(2,0,'59/2 - 59 66/2 66 66 63/2 59/2 54/4 55/2 - 55 62/2 62 62 59/2 55/2 50/4',53)
line(1,3.5,'66 71/2 73 75 71 78/2 76 75 73 71 70/2 71 -',52)
line(0,11.5,'67 72/2 74 76 72 79/2',56)
line(3,0,'35/8 47/6 45 43 43/8 43/4 47/2 43/2',44)
# First pair. The rhythm of I is stretched across two half-bar answers.
line(0,15.5,'67 72/2 74 76 72 79/2 77 76 74 72 74/2 71 67',66)
line(1,15.75,'52/2 53 50 48/2 52/2 57/2 55/2 53/2 50/2',60)
line(0,19.5,'72/2 71 69 67/2 66 67 69 71 72 74 71/2 69 67',64)
line(1,19.5,'62 67/2 69 71 67 74/2 72 71 69 67 69/2 66 62',64)
# The two lines change register as the bass enters.
line(3,23.5,'43 48/2 50 52 48 55/2 53 52 50 48 50/2 47 43',62)
line(0,23.5,'76 79/2 77 76 74/2 71/2 72/2 76/2 74/2 71/2 72 74 76 72 69/2 72/2 71 69 67 65 64/2 67',66)
line(1,23.5,'60 64 65 67/2 65 64 62/2 60/2 55/2 59/2 55/2 60/2 59 60 65/2 64/2 62/2 59/2 60/2 64',59)
line(3,27.5,'48 48/2 52/2 53/2 45/2 43/2 47/2 48/2 52',58)
# Falling sequence, fourths against suspensions in the treble, then pedal G.
line(0,31.5,'69 72 71 69 72 76/2 74 72 71/2 72 74 67/2 65 64 65 69 72 69 74/2 72 71 72/2 71 69 71/2 67',70)
line(1,31.5,'60 64/2 60/2 57 59 60 57 62 60 59/2 64/2 60/2 57 60 65/2 62 64 65/2 64 62 60/2 62/2 59',64)
line(3,31.5,'45 45/2 48/2 53/2 54/2 55/2 43/2 48/2 46/2 45/2 41/2 42/2 50/2 43/2 47/2 43/2 43',61)
line(2,39.5,'55 60/2 62 64 60 67/2 65 64 62 60 62/2 59 55',66)
line(0,39.5,'67 72/2 71 69 67/2 64/2 65/2 69/2 71/2 74/2 76 74 72 71 69 67 65 64 62/2 65/2 64/2 62',71)
line(3,39.5,'43 48/4 52/2 48/2 41/4 43/4 45/2 40/2 41/2 42/2 43/4 43/2 43',64)
line(1,43.5,'60 64/2 59/2 60/2 57/2 55/2 59/2 60/2 59',61)
# The pedal opens. A last stretto starts in the low register and thins to two.
line(3,47.5,'43 48/2 50 52 48 55/2 53 52 50 48 50/2 47 43',61)
line(1,47.5,'60 64/2 65 67 64 71/2 69 67 65 64 65/2 62 55',61)
line(0,47.5,'67 72/2 74 76 72 79/2 77 76 74 72 74/2 71 67',67)
line(0,51.5,'72/3 71 69 67 65 64 62 65 64 62 60/4',60)
line(1,51.5,'64/3 62 60 59 57 55 53 57 55 53 52/4',57)
line(3,51.5,'48/3 50 52/2 53/2 55/4 48/4',56)
line(0,55.5,'67 72/2 74 76 72 79/2 77 76 74 72 74/2 71 67',51)
line(1,55.5,'- 52/2 53 50 48/2 52/2 57/2 55/2 53/2 50',48)
line(0,59.5,'72/4 71/2 67/2 72/8',44)
line(1,59.5,'48/4 43/4 48/8',44)
# Voice leading after the first reading. The G-major horn changes the old
# D-sharp to D natural. At the end of the cycle B becomes the leading tone of C.
retouch=[
 {19.5:71,20:74,24.75:72,25.75:69,26.25:67,26.75:65,27.25:67,28:69,32.75:77,33.5:69,33.75:67,34.25:69,38.25:74,40.25:67,41.25:72,41.75:69,44.25:67,45.25:69,53.25:74},
 {8:74,8.5:72,9.5:69,16.5:55,17.25:53,18.75:55,24:64,24.25:62,24.75:64,25:60,25.75:60,26.25:60,26.75:62,27.25:59,30.25:62,33:57,33.25:57,34:62,34.25:62,38.25:62,44.25:59,56.5:55,57.25:53,58.75:55},
 {12:55,41.75:60},
 {7.5:42,14:43,27.5:43,37.75:48,45.25:45}
]
for i,w in enumerate(voices):
 for e in w['events']:
    e['p']=retouch[i].get(e['t'],e['p'])
for w in voices:
 for a,b in zip(w['events'],w['events'][1:]):
    if a['t']+a['d']>b['t']:a['d']=b['t']-a['t']
    assert a['d']>0
E=[(0,2,'The posthorn on B'),(3.5,1,'The ladder'),(11.5,0,'A semitone higher'),(15.5,0,'Subject'),(19.5,1,'Answer'),(23.5,3,'The bass'),(31.5,0,'Sequence'),(39.5,2,'The horn remembers I'),(47.5,3,'Three octaves'),(55.5,0,'Two again')]
d=dict(metadata=dict(subtitle='La porta stretta · after I and XXI',composer='New music for Ink & Air, drawing on the clAIvier subjects of Sam and Claude',key='C',mode='major',meter=[4,4],bpm=60,tempo_map=[[0,59],[11.5,65,'ramp'],[15.5,84,'ramp'],[31.5,91,'ramp'],[44,94,'ramp'],[47.5,73,'ramp'],[51.5,74],[55.5,54,'ramp'],[59.5,56],[63.5,35,'ramp']],markers=[dict(t=q,label=s) for q,i,s in E]),voices=voices,subject_entries=[dict(t=q,voice=i,label=s) for q,i,s in E])
Path(__file__).with_name('coda.json').write_text(json.dumps(d,indent=1))
