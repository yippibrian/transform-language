"""Exact arithmetic over Q(phi), phi^2=phi+1. No floating tolerances."""
from fractions import Fraction as F
from itertools import product, combinations, permutations
from collections import Counter


class K(tuple):
    def __new__(cls,a=0,b=0):
        return super().__new__(cls,(F(a),F(b)))
    def __add__(s,t):
        a,b=s; c,d=t
        return K(a+c,b+d)
    def __sub__(s,t):
        a,b=s; c,d=t
        return K(a-c,b-d)
    def __mul__(s,t):
        a,b=s; c,d=t
        return K(a*c+b*d,a*d+b*c+b*d)
    def inv(s):
        a,b=s
        den=a*a+a*b-b*b
        return K((a+b)/den,-b/den)


zero,one,two,phi = K(),K(1),K(2),K(0,1)
def need(ok,why):
    if not ok:raise ValueError(why)


def dot(a,b):
    return sum((x*y for x,y in zip(a,b)),zero)


def det(a,b,c):
    return sum((a[i]*(b[i-2]*c[i-1]-c[i-2]*b[i-1]) for i in range(3)),zero)


def rotations(v):
    n=len(v)
    gram=[[dot(a,b) for b in v] for a in v]
    A=next(t for t in combinations(range(n),3) if det(*(v[i] for i in t))!=zero)
    def key(t):return tuple(gram[i][j] for i in t for j in t)
    def index(t):return {tuple(row[i] for i in t):j for j,row in enumerate(gram)}
    d=det(*(v[i] for i in A))
    original=index(A)
    for b in permutations(range(n),3):
        if key(b)!=key(A) or det(*(v[i] for i in b))!=d:continue
        images=index(b)
        if images.keys()==original.keys():
            yield tuple(images[k] for k in original)


def span(rows):
    basis={}
    for row in rows:
        r=row
        for i in sorted(basis):
            if r[i]!=zero:
                r=tuple(a-r[i]*b for a,b in zip(r,basis[i]))
        j=next((j for j,x in enumerate(r) if x!=zero),None)
        if j is not None:
            scale=r[j].inv()
            basis[j]=tuple(x*scale for x in r)
    return list(basis.values())


def study(name,v,order):
    v=sorted(v)
    group=list(rotations(v))
    need(len(set(group))==order,'group '+name)
    ps=list(combinations(range(len(v)),2))
    ij=[(0,0),(1,1),(2,2),(0,1),(0,2),(1,2)]
    names=['xx','yy','zz','xy','xz','yz']
    base=[(one,)*len(v),*zip(*v)]
    rows=[tuple(a[i]*a[j] for a in v) for i,j in ij]
    orbit=[span([tuple(r[i] for i in g) for g in group]) for r in rows]
    sums=[tuple(v[i][a]+v[j][a] for a in range(3)) for i,j in ps]
    counts=Counter(sums)
    extras=[tuple(r[i]+r[j] for r in rows) for i,j in ps]
    for (i,j),s,m in zip(ps,sums,extras):
        a,b=v[i],v[j]
        D=[two*x-s[k]*s[l] for x,(k,l) in zip(m,ij)]
        need(D==[(a[k]-b[k])*(a[l]-b[l]) for k,l in ij],'rank one')
        k=next(t for t in range(3) if D[t]!=zero)
        # Use a known sign to check the algebraic inversion, then test uniqueness separately.
        scale=(a[k]-b[k]).inv()
        delta=[D[ij.index(tuple(sorted((k,l))))]*scale for l in range(3)]
        need(tuple((x+y)*K(F(1,2)) for x,y in zip(s,delta))==a,'inverse')
    need(len(set(zip(sums,extras)))==len(ps),'reconstruction')
    first=closed=None
    for size in range(7):
        for J in combinations(range(6),size):
            if len({(s,tuple(m[j] for j in J)) for s,m in zip(sums,extras)})<len(ps):continue
            label='+'.join(names[j] for j in J) or 'none'
            if first is None:first=(size,label)
            cand=span(base+[rows[j] for j in J])
            if len(span(cand+[r for j in J for r in orbit[j]]))==len(cand):
                closed=(size,label);break
        if closed:break
    print(name,len(v),len(group),len(ps),len(counts),len(set(zip(sums,extras))),len(span(base+rows))-len(span(base)),first,closed)
    return len(counts)


def main():
    signs=list(product((-1,1),repeat=3))
    tetra=[p for p in signs if p[0]*p[1]*p[2]==1]
    cube=[tuple(map(K,p)) for p in signs]
    octa=[tuple(K(s*int(k==j)) for k in range(3)) for j,s in product(range(3),(-1,1))]
    def cyclic(a,b):
        return [t[k:]+t[:k] for x,y in product((-1,1),repeat=2)
                for t in [(zero,K(x)*a,K(y)*b)] for k in range(3)]
    print('name vertices proper_rotations pairs sums full rank_increment minimum_extra minimum_linear_closed_extra')
    need(study('tetra',[tuple(map(K,p)) for p in tetra],12)==6,'tetra')
    need(study('octa',octa,24)==13,'octa')
    need(study('cube',cube,24)==19,'cube')
    study('icosa',cyclic(one,phi),60)
    study('dodeca',cube+cyclic(phi-one,phi),60)
    # Two radii: preserve all 8 sign labels, change their linear symmetry budget.
    for radius in (2,3,4):
        V=[tuple(K(i*(1 if p in tetra else radius)) for i in p) for p in signs]
        study('split'+str(radius),V,12)


if __name__=='__main__':main()
