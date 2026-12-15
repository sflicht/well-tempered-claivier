"""Check the musical claims without a sample bank or audio build."""
from collections import Counter
import session as book
from album import landmarks

def written(a):
    return Counter((x[9],x[10],x[2],x[12]) for x in a['notes'])

def at(a,t):
    return {x[9]:x[2]for x in a['notes'] if x[10]<=t<x[10]+x[12]}

def parallels(a,lo,hi):
    """Literal parallel perfect intervals on successive attack slices."""
    last={}
    for q in sorted({x[10] for x in a['notes'] if lo<=x[10]<hi}):
        curr=at(a,q)
        for i in curr.keys() & last.keys():
            for j in curr.keys() & last.keys():
                if j<=i or curr[i]==last[i]:continue
                distance=curr[i]-curr[j]
                if distance==last[i]-last[j] and abs(distance)%12 in (0,7):
                    yield q,i,j
        last=curr

def main():
    assert len(book.concert)==49 and book.concert[-3:]==['stay','24p','24f']
    assert len(book.sequence)==len(set(book.sequence))==55
    assert len(book.revised)==27
    for code in book.master.cycle:
        first=book.reading.play(book.performance.compile_score(code,'air'))
        a=book.piece(code)[1]
        assert (written(first)!=written(a))==(code in book.revised),code
        if code in landmarks:
            x,y=landmarks[code]
            assert len(x)==len(y) and x[0]==y[0]==0
            assert x[-1]==a['end'] and y[-1]==first['end']
            for v in (x,y):assert all(l<r for l,r in zip(v,v[1:])),code
        else:
            assert a['end']==first['end'],code
    first=book.eight.perform(book.eight.score())
    pulse=book.piece('pulse')[1]
    new=book.piece('eight')[1]
    assert written(pulse)==written(first) and new['clock']==pulse['clock']
    assert written(new)!=written(first)
    changed=set(written(new)) ^ set(written(first))
    assert all(45<=q<57 or 78<=q<87 for i,q,p,d in changed),changed
    for q,delay,third in [(81,.5,3),(82,.25,3),(83,.5,4),(84,.5,3)]:
        x,y=at(new,q),at(new,q+delay)
        assert x[2]==y[2] and (x[1]-x[2])%12==5 and (y[1]-y[2])%12==third
    w=book.piece('stay')[1]
    assert [(n[9],n[10],n[2])for n in w['notes']if n[2]>=84]==[(0,144,84)]
    assert at(w,144)[4]==37
    assert not any(n[9]==0 and 93<=n[10]<134 for n in w['notes'])
    for k,l,r in [('eight',45,57),('eight',78,87),('stay',78,160),('08p',108,126),
                  ('15p',72,96),('15f',168,192),('24f',251,276)]:
        bad=list(parallels(book.piece(k)[1],l,r))
        assert not bad,(k,bad)
    print('Verified the two readings of VIII against Pulse, the arc of Five Windows,')
    print('the rewritten passages, all edition boundaries and the comparison landmarks.')

if __name__=='__main__':main()
