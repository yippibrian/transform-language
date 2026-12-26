"""Small exhaustive searches with explicit operation contracts. Python standard library."""
from itertools import combinations_with_replacement, combinations, product, permutations
from math import gcd
from collections import Counter
from solids import need

V=list(product((-1,1),repeat=3))
P=list(combinations(V,2))
def parity(v):return v[0]*v[1]*v[2]
def axes(pair,k,m=None):
    s=tuple(sum(t[i]*(1 if parity(t)==1 else k) for t in pair) for i in range(3))
    return tuple(x%m for x in s) if m else s


def layer():
    winners=[]
    for m in range(2,32):
        for k in range(m):
            if k*k%m!=1:continue
            if len({axes(pair,k,m) for pair in P})==len(P):
                winners.append((m,k))
    need(winners[0]==(15,4),'minimum within cyclic ansatz')
    print('cyclic scale involutions below 32',winners)
    f=[0,-1,4,3,2]
    def flip(a):
        return f[abs(a)]*(-1 if a<0 else 1)
    count=0
    for perm,sgn in product(permutations(range(3)),V):
        inv=sum(perm[i]>perm[j] for i,j in combinations(range(3),2))
        if (-1)**inv!=parity(sgn):continue
        count+=1
        def act(v):
            return tuple(sgn[i]*v[perm[i]] for i in range(3))
        for pair in combinations_with_replacement(V,2):
            dest=tuple(map(act,pair))
            r=act(axes(pair,2))
            t=act(axes(pair,4,15))
            if parity(sgn)<0:
                r=tuple(map(flip,r))
                t=tuple(4*x for x in t)
            need(axes(dest,2)==r,'split nonlinear action')
            need(axes(dest,4,15)==tuple(x%15 for x in t),'modular action')
            for i,x in enumerate(axes(pair,4,15)):
                need(x%3==sum(v[i] for v in pair)%3,'CRT first')
                need(x%5==sum(v[i-2]*v[i-1] for v in pair)%5,'CRT cross')
    need(count==24,'group')
    for k,m in [(1,None),(2,None),(4,15)]:
        pairs=list(combinations_with_replacement(V,2))
        print('cube including repeats',k,m,len(set(axes(p,k,m) for p in pairs)))
    # Minimal binary projection for fixed cube points among integer weights 1..4.
    for w in product(range(1,5),repeat=3):
        x=[sum(a*b for a,b in zip(w,v)) for v in V]
        if len(set(x))==8:
            q={(a+b,a*a+b*b) for a,b in combinations_with_replacement(x,2)}
            need(len(q)==36,'projected powers')
            print('scalar plus square',w,'states',len(q))
            break


# Finite field elements are pairs a+b*j with j^2=-1, or integers if prime.
def wheel(n,p,ext):
    def add(x,y):return ((x[0]+y[0])%p,(x[1]+y[1])%p)
    def mult(x,y):
        a,b=x;c,d=y
        return ((a*c-b*d)%p,(a*d+b*c)%p)
    def powers(g):
        out=[(1,0)]
        for _ in range(n):out.append(mult(g,out[-1]))
        return out
    E=list(product(range(p),range(p) if ext else [0]))
    root=None
    for g in E[1:]:
        t=powers(g)
        if t[-1]==t[0] and len(set(t))==n:
            root=g;break
    if root is None:return
    t=t[:-1]
    def tag(i,j):return ((i+j)%n,add(t[i],t[j]))
    pairs=list(combinations_with_replacement(range(n),2))
    codes={tag(i,j):(i,j) for i,j in pairs}
    need(len(codes)==len(pairs),'sum and product')
    counts=Counter()
    for (a,b),(i,j) in codes.items():
        for sign,h in product((1,-1),range(n)):
            nxt=((sign*a+2*h)%n,mult(b,t[(h-(a if sign<0 else 0))%n]))
            need(nxt==tag((sign*i+h)%n,(sign*j+h)%n),'equivariance')
            counts[sign]+=1
    # Spoil the fitted cardinality: tabulate one triple collision.
    seen={}
    for triple in combinations_with_replacement(range(n),3):
        i,j,k=triple
        key=(sum(triple)%n,add(t[i],add(t[j],t[k])))
        if key in seen:
            print('triple collision',seen[key],triple)
            break
        seen[key]=triple
    print('wheel',n,'field',len(E),'generator',root,'states',len(codes),
          'sum only',len({b for a,b in codes}),'actions',sum(counts.values()))


def extras():
    # Parabola over odd primes vs rings and product grids.
    for m in (5,7,8,15,16,17,48):
        pairs=list(combinations_with_replacement(range(m),2))
        keys={((x+y)%m,(x*x+y*y)%m) for x,y in pairs}
        print('parabola',m,len(keys),'of',len(pairs))
    # Affine torus over F_7. Per-axis quadratic sums lose the pairing.
    points=list(product(range(7),repeat=2))
    def code(pt):
        x,y=pt
        return (x,y,x*x,y*y,x*y)
    sums={tuple((a+b)%7 for a,b in zip(code(i),code(j))) for i,j in combinations_with_replacement(points,2)}
    need(len(sums)==1225,'torus full')
    print('torus F7^2',len({s[:4] for s in sums}),len(sums))
    # Pair XOR follow-up: count collisions on even chord orbits of old wheel.
    # No exhaustive assignment search.
    p=list(combinations(range(48),2))
    for m in (16,48):
        r=[(8*i)%m for i in range(6)]
        print('gap-eight cycle modulo',m,'indices',r,'multiplicities',sorted(Counter(r).values()))


if __name__=='__main__':
    layer()
    wheel(48,7,True)
    wheel(48,97,False)
    extras()
