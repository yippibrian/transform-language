"""Exploratory authorization semantics over additive ternary memory vectors."""
from itertools import product
from collections import deque
Z=(0,0,0,0)
E=(1,0,0,0); B=(1,0,0,1); D=(1,0,0,2); H=(1,1,1,2)
def add(x,y): return tuple((a+b)%3 for a,b in zip(x,y))
def shift(g,t):return tuple(g[x^t] for x in range(4))
def support(g):return frozenset(i for i,v in enumerate(g) if v)
def reachable(rules,region,cap=None):
    # Address-frame shifts freely available; charge each application; inspect actual update footprint.
    allowed={shift(g,t) for g in rules for t in range(4) if support(shift(g,t))<=region}
    dist={Z:0};todo=deque([Z])
    while todo:
        x=todo.popleft()
        if cap is not None and dist[x]==cap:continue
        for g in allowed:
            y=add(x,g)
            if y not in dist:dist[y]=dist[x]+1;todo.append(y)
    return dist
assert add(add(B,B),add(D,D))==E
R00=frozenset([0]); diag=frozenset([0,3]); row=frozenset([0,1]); full=frozenset(range(4))
for name,rs in [('point',(E,)),('paired',(B,D)),('dense',(H,))]:
    cases=[]
    for mask in range(16):
        R=frozenset(x for x in range(4) if mask>>x&1)
        reach=reachable(rs,R)
        expected=3**len(R) if name=='point' else (3**(2*sum(P<=R for P in (frozenset([0,3]),frozenset([1,2])))) if name=='paired' else (81 if R==full else 1))
        assert len(reach)==expected,(name,R,len(reach),expected)
        cases.append(len(reach))
    print(name,'scope count by mask',cases)
    print('  empty / singleton / row / diagonal / whole:',*[len(reachable(rs,R)) for R in (frozenset(),R00,row,diag,full)])
assert E in reachable((E,),R00)
assert E not in reachable((B,D),R00)
assert reachable((B,D),diag)[E]==3
assert E not in reachable((B,D),diag,cap=2)
# State condition: every operation requires address 11's pre-state to be zero.
words={'E':(E,), 'BBDD':(B,B,D,D)}
for name,ops in words.items():
    x=Z; allowed=True
    for g in ops:
        if x[3]!=0:allowed=False;break
        x=add(x,g)
    print('per-step state guard',name,allowed,'last committed prefix state',x)
    assert allowed==(name=='E')
# With 1 shared unit of charge under a delegated parent, each corner is feasible but not jointly.
assert E in reachable((E,),diag,cap=1)
assert shift(E,3) in reachable((E,),diag,cap=1)
assert add(E,shift(E,3)) not in reachable((E,),diag,cap=1)
assert add(E,shift(E,3)) in reachable((E,),diag,cap=2)
# Verify geometric equivariance for masks under simultaneous translation; fixed parent does not move.
for rs in ((E,),(B,D),(H,)):
    for mask in range(16):
        R=frozenset(x for x in range(4) if mask>>x&1)
        for t in range(4):
            Rt=frozenset(x^t for x in R)
            assert {shift(g,t) for g in reachable(rs,R)}==set(reachable(rs,Rt))
assert not frozenset(x^1 for x in R00)<=diag
print('all 16 masks x 4 translations x 3 alphabets verified; shared budget checked')
