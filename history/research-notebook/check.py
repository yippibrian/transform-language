"""Exploratory deterministic examples, not a registered experiment.
Words are evaluated left to right. State index = 3a+4b mod 6.
"""
from itertools import permutations, product
from collections import deque

def compose(p,q):
    return tuple(q[i] for i in p)

def closure(gens):
    identity=tuple(range(len(gens[0])))
    seen={identity}; todo=deque([identity])
    while todo:
        x=todo.popleft()
        for g in gens:
            y=compose(x,g)
            if y not in seen:
                seen.add(y);todo.append(y)
    return seen

def crt(a,b): return (3*a+4*b)%6
def wheel(p):
    return tuple(crt(x%2,(x%3+1)%3 if x%2==0 else p[x%3]) for x in range(6))
A=tuple((x+3)%6 for x in range(6))
def value(w,B,x=0):
    for letter in w:
        x=(A if letter=='A' else B)[x]
    return x

G=[wheel(tuple((b+k)%3 for b in range(3))) for k in (1,2,0)]
for name,B,size in zip(('independent','reversing','gated'),G,(6,6,18)):
    assert [value(w,B) for w in ('A','AA','B','BB','BBB')]==[3,0,4,2,0]
    g=closure([A,B])
    assert len(g)==size
    commutes=compose(A,B)==compose(B,A)
    print(name,'order',len(g),'commutes',commutes,'AB,BA,ABA', [value(w,B) for w in ('AB','BA','ABA')])
    # Verify the coordinate form of every transformation.
    restricted=[]
    for p in g:
        s=p[0]%2
        u=p[0]%3
        v=p[3]%3
        assert all(p[x]==crt((x%2+s)%2,(x%3+(u if x%2==0 else v))%3) for x in range(6))
        restricted.append((s,u,v))
    print(' distinct coordinate triples',len(set(restricted)))

for name,ps,ws in [
    ('rotations', [tuple((b+k)%3 for b in range(3)) for k in range(3)], ('AB',)),
    ('permutations', list(permutations(range(3))), ('AB','BAB')),
    ('arbitrary functions',list(product(range(3),repeat=3)), ('AB','BAB','BBAB'))]:
    sigs={tuple(value(w,wheel(p)) for w in ws) for p in ps}
    assert len(sigs)==len(ps)
    assert 3**(len(ws)-1)<len(ps)<=3**len(ws)
    print(name,'candidates',len(ps),'minimum reset-to-final queries',len(ws),'witness words',ws)

# X and Y visible-state equivalence under A,B,R; Y saves old visible in h.
# Independent B (same in both), access to h unavailable unless apparatus expands.
seen={(x,x,0) for x in range(6)}; todo=deque(seen)
while todo:
    x,y,h=todo.popleft()
    assert x==y
    for nxt in [(A[x],A[y],h),(G[0][x],G[0][y],h),(0,0,y)]:
        if nxt not in seen: seen.add(nxt);todo.append(nxt)
assert len(seen)==36
assert (0,0,5) in seen
print('reset equivalence reachable paired states',len(seen),'hidden register distinguishes after R from 5')

# Two selectors and ternary target. Index tuple lexicographic (a,c,b).
states=list(product(range(2),range(2),range(3)))
idx={s:i for i,s in enumerate(states)}
AA=tuple(idx[(a^1,c,b)] for a,c,b in states)
CC=tuple(idx[(a,c^1,b)] for a,c,b in states)
for z in range(3):
    d={(0,0):1,(1,0):0,(0,1):0,(1,1):z}
    BB=tuple(idx[(a,c,(b+d[a,c])%3)] for a,c,b in states)
    g=closure([AA,CC,BB])
    expected={0:324,1:36,2:36}
    assert len(g)==expected[z]
    print('two-selector candidate z=',z,'order=',len(g),'mixed difference=',(z+1)%3)
