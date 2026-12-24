"""Local exhaustive verification of Walsh rank vs modular elimination."""
from itertools import product
from collections import Counter, defaultdict
from math import comb

def rank(M,p):
    M=[list(row) for row in M]
    r=0
    for c in range(len(M[0])):
        pivot=next((i for i in range(r,len(M)) if M[i][c]%p),None)
        if pivot is None: continue
        M[r],M[pivot]=M[pivot],M[r]
        v=pow(M[r][c]%p,-1,p)
        M[r]=[(a*v)%p for a in M[r]]
        for i in range(r+1,len(M)):
            v=M[i][c]%p
            if v: M[i]=[(a-v*b)%p for a,b in zip(M[i],M[r])]
        r+=1
        if r==len(M): break
    return r

def walsh(g,p):
    N=len(g)
    return tuple(sum((-1 if (w&x).bit_count()%2 else 1)*g[x] for x in range(N))%p for w in range(N))

for n in (1,2,3):
    p=3; N=1<<n
    counts=Counter(); binary=Counter(); isolable=0
    for g in product(range(p),repeat=N):
        M=[tuple(g[x^t] for x in range(N)) for t in range(N)]
        r=rank(M,p)
        assert r==sum(v!=0 for v in walsh(g,p))
        # Unit support attainable iff its row does not increase rank.
        iso=rank(M+[tuple(int(x==0) for x in range(N))],p)==r
        assert iso==(r==N)
        isolable+=iso
        counts[r]+=1
        if max(g)<=1: binary[r]+=1
    assert counts==Counter({r:comb(N,r)*(p-1)**r for r in range(N+1)})
    print(f'n={n}, p={p}, rules={p**N}, rank_distribution={dict(sorted(counts.items()))}, full={isolable}, binary_rules={dict(sorted(binary.items()))}')
for g in [(1,0,0,0),(1,0,0,1),(1,0,0,2),(1,1,1,1),(1,1,1,2)]:
    print('g=',g,'Walsh=',walsh(g,3))
# Independent characteristic 2 check (Walsh diagonalization not invertible).
for n in (1,2,3):
    N=1<<n
    for g in product(range(2),repeat=N):
        r=rank([tuple(g[x^t] for x in range(N)) for t in range(N)],2)
        assert (r==N)==bool(sum(g)%2)
    print(f'p=2, n={n}: all {2**N} rules checked; full iff odd support')
