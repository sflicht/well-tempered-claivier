"""Two parts of IX, played without a break.

The fifth return of E is not allowed to correct itself. Leave the pipe
speaking, and give it a different bass instead.
"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
OUT = HERE / 'edition'
OUT.mkdir(exist_ok=True)
ROOT = HERE.parents[1]
IX = ROOT / 'cycle/09-e-major'
sys.path[:0] = [str(ROOT/'tools'),str(IX)]
import wtclib as W
import prelude as P
import tune_prelude as J
from render_music import temperament_offsets

TEMP=temperament_offsets('bach-lehman')
def marks(n,items):
    return [dict(t=(b-1)*n,label=s) for b,s in items]
def store(name,s):
    (OUT/(name+'.json')).write_text(json.dumps(s,ensure_ascii=False,indent=1))
    return s
def prelude():
    names=P.VOICES
    B=W.Bars(names,(12,8))
    def phrase(*rows):
        for s,a,t,b in zip(*rows):
            B.bar(Soprano=s,Alto=a,Tenor=t,Bass=b)
    # Keep the whole first song. From here each return loses its consequent.
    # Let the alto fall through D sharp before the treble takes its E.
    # The fourth turn will stretch this descent across the bar line.
    phrase(P.TUNE,P.A1[:2]+['E4:4 D#4:2 C#4:6 F#4:12~']+P.A1[3:],P.T1,P.BASS)
    # C sharp, B, A in the tenor leaves the left hand free to
    # play the turn below the soprano's sustained A in bars 11–12.
    phrase(P.TUNE[:4],P.A2,P.T2[:2]+['A3:12 C#4:12','B3:12 A3:12'],P.BASS)
    phrase(P.S3[:4],P.TUNE_LOW,P.T3,P.BASS)
    # Late entrance of the high answer. The duple head of the ricercar
    # sung across the compound beat, in augmentation above the running voice.
    phrase([
        'B4:8 E5:12 D#5:4',
        'C#5:4 B4:4 C#5:4 G#5:6 E5:6~',
        'E5:4 D#5:2 C#5:4 E5:2 A5:12~',
        'A5:6 G#5:4 F#5:2 B5:6 A5:6',
        'G#5:4 F#5:2 E5:4 B5:2 E6:6 D#6:4 C#6:2',
        'C#6:4 B5:2 A5:4 G#5:2 F#5:6 E5:6~',
        'E5:24~','E5:24'],
        [P.e('G#4 F#4 E4 B3 C#4 D#4 G#4 F#4 E4 G#4 A4 B4'),
         P.e('E4 F#4 G#4 E4 D#4 E4 G#4 F#4 E4 G#4 A4 G#4'),
         'A4:6 G#4:4 F#4:2 C#5:4 B4:2 A4:4 F#4:2~',
         'F#4:4 E4:2 D#4:4 E4:2 F#4:6 B4:6',
         'E4:6 G#4:6 E5:6 B4:6',
         'A4:6 C#5:6 A4:6 C#5:6',
         'B4:6 G#4:4 A4:2 B4:6 R:6',
         'R:24'],
        ['E3:6 G#3:6 B3:12','G#3:12 C#4:12','A3:12 F#3:12~','F#3:12 D#4:12',
         'B3:6 G#3:6 B3:12','E4:12 A3:12','G#3:6 E3:6 R:12','R:6 F#3:18'],
        ['E2:12 G#2:12','C#3:24','F#2:12 A2:12','B2:24',
         'E3:12 G#3:12','A3:12 C#3:12','E2:18 R:6','B2:24'])
    for bar in [1,9,13,17]:B.put('Drone',bar,['E2:6 R:18'])
    # Unlike the first three turns there is no dominant at the end of
    # this consequent until the bass B arrives in its original register.
    chart=[]
    for base in [1,9,13,17]:
        for b,beat,h in P.CYCLE_HARMONY:
            if base in (9,13) and b>4:continue
            if base==17 and b>6:continue
            chart.append([6*(base+b-2)+1.5*(beat-1),h])
    chart.extend([[132,'E'],[138,'B7']])
    meta=dict(title='The Well-Tempered clAIvier',subtitle='IX · The sinking bell',
        composer='Claude / Sam · Vespers revision by OpenAI Codex',key='E',mode='major',
        meter=[12,8],bpm=99,tempo_text='Pastorale, con moto',harmony=chart,
        tuning=dict(just_until_q=138,then='bach-lehman'),
        markers=marks(6,[(1,'Pastorale'),(9,'Fiorito'),(13,'In alto'),(17,'Più mosso'),(23,'Sostenuto')]))
    voices=[(n,n[:1],c,v) for n,c,v in zip(names,['treble','treble','bass','bass','bass'],[60,55,51,52,44])]
    s=W.build_score(OUT/'prelude.json',meta,voices,B.bars,
            entries=[(names[i],b,0,label,d) for i,b,label,d in [(0,1,'Song',8),(0,9,'Song',4),(1,13,'Song below',4),(0,17,'The fourth',2)]])
    segs,stats=J.tune(s)
    print('Pitch of E relative to the first E',[(int(t/6+1),round(r-TEMP[4],3))for t,_,pc,_,r,*_ in segs if pc==4])
    assert abs(segs[-1][4]-TEMP[4]+4*J.SYNTONIC)<.0001
    print('Purity',J.purity(s,segs))
    return store('prelude',s)

def fugue():
    s=json.loads((IX/'fugue.json').read_text())
    m=s['metadata']
    m.update(subtitle='IX · Ricercar in circulo',bpm=104,tempo_text='Alla breve, cantando',
        markers=marks(4,[(1,'Ricercar'),(11.5,'Fischer'),(21,'Inversus'),(33,'A due cori'),(48,'Stretto'),(54,'Amen')]))
    # A broken-off answer to the pastorale in the first silence. It drops
    # one scale step at the second hearing, to become the inversion.
    def replace(i,b,n,tokens):
        l=s['voices'][i]
        a=(b-1)*4;z=a+n*4
        kept=[]
        for e in l['events']:
            if e['t']<a:
                e['d']=min(e['d'],a-e['t'])
                kept.append(e)
            elif e['t']>=z:
                kept.append(e)
        ev=W.events_for(W.concat_bars(tokens,(2,2)),(2,2),start_bar=b-1)
        for e in ev:e['v']=57
        assert max(e['t']+e['d']for e in ev)<=z
        l['events']=sorted(kept+ev,key=lambda e:e['t'])
    replace(1,19,2,'G#4:12 R:4 B4:4 C#5:2 B4:4 E5:2 R:4')
    # b33-40. Each partner hears the other's dotted song just before
    # the high and low duos start breaking up.
    replace(1,33,4,'A4:4 B4:2 A4:2 C#5:8~ C#5:4 B4:2 C#5:2 A4:8 F#4:6 G#4:2 A4:4 B4:4 G#4:8 F#4:8')
    replace(2,37,4,'B3:4 C#4:2 B3:2 E4:8~ E4:4 D#4:4 C#4:4 B3:4 E4:4 D#4:8 C#4:4 E4:4 F#4:4 E4:4 C#4:4')
    # The opening song returns at the same pitch,
    # this time in the *inner* voice during the last plagal cadence.
    replace(1,57,2,'B4:4 C#5:2 B4:2 C#5:4 A4:4 B4:16')
    # In the last stretto a literal return to G sharp would give
    # consecutive fifths against the alto. Break the scale at the dominant.
    pivot=next(e for e in s['voices'][2]['events'] if e['t']==199)
    assert pivot['p']==56
    pivot.update(p=59,spell='b')
    for k in ('literal_bars','entry_verification'):s.pop(k,None)
    return store('fugue',s)
if __name__=='__main__':prelude();fugue()
