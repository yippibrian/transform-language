"""Exploratory cyclic geometric words; no chemical endpoint scoring."""
from itertools import combinations,product
from pathlib import Path
import math,time,statistics,sys
import numpy as np
CHEM=Path(__file__).resolve().parents[4]/'reasoning-bundle-chemical-table-of-elements'
sys.path.insert(0,str(CHEM/'scripts'))
import periodic_projection as p
def pack(x,w): return sum(int(v)<<(w*i) for i,v in enumerate(x))
def unpack(z,n,w): return tuple((z>>(w*i))&((1<<w)-1) for i in range(n))
def spec(n,m):
    w=(2*n*m*m).bit_length()
    return w,(1<<(w*n))-1,sum(1<<(w*i) for i in range(n))
def prepare(x,w):
    x=tuple(map(int,x))
    return pack(x,w),pack((x[0],*x[:0:-1]),w),sum(v*v for v in x)
def correlate(a,b,M): return (a[0]*b[1])%M
def distances(a,b,M,U): return U*(a[2]+b[2])-2*correlate(a,b,M)
def direct(x,y): return tuple(sum(int(x[i])*int(y[(i-k)%len(x)]) for i in range(len(x))) for k in range(len(x)))
def dot_dist(x,y): return tuple(sum((int(x[i])-int(y[(i-k)%len(x)]))**2 for i in range(len(x))) for k in range(len(x)))
def compiled(x,y):
    f=np.correlate(x,y,'full')
    n=len(x); v=f[n-1:].copy(); v[1:]+=f[:n-1]
    # np.correlate gives lag k under this convention
    return v
# Small full and cyclic worked example.
a=(2,3,1,4); b=(1,2,4,3)
w,M,U=spec(4,4)
aa,bb=prepare(a,w),prepare(b,w)
full=unpack(pack(a,w)*pack(b[::-1],w),7,w)
print('example full linear correlation negative to positive lags',full)
print('example cyclic correlations',unpack(correlate(aa,bb,M),4,w),'squared distances',unpack(distances(aa,bb,M,U),4,w))
# exhaustive small unsigned and repeated/cyclic rotations.
checks=0
for a,b in product(product(range(3),repeat=3),repeat=2):
    w,M,U=spec(3,2); aa,bb=prepare(a,w),prepare(b,w)
    assert unpack(correlate(aa,bb,M),3,w)==direct(a,b)
    assert unpack(distances(aa,bb,M,U),3,w)==dot_dist(a,b)
    assert unpack((aa[0]<<w)%M,3,w)==(a[-1],*a[:-1])
    checks+=1
