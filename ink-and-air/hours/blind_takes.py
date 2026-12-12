"""Read two written texts through one set of hands at the grand.

The reference is the published Hours performance. A slot in its control
track belongs to a voice at a written time. Both scores inherit those same
slots, including the rubato, articulation, pedal, touch, and tuning model.
No velocity, gate, tuning or expressive time is read from the comparison
manuscript. A note inserted between existing slots borrows the line's touch.
"""
from house import *
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import copy
from passages import PASSAGES, EXTRA

HALL=Path(os.environ.get('HALL',OUT/'comparison')).resolve()
CODES=PAIRS+['08f','stay','25f','26f','27f','28f','29f']

def source(k):
    if k in EXTRA:
        from variants import earlier
        return earlier(k)
    import session
    return session.piece(k)[0]

def notes(s):
    return sorted((i,round(x['t'],5),x['p'],round(x['d'],5))
                  for i,v in enumerate(s['voices']) for x in v['events'])

def written(row):
    return (row[9],round(row[10],5),row[2],round(row[12],5))

def apply(track,score,first,last):
    """The reference text must be a fixed point of this operation."""
    from grand import seconds
    rows=track['notes']
    byvoice={}
    for row in rows:byvoice.setdefault(row[9],{})[round(row[10],5)]=row
    assert sum(map(len,byvoice.values()))==len(rows)
    # A pitch on the moving temperaments of IX and XXIII uses the nearest
    # occurrence of that key in the same tuning field.
    def tuning(i,q,pitch):
        candidates=[n for n in rows if n[2]%12==pitch%12]
        if not candidates:
            from render_music import temperament_offsets
            return temperament_offsets('bach-lehman')[pitch%12]
        def distance(n):
            return abs(q-n[10])+(n[9]!=i)*.25+abs(n[2]-pitch)*.001
        return min(candidates,key=distance)[4]
    def at(i,q,pitch,d):
        line=byvoice.get(i,{})
        src=line.get(q)
        if src is None:
            src=min(line.values() or rows,key=lambda n:abs(q-n[10]))
            if abs(src[10]-q)>3:
                src=min(rows,key=lambda n:abs(q-n[10])+.02*abs(pitch-n[2]))
        n=list(src)
        if written(src)==(i,q,pitch,d):return n
        if q!=src[10] or d!=src[12]:
            hold=seconds(src[10]+src[12],track)-seconds(src[10],track)
            gate=max(.50,min(1.06,(src[1]-src[0])/max(.015,hold)))
            delay=max(-.022,min(.022,src[0]-seconds(src[10],track)))
            if q!=src[10]:n[0]=max(0,seconds(q,track)+delay)
            n[1]=n[0]+max(.035,(seconds(q+d,track)-seconds(q,track))*gate)
        if pitch!=src[2] or q!=src[10]:n[4]=tuning(i,q,pitch)
        n[2],n[9],n[10],n[12]=pitch,i,q,d
        return n
    # Keep the reference lead-in on both sides. If a note is tied across
    # the cut, walk back to a common boundary so its attack survives.
    text=notes(score)
    start=first
    while True:
        prior=[q for _,q,_,d in text+list(map(written,rows)) if q<start<q+d-1e-6]
        if not prior:break
        start=min(prior)
    new=[at(*n) for n in text if start<=n[1]<last]
    new.extend(n for n in rows if not start<=n[10]<last)
    a=copy.deepcopy(track)
    a['notes']=sorted(new)
    return a

def prepare(k):
    _,first,last,_=next(x for x in PASSAGES if x[0]==k)
    track=data('performances',k)
    ref=data('scores',k)
    alt=source(k)
    assert sorted(track['notes'])==apply(track,ref,first,last)['notes'],(k,'fixed point')
    result=apply(track,alt,first,last)
    assert {x:y for x,y in result.items() if x!='notes'}=={x:y for x,y in track.items() if x!='notes'}
    def excerpt(rows):return Counter(n for n in rows if first<=n[1]<last)
    before=excerpt(notes(alt))
    after=excerpt(notes(ref))
    assert before==excerpt(map(written,result['notes'])) and before!=after,(k,'score')
    def keys(seq):return Counter(n[1:] for n in seq.elements())
    assert keys(before)!=keys(after),(k,'only a voice assignment changed')
    # Every event common to the texts retains its precise performance row.
    shared=before&after
    def same(a):return sorted(n for n in a['notes'] if written(n) in shared)
    assert same(track)==same(result),(k,'control mismatch')
    assert all(0<=r[0]<r[1]<=track['seconds'] for r in result['notes']),k
    return result

def render(k):
    a=prepare(k)
    import sound
    out=HALL/'performances'/(k+'.json')
    dest=HALL/'audio'/(k+'-P.flac')
    if not out.exists() or json.loads(out.read_text())!=json.loads(json.dumps(a)):
        put(out,a)
    if not dest.exists() or dest.stat().st_mtime<max(out.stat().st_mtime,Path(sound.__file__).stat().st_mtime):
        sound.make(k,'P',performance=a,folder=dest.parent)

if __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ.get('JOBS',1))) as pool:
        list(pool.map(render,sys.argv[1:] or CODES))
