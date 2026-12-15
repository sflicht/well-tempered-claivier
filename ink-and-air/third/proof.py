"""Small checks for the desk. Dissonance and hand span figures are prompts
for inspection. Neither is a judgement of the musical value of a phrase."""
from collections import Counter
from itertools import combinations
def sonorities(w):
    from fractions import Fraction
    z=w['voices'];n,d=w['meter'];b=4*n/d
    ticks=sorted({round(float(x),6) for v in z for q,l,p in v for x in [q,q+l]})
    for q in ticks:
        yield q,[next((int(p) for t,l,p in v if t-.000001<=q<t+l-.000001),None) for v in z]
def scan(w,details=False):
    n,d=w['meter'];b=4*n/d;v=w['voices'];m=len(v)
    end=max(float(t+l) for u in v for t,l,_ in u)
    assert abs(end/b-round(end/b))<.0001,(end,b)
    for i,u in enumerate(v):
        prev=-1
        for q,l,p in u:
            assert l>0 and 21<=p<=105 and q>=prev-.00001 and p==int(p),(i,q,l,p,prev)
            prev=q+l
    for q,i,txt in w['entries']:
        assert any(abs(t-q)<.0001 for t,d,p in v[i]),(i,q,txt)
    prev=None; errors=[];wide=[];dim=[];collide=[]
    for q,a in sonorities(w):
        notes=sorted(set(p for p in a if p))
        if not notes:prev=None;continue
        if prev:
            for i,j in combinations(range(m),2):
                x,y,X,Y=prev[i],prev[j],a[i],a[j]
                if all([x,y,X,Y]) and (x-X)*(y-Y)>0 and (x-y)%12==(X-Y)%12 in (0,7,5):
                    if abs(x-y)%12 in (0,7) and abs(X-Y)%12 in (0,7):
                        errors.append((round(q/b,3)+1,i,j,x,y,X,Y))
        prev=a
        def span(u):return u[-1]-u[0] if u else 0
        s=min(max(span(notes[:j]),span(notes[j:])) for j in range(1,len(notes)+1))
        if s>12:wide.append((q,s,a))
        if len(notes)<sum(bool(p) for p in a):collide.append((q,a))
        if abs(q%b)<.00001 and any((p-notes[0])%12 in (1,2,5,6,10,11) for p in notes):dim.append((q,a))
    print(w['title'],round(end/b),'bars',sum(map(len,v)),'notes',len(errors),'direct parallels',len(wide),'wide',len(collide),'doublings',len(dim),'accented tensions')
    if details:print('parallels',errors[:30],'wide',wide[:6],'downbeats',dim[:10])
    return errors,wide
def display(w,unit=1):
    n,d=w['meter'];b=4*n/d;
    def nt(p):return '   ' if not p else ('C C# D Eb E F F# G G# A Bb B'.split()[p%12]+str(p//12-1)).rjust(3)
    for q,a in sonorities(w):
        if q%unit==0:
            if q%b==0:print('%02d'%(q//b+1),end=' ')
            sounding=[k for k in a if k];base=min(sounding or [0])
            print(''.join(nt(k) for k in a)+' '+''.join('*' if (k-base)%12 in (1,2,5,6,10,11) else ' ' for k in sounding).ljust(len(a)),end=' / ')
            if (q+unit)%b==0:print()
    print()
if __name__=='__main__':
    from importlib import import_module
    import sys
    for mod in sys.argv[1:]:
        for w in import_module(mod).build():scan(w,True)

def bars(w,subset=None):
    ns='C Db D Eb E F Gb G Ab A Bb B'.split()
    n,d=w['meter'];b=4*n/d
    for q,a in sonorities(w):
        if not any(a) or subset and int(q//b+1) not in subset:continue
        if q%b==0:print('\n%02d '%(q//b+1),end='')
        u=[x for x in a if x];base=min(u)
        print(''.join(('c+d-eF*g#a%b'[x%12] if x else '.') for x in a)+('!' if any((k-base)%12 in (1,2,5,6,10,11) for k in u) or len(u)!=len(set(u)) or (len(u)==3 and (a[0]-a[1])%12 in (1,2,10,11)) else ''),end=' ')
    print()
