"""Three joins. All durations in insert() count eighths."""
from interpret import insert,cue

def change(code,s):
    if code=='08p':
        # The compound beat already moves at the speed of the next subject.
        # Let the figure slow down until we can hear what it has been singing.
        insert(s,0,108,114,'eb5/3 gb5/2 f5 eb5/3 cb5/2 ab4',61)
        insert(s,1,108,114,'cb4 eb4 gb4 eb4 bb3 gb3 ab3 cb4 eb4 ab4 gb4 eb4',46,.942)
        insert(s,0,114,120,'ab4/2 gb4 f4/2 eb4 d4 f4 bb4 ab4 gb4 f4',56)
        insert(s,1,114,120,'d4 f4 eb4 d4 bb3 c4 bb3/3 d4/3',46)
        insert(s,0,120,126,'eb4/2 bb4/2 cb5!/3 bb4 ab4 gb4 f4 d4',54)
        insert(s,1,120,126,'gb3 bb3 gb3 f3/3 eb3/3 -/3',44)
        insert(s,2,120,126,'eb2/3 d3/3 cb3/3 bb2/2 -',47)
        cue(s,108,'The figure slows')
        cue(s,120,'The fifth')
    if code=='15p':
        # Slip from the piffero to the zampogna on the same note.
        insert(s,0,72,84,'-/3 d5/3 g5!/1.5 f#5/0.5 e5 f#5 d5 e5/0.5 f#5/0.5 g5/3 e5/2 d5 c5/3 b4/2 a4',58)
        insert(s,1,72,84,'g4/3 f#4/2 a4 b4 g4 b4 a4 f#4 a4 e4 g4 b4 c5 g4 f#4 e4 g4 e4 d4 g4 d4',54,.936)
        insert(s,2,72,84,'g2/3 d3/3 g2/3 d3/3 e3/3 c3/3 a2/3 b2/3',47,.89)
        insert(s,0,84,96,'g4/3 b4/2 c5 d5/3 g5/2 f#5 e5/3 d5/2 c#5 d5/6',57)
        insert(s,1,84,96,'-/2 d4 g4/1.5 f#4/0.5 e4 f#4 d4 e4/0.5 f#4/0.5 g4/3 a4 g4 e4 a4 g4 e4 f#4/5 -',50)
        insert(s,2,84,96,'c3/3 g2/3 b2/3 e3/3 c#3/3 a2/3 d3/6',45,.96)
        cue(s,72,'The pipes exchange their song')
    if code=='15f':
        # Give the four lines their original places of entry. The drone
        # remembers the prelude before taking its own turn with the hymn.
        insert(s,3,168,174,'-/2 g3 d3 e3/2 c3 g3 a3 b3 c4 a3',46,.889)
        insert(s,2,169,177,'g4/3 f#4 g4/2 f#4/2 d4/3 c4 d4/3 c4',56)
        insert(s,1,168,176,'b4/4 e5/3 f#5 e5/3 c5 d5/4',64)
        insert(s,0,173,180,'c6/2 b5/3 g5 a5/3 f#5 b5/4',62)
        insert(s,3,174,180,'g3/3 a3 f#3/3 d3 e3/3 f#3',55,.946)
        insert(s,2,177,184,'b3/3 c4 d4/3 e4 c4/3 a3 b3/2',53)
        insert(s,1,176,184,'f#5/4 g5/3 f#5 e5/3 c5 d5/4',59)
        insert(s,3,180,188,'d3/3 e3 d3/5 c3 b2/1.5 a2/2.5 d3/2',54)
        insert(s,0,180,192,'g5/3 f#5 a5/3 f#5 b5/4 c6!/6 b5/6',65)
        insert(s,2,184,192,'-/2 g4/1.5 f#4/0.5 e4 f#4 d4 e4/0.5 d4/0.5 d4/2 b3/2 d4/2 b3/2',55)
        cue(s,168,'The pipes among the four lines')
    if code=='24p':
        # Answer the open fifth. Keep all 24 quotations intact.
        insert(s,0,0,2,'g4/2 - b4',49)
        cue(s,0,'The open fifth · C major')
    if code=='24f':
        # The top and bottom of the chromatic wedge have become one B.
        # Don't take a breath here. Its upper note begins VIII, its lower
        # note sets a second subject moving a bar and a half later.
        insert(s,7,251,260,'b4/4 f#5/2 g5!/3 f#5 e5 d5 c#5 a#4 b4/2 f#4/2',51)
        insert(s,24,251,260,'b2/2 b3/2 a#3/2 b3/2 e3/2 f#3 g3 e3 f#3 b2/4',47)
        insert(s,15,252,259,'d4/3 c#4 d4/3 b3 a#3 b3 g3 f#3 d4/2',43)
        insert(s,7,260,268,'b4/3 c#5 d5 b4 f#5/2 g5!/3 f#5 e5/3 d5',55)
        insert(s,24,260,268,'g3/2 f#3/2 e3/2 d3/2 e3/2 a#2/2 b2/2 g2/2',46)
        insert(s,15,260,268,'d4/3 a3 g3/2 a3 b3/2 c#4/3 d4 e4 f#4 g4',44)
        insert(s,7,268,276,'c#5/3 b4 a#4/2 b4 c#5 b4/8',49)
        insert(s,15,268,273,'g4/3 f#4 e4/2 d4 e4 d#4/2',40)
        insert(s,24,268,276,'e3/2 f#3/6 b2/8',44)
        s['subject_entries'].extend([dict(voice=7,t=q,label=name) for q,name in
                                    [(251,'The fifth of VIII'),(259,'Five Windows')]])
        cue(s,251,'A voice from VIII')
        cue(s,259,'The open window')
        cue(s,264,'The falling semitone of I')