print('small exhaustive pairs',checks)
# Signed linear convolution: balanced digit recovery; arithmetic division propagates signed borrow.
def balanced(z,n,w):
    B=1<<w; out=[]
    for _ in range(n):
        c=((z+B//2)%B)-B//2
        out.append(c);z=(z-c)//B
    assert z==0
    return tuple(out)
for x,y in product(product(range(-2,3),repeat=3),repeat=2):
    w=5 # 3 * 4 < 2^4
    expected=tuple(sum(x[i]*y[k-i] for i in range(3) if 0<=k-i<3) for k in range(5))
    assert balanced(pack(x,w)*pack(y,w),5,w)==expected
print('signed 3-letter linear products checked',125**2)
# Deliberate carry failure, radix 4, two max digits -> (9,18,9) not base4 digits.
assert unpack(pack([3,3],2)**2,3,2)!=(9,18,9)
# chemical coordinates on exactly the existing P011 normalized lattice.
E=p.load_elements(CHEM/'data/elements-v2/source-bulk.csv')
names=sorted(E,key=lambda n:E[n]['atomic_number'])
s=np.array([70,1365,4095,1365,819,585],dtype=np.int64)
X=np.array([(E[n]['atomic_number']-1,E[n]['period']-1,*[E[n]['features']['occ'][k] for k in 'spdf']) for n in names],dtype=np.int64)*s
n=6; w,M,U=spec(n,8190); V=[prepare(x,w) for x in X]
pairs=list(combinations(range(len(X)),2)); ii,jj=map(np.array,zip(*pairs))
legacy=p.build_distance_matrices(E,('P011',))
for i,j in pairs:
    a,b=X[i],X[j]
    z=unpack(correlate(V[i],V[j],M),n,w)
    q=unpack(distances(V[i],V[j],M,U),n,w)
    assert z==direct(a,b)==tuple(compiled(a,b))
    assert q==dot_dist(a,b)
    assert abs(math.sqrt(q[0])/8190-p.distance(legacy,'P011',names[i],names[j],E))<1e-14
print('chem pairs',len(pairs),'cyclic correlations and distances each',n*len(pairs),'zero lag P011 equivalent; other lags mathematical only')
def ms(f,reps=5):
    a=[]
    for _ in range(reps):
        t=time.perf_counter();v=f();a.append((time.perf_counter()-t)*1000)
    return round(statistics.median(a),3)
def vec_all():
    a,b=X[ii],X[jj]
    return np.stack([np.sum(a*np.roll(b,k,axis=1),axis=1) for k in range(n)],axis=1)
def vec_dist():
    a,b=X[ii],X[jj]
    return np.stack([np.sum((a-np.roll(b,k,axis=1))**2,axis=1) for k in range(n)],axis=1)
assert vec_all().tolist()==[list(unpack(correlate(V[i],V[j],M),n,w)) for i,j in pairs]
assert vec_dist().tolist()==[list(unpack(distances(V[i],V[j],M,U),n,w)) for i,j in pairs]
print('chemical setup packed ms',ms(lambda:[prepare(x,w) for x in X]),'input arrays bytes',X.nbytes,'packed Python container+int approx bytes',sys.getsizeof(V)+sum(sys.getsizeof(t)+sum(sys.getsizeof(v) for v in t) for t in V),'slot bits',w)
print('chemical all lags ms packed correlations retained',ms(lambda:[correlate(V[i],V[j],M) for i,j in pairs]),'packed correlations extracted',ms(lambda:[unpack(correlate(V[i],V[j],M),n,w) for i,j in pairs]),'numpy vector correlations',ms(vec_all))
print('chemical all lags ms packed distances retained',ms(lambda:[distances(V[i],V[j],M,U) for i,j in pairs]),'packed distances extracted',ms(lambda:[unpack(distances(V[i],V[j],M,U),n,w) for i,j in pairs]),'numpy vector distances',ms(vec_dist))
# larger synthetic controls, not chemical feature projections.
rng=np.random.default_rng(20261224)
for n in (16,64,256,1024):
    A=rng.integers(0,32,(64,n),dtype=np.int64); Y=rng.integers(0,32,(64,n),dtype=np.int64)
    w,M,U=spec(n,31); V=[prepare(a,w) for a in A]; W=[prepare(b,w) for b in Y]
    assert all(unpack(correlate(a,b,M),n,w)==tuple(compiled(x,y)) for a,b,x,y in zip(V,W,A,Y))
    print('synthetic length',n,'pairs 64','build both ms',ms(lambda:([prepare(a,w) for a in A],[prepare(b,w) for b in Y])),'packed retained ms',ms(lambda:[correlate(a,b,M) for a,b in zip(V,W)]),'packed extracted ms',ms(lambda:[unpack(correlate(a,b,M),n,w) for a,b in zip(V,W)]),'compiled np.correlate folded ms',ms(lambda:[compiled(x,y) for x,y in zip(A,Y)]),'slot bits',w)
# Generative circulant table composition and symmetry; no table needed by packed kernel.
def circular(x,y): return tuple(sum(x[j]*y[(k-j)%len(x)] for j in range(len(x))) for k in range(len(x)))
def circulant(x): return np.array([[x[(i-j)%len(x)] for j in range(len(x))] for i in range(len(x))])
n=3; w=4; M=(1<<(w*n))-1 # bound triple coefficient <=9, base16
cases=list(product(range(2),repeat=n))
for a,b,c in product(cases,repeat=3):
    prodword=(pack(a,w)*pack(b,w)*pack(c,w))%M
    assert unpack(prodword,n,w)==circular(circular(a,b),c)
    assert np.array_equal(circulant(a)@circulant(b),circulant(circular(a,b)))
print('generative table triple composition checks',len(cases)**3)
for a in cases:
    z=direct(a,a)
    assert all(z[k]==z[-k%n] for k in range(n))
    assert sum(z)==sum(a)**2
print('autocorrelation symmetry and sum invariant verified')
