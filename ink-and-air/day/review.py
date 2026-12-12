"""Counterpoint at the desk. Check directional context around each vertical."""
from itertools import combinations
from importlib import import_module
from day import r
proof=r.proof
def moments(w):
    rows=list(proof.sonorities(w))
    for k,(q,a) in enumerate(rows):
        for i,j in combinations(range(len(a)),2):
            x,y=a[i],a[j]
            if not x or not y:continue
            lower=y==min(u for u in a if u)
            interval=abs(x-y)%12
            if interval in (0,3,4,7,8,9) or interval in (5,6) and not lower:continue
            def fig(z):
                v=w['voices'][z]
                ii=next(h for h,(t,d,p) in enumerate(v) if t<=q<t+d)
                t,d,p=v[ii]
                old=v[ii-1][2] if ii and v[ii-1][0]+v[ii-1][1]==t else None
                new=v[ii+1][2] if ii+1<len(v) and t+d==v[ii+1][0] else None
                if t<q and new and abs(new-p)<=2:return 's'
                if old and new and max(abs(new-p),abs(old-p))<=2:return 'p'
                if new and abs(new-p)<=2:return 'r'
                return '!'
            yield q,i,j,interval,fig(i)+fig(j),a
def check(w,full=False):
    b=w['meter'][0]*4/w['meter'][1]
    for q,i,j,iv,types,a in moments(w):
        if full or types=='!!' or (q%1==0 and 's' not in types and 'p' not in types):
            print(f'{int(q//b)+1:02}+{q%b:g} {iv} {types}',a)
def pair(w,lo=1,hi=999):
    n,d=w['meter'];b=4*n/d
    for q,a in proof.sonorities(w):
        if q<b*(lo-1) or q>=b*hi or not any(a):continue
        if q%b==0:print('\n%02d '%(q//b+1),end='')
        base=min(k for k in a if k)
        print(''.join(('c+d-eF*g#a%b'[x%12] if x else '.')for x in a)+('!' if any((k-base)%12 in (1,2,5,6,10,11) for k in a if k) else ' '),end=' ')
    print()
if __name__=='__main__':
    import sys
    for module in sys.argv[1:]:
        for w in import_module(module).build():
            proof.scan(w,True);check(w)
