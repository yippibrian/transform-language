"""Finite algebra checks. Bit i is the coefficient of x^i. Standard library."""
from itertools import combinations, product, permutations
from collections import Counter, defaultdict
from math import lcm, gcd, comb


def need(ok, why):
    if not ok:
        raise ValueError(why)


def mul(a,b):
    v=0
    while b:
        if b&1: v ^= a
        a <<= 1
        b >>= 1
    return v


def power(a,n):
    v=1
    for _ in range(n):
        v=mul(v,a)
    return v


def rem(w,g):
    while w.bit_length() >= g.bit_length():
        w ^= g << (w.bit_length()-g.bit_length())
    return w


def word(p):
    return sum(1<<i for i in p)


def chart(p,a=12,b=16):
    return tuple(tuple(sorted(i%d for i in p)) for d in (a,b))


def fibers(n,a,b):
    groups=defaultdict(list)
    for p in combinations(range(n),2):
        groups[chart(p,a,b)].append(p)
    return groups


def transform(p,k,s):
    return tuple(sorted((s*i+k)%48 for i in p))


def phase(p):
    a,b=p
    d=min(b-a,48-(b-a))
    if d not in (8,20): return 16
    start=a if b-a==d else b
    return (start+d//2)%16


def matching(p):
    i,j=p
    return int((i%12-j%12)*(i%16-j%16)<0)


def flip(row,d,k,s):
    return int((s*row[0]+k)%d > (s*row[1]+k)%d)


def audit():
    f=mul(power(3,16),power(7,16))
    need(f==1+(1<<48),'factorization')
    groups=fibers(48,12,16)
    need(Counter(map(len,groups.values()))=={1:984,2:72},'fibers')
    pairs=list(combinations(range(48),2))
    rect=[word(v[0])^word(v[1]) for v in groups.values() if len(v)==2]
    need(len(set(rect))==72,'rectangles')
    gen={rem(mul(mul(1<<a,1+(1<<(12*k))),1+(1<<(16*j))),f)
         for a,k,j in product(range(48),[1,2,3],[1,2])}
    need(gen==set(rect),'rectangle description')
    counts=[sum(rem(v,power(7,e))==0 for v in rect) for e in range(17)]
    need(counts==[72]*5+[24]*4+[0]*8,'thresholds')
    good=[(i+2*j,i,j) for i,j in product(range(17),repeat=2)
          if all(rem(v,mul(power(3,i),power(7,j))) for v in rect)]
    need(min(good)==(18,0,9) and len(good)==136,'all divisors')
    g=power(7,9)
    print('ambiguities exponents 0..16',counts,'best',min(good),'modulus',hex(g))
    def residue(p):return rem(word(p),g)
    # Derive the reflection operator on the 18 basis monomials.
    cols=[rem(1<<((-i)%48),g) for i in range(18)]
    def reflect(t):
        v=0
        while t:
            v^=cols[(t&-t).bit_length()-1]
            t &= t-1
        return v
    def step(t):
        return (t<<1) ^ (g if t>>17 else 0)
    # Independently iterate feedback without long division on each term.
    atoms=[1]
    for _ in range(48):atoms.append(step(atoms[-1]))
    need(atoms[48]==1 and len(set(atoms[:48]))==48,'order')
    for i in range(48):
        need(reflect(atoms[i])==atoms[-i%48]==rem(1<<((-i)%48),g),'basis')
    for p in pairs:
        t=residue(p)
        need(t==atoms[p[0]]^atoms[p[1]],'contributions')
        need(step(t)==residue(transform(p,1,1)),'one turn')
        need(reflect(t)==residue(transform(p,0,-1)),'reflection')
    for tag in (residue,phase,matching):
        need(len({(chart(p),tag(p)) for p in pairs})==1128,'information')
        print(tag.__name__,len({tag(p) for p in pairs}),'reached labels')
    for p in pairs:
        r,c=chart(p)
        t=phase(p)
        for k,s in product(range(48),(1,-1)):
            q=transform(p,k,s)
            need(phase(q)==(16 if t==16 else (s*t+k)%16),'17-state action')
            y=0 if r[0]==r[1] or c[0]==c[1] else matching(p)^flip(r,12,k,s)^flip(c,16,k,s)
            need(y==matching(q),'chart-conditioned action')
            a=residue(p)
            need(rem((a if s==1 else reflect(a))<<k,g)==residue(q),'polynomial action')
    # Find same tags under a position swap but different new tags.
    for tag in (residue,phase,matching):
        seen={}
        for p in pairs:
            q=tuple(sorted(1-x if x<2 else x for x in p))
            if tag(p) in seen and seen[tag(p)][1]!=tag(q):
                print('swap failure',tag.__name__,seen[tag(p)][0],p)
                break
            seen[tag(p)]=(p,tag(q))
        else:raise ValueError('swap negative control')
    need(phase((0,8))!=phase((24,32)) and chart((0,8))==chart((24,32)),'period')
    grid=((0,0,0,0),(0,1,2,3),(0,2,3,1))
    def xor(p):
        a,b=(grid[i%12//4][i%16//4] for i in p)
        return a^b
    for tag in (matching,xor):
        for k,s in ((1,1),(0,-1)):
            eq={(tag(p),tag(transform(p,k,s))) for p in pairs}
            need(len(eq)>len({x for x,y in eq}),'negative closure control')
    need(phase((0,1))==phase((1,8))==phase((1,2))==phase((2,9)) and
         phase((0,8))!=phase((1,9)), 'no XOR relabeling')
    # Any pairwise XOR over a vector space must have zero XOR around a triangle.
    need(phase((0,1))^phase((1,8))^phase((0,8))!=0,'nonlinear')
    print('1128 one-turn and reflection cases; 108288 dihedral cases per action')


def geometry():
    for a,b in [(3,4),(4,6),(6,8),(6,10),(8,12),(12,16),(4,8),(2,3),(2,5)]:
        n=lcm(a,b)
        d=gcd(a,b)
        ds=[word(v[0])^word(v[1]) for v in fibers(n,a,b).values() if len(v)>1]
        need(len(ds)==d*comb(a//d,2)*comb(b//d,2),'geometry')
        # Enumerate monic divisors using elementary trial division.
        f=(1<<n)+1
        div=[1]
        z=3
        while 2*(z.bit_length()-1)<=f.bit_length()-1:
            if rem(f,z)==0:
                r=f
                q=0
                while r:
                    k=r.bit_length()-z.bit_length()
                    q^=1<<k
                    r^=z<<k
                f=q
                div=list(set(div+[mul(t,z) for t in div]))
            else:z+=2
        if f!=1:div=list(set(div+[mul(t,f) for t in div]))
        winners=[(t.bit_length()-1,t) for t in div if all(rem(v,t) for v in ds)]
        def reciprocal(t):return int(bin(t)[2:][::-1],2)
        print('cyclic',a,b,n,'ambiguous',len(ds),'rotation',min(winners),'dihedral',min(w for w in winners if reciprocal(w[1])==w[1]))
    for a,b in [(3,4),(4,4),(2,3)]:
        tor=list(combinations(product(range(a),range(b)),2))
        def views(p):
            return tuple(tuple(sorted(x[i] for x in p)) for i in (0,1))
        need(len(tor)-len(set(map(views,tor)))==comb(a,2)*comb(b,2),'torus')
        # Extra diagonal projection resolves each opposite-diagonal ambiguity.
        def diag(p):return tuple(sorted((i+j)%max(a,b) for i,j in p))
        need(len({(views(p),diag(p)) for p in tor})==len(tor),'diagonal')
        print('torus',a,b,len(tor),'axis only',len(set(map(views,tor))),'with diagonal',len(tor))
    for tetra in (False,True):
        vertices=[v for v in product((-1,1),repeat=3) if not tetra or v[0]*v[1]*v[2]==1]
        def base(p):return tuple(map(sum,zip(*p)))
        def extra(p):return tuple(sum(v[i]*v[j] for v in p) for i,j in combinations(range(3),2))
        ps=list(combinations(vertices,2))
        need(len({(base(p),extra(p)) for p in ps})==len(ps),'moments')
        print('vertices',len(vertices),'pairs',len(ps),'axes',len(set(map(base,ps))),'with products',len(ps))
        # Every proper signed permutation preserving the vertex set.
        count=0
        for perm,sign in product(permutations(range(3)),product((-1,1),repeat=3)):
            parity=sum(perm[i]>perm[j] for i,j in combinations(range(3),2))
            if (-1)**parity*sign[0]*sign[1]*sign[2]!=1:continue
            def turn(v):return tuple(sign[i]*v[perm[i]] for i in range(3))
            if set(map(turn,vertices))!=set(vertices):continue
            count+=1
            for p in ps:
                d=dict(zip(combinations(range(3),2),extra(p)))
                need(extra(tuple(map(turn,p)))==tuple(sign[i]*sign[j]*d[tuple(sorted((perm[i],perm[j])))] for i,j in combinations(range(3),2)),'moment action')
        need(count==(12 if tetra else 24),'group order')


if __name__=='__main__':
    audit()
    geometry()
