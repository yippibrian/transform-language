"""Exploratory Fold-Spin projection / packed cyclic quotient; no governed endpoint."""
import math,sys,time,statistics
from itertools import product,combinations
from pathlib import Path
from functools import reduce
import numpy as np
def h(source,target): return target//math.gcd(source,target)
def joint(source,targets): return math.lcm(*(h(source,t) for t in targets))
checks=0
for w,a,b in product(range(1,16),repeat=3):
    H=joint(w,(a,b))
    assert H==h(w,math.lcm(a,b))
    signatures={((w*s)%a,(w*s)%b) for s in range(H)}
    assert len(signatures)==H
    for s in range(-10,11):
        assert ((w*s)%a,(w*s)%b)==((w*(s%H))%a,(w*(s%H))%b);checks+=1
print('joint spin tests',checks,'W28 -> [30,18]',joint(28,[30,18]))
# Coarsest t-invariant refinement of a discrete observation.
def snap(r,w):
    for k in range(w):
        for v in ((r+k)%w,(r-k)%w):
            if math.gcd(v,w)==1:return v
def refine(w,ops):
    obs=[snap(r,w) for r in range(w)]
    def partition(keys):
        ids={}; return [ids.setdefault(k,len(ids)) for k in keys]
    c=partition(obs); levels=[len(set(c))]
    while True:
        d=partition([(c[r],*(c[f(r)%w] for f in ops)) for r in range(w)])
        if d==c: return c,levels
        c=d; levels.append(len(set(c)))
for name,ops in [('shift6',[lambda r:r+6]),('shift1',[lambda r:r+1]),('mul5',[lambda r:5*r]),('shift6+mul5',[lambda r:r+6,lambda r:5*r])]:
    c,levels=refine(12,ops)
    print('W12',name,'partition sizes',levels,'classes',[[r for r in range(12) if c[r]==i] for i in sorted(set(c))])
    assert all(c[r]!=c[s] or all(c[f(r)%12]==c[f(s)%12] for f in ops) for r,s in product(range(12),repeat=2))
# Packed cyclic quotient. Nonnegative coefficients; max folded convolution coefficient <= n^2 m^2.
def pack(x,w):return sum(int(v)<<(w*i) for i,v in enumerate(x))
def unpack(q,n,w):return tuple((q>>(w*i))&((1<<w)-1) for i in range(n))
def fold(x,d):
    return np.asarray(x,dtype=np.int64).reshape(-1,d).sum(axis=0)
def circular(a,b):
    n=len(a);v=np.convolve(a,b);v[:n-1]+=v[n:];return v[:n]
def reverse(x):return np.r_[x[0],x[:0:-1]]
def qmod(d,w):return (1<<(d*w))-1
# exact small exhaustive pairs on binary length 6
for a,b in product(product(range(2),repeat=6),repeat=2):
    n=6;w=7;A=pack(a,w);B=pack(b,w);C=A*B%qmod(n,w)
    for d in (1,2,3,6):
        q=qmod(d,w)
        v=(A%q)*(B%q)%q
        assert v==C%q
        assert unpack(v,d,w)==tuple(circular(fold(a,d),fold(b,d)))
print('binary length6 cyclic quotient pair checks',4096*4)
x=(1,1,0,0,0,0);y=(0,0,0,1,1,0)
assert x!=y and all(np.array_equal(fold(x,d),fold(y,d)) for d in (2,3))
print('joint folds 2 and3 cannot reconstruct length6:',x,y)
# chemistry coordinates: exact normalized scaled P011 axes, cyclic rotation mathematical only.
CHEM=Path(__file__).resolve().parents[4]/'reasoning-bundle-chemical-table-of-elements'
sys.path.insert(0,str(CHEM/'scripts'))
import periodic_projection as p
E=p.load_elements(CHEM/'data/elements-v2/source-bulk.csv')
names=sorted(E,key=lambda n:E[n]['atomic_number'])
X=np.array([(E[n]['atomic_number']-1,E[n]['period']-1,*[E[n]['features']['occ'][k] for k in 'spdf']) for n in names],dtype=np.int64)*np.array([70,1365,4095,1365,819,585])
n=6;w=(n*n*8190**2).bit_length();P=[(pack(a,w),pack(reverse(a),w)) for a in X];checks=0
for i,j in combinations(range(118),2):
    A,B=P[i][0],P[j][1];C=A*B%qmod(6,w)
    for d in (2,3):
        q=qmod(d,w); z=(A%q)*(B%q)%q
        assert z==C%q
        assert unpack(z,d,w)==tuple(circular(fold(X[i],d),fold(reverse(X[j]),d)));checks+=1
print('chem algebraic controls',checks,'no chemical interpretation assigned to folded lags')
# Synthetic quotient pipeline: 64 fixed pairs length 384, output 12 lag classes.
rng=np.random.default_rng(20261224)
n,d,m=384,12,31;w=(n*n*m*m).bit_length();q=qmod(d,w)
A=rng.integers(0,m+1,(64,n),dtype=np.int64);B=rng.integers(0,m+1,(64,n),dtype=np.int64)
def create():return [(pack(x,w),pack(y,w)) for x,y in zip(A,B)]
P=create()
def fold_packed():return [(a%q,b%q) for a,b in P]
def fold_arrays():return [(fold(a,d),fold(b,d)) for a,b in zip(A,B)]
PP=fold_packed();AA=fold_arrays()
def small_packed():return [a*b%q for a,b in PP]
def extracted():return [unpack(v,d,w) for v in small_packed()]
def from_full_packed():return [(a%q)*(b%q)%q for a,b in P]
def small_compiled():return [circular(a,b) for a,b in AA]
def full_compiled():return [fold(circular(a,b),d) for a,b in zip(A,B)]
assert extracted()==[tuple(v) for v in small_compiled()]==[tuple(v) for v in full_compiled()]
assert from_full_packed()==small_packed()
def ms(fn,reps=7):
    ts=[]
    for _ in range(reps):
        t=time.perf_counter();r=fn();ts.append((time.perf_counter()-t)*1000)
    return round(statistics.median(ts),3)
print('synthetic n,d,pairs',n,d,len(A),'radix bits',w)
for name,fn in [('pack build',create),('packed fold build',fold_packed),('array fold build',fold_arrays),('full packed -> quotient',from_full_packed),('small packed output retained',small_packed),('small packed output extracted',extracted),('small compiled output',small_compiled),('full compiled then fold',full_compiled)]:
    print(name,'median ms',ms(fn))
print('array input bytes',A.nbytes+B.nbytes,'fold array data bytes',sum(a.nbytes+b.nbytes for a,b in AA),'packed input ints bytes',sum(sys.getsizeof(a)+sys.getsizeof(b) for a,b in P),'fold packed ints bytes',sum(sys.getsizeof(a)+sys.getsizeof(b) for a,b in PP))
