"""The last swallow · a canon at the lower octave, at two bars."""
from river import OUT, W, marks, store

# Durations count in eighths. Two calls, a reply, and the climb into B.
# After bar 25 the leader falls silent. The answer has two bars to go.
song = """
B4/2 C#5 B4 E5/2
G#5/3 F#5 E5 D#5
E5/2 A5/2 G#5 F#5
E5/2 D#5/2 C#5 B4
C#5/3 B4 E5/2
G#5/2 F#5/2 E5 D#5
E5 F#5 G#5 E5 A5/2
B5/2 A5/2 G#5 F#5

G#5/2 A5 G#5 F#5/2
F#5/2 D#5/3 E5
E5/2 D#5/2 B4 A#4
B4 C#5 D#5 E5 F#5 G#5
G#5/2 F#5 E5 D#5/2
D#5 E5 F#5 G#5 A5 F#5
B5/2 A5 G#5 F#5 E5
F#5/2 E5/2 D#5/2

E5/2 C#5/2 B4/2
A4/2 G#4/2 F#4/2
B4/2 C#5 B4 E5/2
C#5/2 B4/2 A4/2
G#4/2 A4/2 B4/2
A4/2 G#4/2 F#4/2
B4/2 C#5/2 D#5/2
E5/3 F#5 E5 D#5
E5/4 R/2
R/6
R/6
"""
ground = """
E3/2 G#3/3 F#3
E3/2 D#3/2 C#3 B2
G#3/2 F#3/2 E3/2
C#3/2 B2/2 C#3/2
A2/3 B2 C#3/2
E3/2 B2/2 C#3/2
A2/2 E3/2 C#3/2
E3/2 F#3/2 G#3/2

E3/2 C#3/2 D#3/2
B2/2 F#3/2 B2/2
E3/2 F#3/2 D#3/2
B2/2 B3/4
G#3/2 B3/2 F#3/2
B2/2 F#3/2 D#3/2
E3/2 A2/2 B2/2
B2/2 C#3/2 B2/2

G#3/2 E3/2 D#3/2
D#3/2 E3/2 F#3/2
G#3/2 A3/2 E3 B2
F#2/2 G#2/2 D#3/2
G#3/2 C#3/2 G#3/2
F#3/2 G#3/2 D#3/2
G#2/2 F#2/2 B2/2
C#3/2 E3/2 B2/2
G#3/2 F#3/2 B2/2
C#3/2 A2/2 B2/2
E3/6
"""
def parse(s):
    return [' '.join(p+':'+str(2*int(d or '1')) for p,_,d in [t.partition('/')for t in bar.split()])for bar in s.splitlines()if bar.strip()]
def score():
    s=parse(song)
    a=['R:12']*2+[W.transpose(bar,-12,-7) for bar in s[:25]]
    b=parse(ground)
    names=['Treble','Echo','Bass']
    rows=dict(zip(names,[s,a,b]))
    m=dict(title='The Well-Tempered clAIvier',subtitle='The last swallow',meter=[3,4],key='E',mode='major',bpm=74,
           composer='OpenAI Codex for Sam',tempo_text='Grazioso, in tre',markers=marks(3,[(1,'Canone alla ottava'),(9,'Dolce'),(17,'Ritorno')]))
    x=W.build_score(OUT/'after.json',m,[(n,n[0],c,v)for n,c,v in zip(names,['treble','treble','bass'],[60,56,50])],rows)
    return store('after',x)
if __name__=='__main__':score()
