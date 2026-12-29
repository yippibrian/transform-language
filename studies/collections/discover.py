"""Exact rational row selection, phase and first-moment channels use identical rows."""
from fractions import Fraction
from machine import plan,square_width,require
from math import lcm
def basis(ds):
    n=lcm(*ds)
    pivots={}
    for d in ds:
        for i in range(d):
            v=[Fraction(int(j%d==i)) for j in range(n)]
            for j,row in pivots.items():
                if v[j]:v=[a-v[j]*b for a,b in zip(v,row)]
            if any(v):
                j=next(k for k,x in enumerate(v) if x)
                pivots[j]=[a/v[j] for a in v]
                yield d,i
def field(d):
    # Smallest prime admitting primitive d-th roots, search bounded for demo.
    for p in range(d+1,100001,d):
        if any(p%i==0 for i in range(2,int(p**.5)+1)):continue
        for g in range(2,p):
            if pow(g,d,p)==1 and all(pow(g,i,p)!=1 for i in range(1,d) if d%i==0):
                return p,g
def compact(v):
    h=lambda d:[sum(v[i::d]) for i in range(d)]
    a,b=h(12),h(16)
    r=b[:12]+[sum(a[i::4])-sum(b[i:12:4]) for i in range(4)]
    require(r==b,'missing overlap')
    return a+r[:12]
if __name__=='__main__':
    rows=list(basis([12,16]))
    require(len(rows)==24,'rank')
    print('independent rows',rows)
    for i in range(48):
        v=[int(j==i) for j in range(48)]
        compact(v)
    # Identical marginals including first moments, different joint occupancy.
    # Cartesian rectangle at 0,12,16,28. Cancel first moment per bin by mixing turns.
    def example(pair):
        return [[48*int(i in pair) for i in range(48)],[0]*48]
    x,y=example([0,28]),example([12,16])
    require(x!=y and list(map(compact,x))==list(map(compact,y)),'joint')
    for d in (12,16,48,192,768,3072):
        H=3*d;mass=8*d
        print('d, field and root, minimum whole bytes, padded bytes',d,field(d),
              square_width(d,H,mass**2)[1],plan([d],H,mass)['packed_bytes_per_bin'])
