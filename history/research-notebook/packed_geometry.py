"""No per-coordinate extraction in the two packed distance kernels.
Local exploratory checks/timing, not governed chemistry endpoints.
"""
import sys,time,statistics,math
from pathlib import Path
from itertools import combinations,product
import numpy as np
CHEM=Path(__file__).resolve().parents[4]/'reasoning-bundle-chemical-table-of-elements'
sys.path.insert(0,str(CHEM/'scripts'))
import periodic_projection as p
e=p.load_elements(CHEM/'data/elements-v2/source-bulk.csv')
names=sorted(e,key=lambda k:e[k]['atomic_number'])
maxima=(117,6,2,6,10,14)
scale=(70,1365,4095,1365,819,585)
rows=[(e[n]['atomic_number']-1,e[n]['period']-1,*[e[n]['features']['occ'][k] for k in 'spdf']) for n in names]
ONES=sum(1<<(8*i) for i in range(6))
HIGH=128*ONES
LOW=127*ONES
OCC=sum(127<<(8*i) for i in range(2,6))
B=1<<29
assert 6*8190**2<B
assert sum(maxima)<256
def encode(x,step):
    return sum(v<<(i*step) for i,v in enumerate(x))
def prep(x):
    assert all(0<=v<=m for v,m in zip(x,maxima))
    u=tuple(v*s for v,s in zip(x,scale))
    return encode(x,8),encode(u,29),encode(u[::-1],29),sum(v*v for v in u)
def abs_bytes(a,b):
    t=(a|HIGH)-b
    reverse=(b|HIGH)-a
    select=((t&HIGH)>>7)*127
    return (t&select)|(reverse&(LOW^select))
def p005(a,b):
    # Sum the four occupancy-byte absolute differences in one output byte.
    return (((abs_bytes(a[0],b[0])&OCC)*ONES)>>40)&255
def p011(a,b):
    # Cross-product coefficient in middle slot, no coordinate decoding.
    dot=((a[1]*b[2])>>(29*5))&(B-1)
    return a[3]+b[3]-2*dot
def ref5(a,b): return sum(abs(x-y) for x,y in zip(a[2:],b[2:]))
def ref11(a,b): return sum(((x-y)*s)**2 for x,y,s in zip(a,b,scale))
V=[prep(x) for x in rows]
legacy=p.build_distance_matrices(e,('P005','P011'))
pairs=list(combinations(range(118),2))
for i,j in pairs:
    assert p005(V[i],V[j])==ref5(rows[i],rows[j])
    assert p011(V[i],V[j])==ref11(rows[i],rows[j])
    assert abs(p005(V[i],V[j])/32-p.distance(legacy,'P005',names[i],names[j],e))<1e-14
    assert abs(math.sqrt(p011(V[i],V[j]))/8190-p.distance(legacy,'P011',names[i],names[j],e))<1e-14
corners=list(product(*[(0,m) for m in maxima]))
for a,b in product(corners,repeat=2):
    aa,bb=prep(a),prep(b)
    assert p005(aa,bb)==ref5(a,b) and p011(aa,bb)==ref11(a,b)
print('chemical unordered pairs each metric',len(pairs),'corner ordered pairs each',len(corners)**2)
# Cube graph: hamming distance without unpacking coordinates.
assert all((a^b).bit_count()==sum((a>>i&1)!=(b>>i&1) for i in range(3)) for a,b in product(range(8),repeat=2))
# 16x16 row-major index <-> Morton address by bit permutation, no individual digit unpack.
def spread(x):
    x=(x|(x<<2))&0x33
    x=(x|(x<<1))&0x55
    return x
def compact(x):
    x&=0x55
    x=(x|(x>>1))&0x33
    x=(x|(x>>2))&0x0f
    return x
def morton(index): return spread(index&15)|(spread(index>>4)<<1)
def rowmajor(m): return compact(m)|(compact(m>>1)<<4)
assert all(rowmajor(morton(i))==i for i in range(256))
# aligned dyadic square addresses are contiguous Morton intervals, all 85 such squares (>=2), plus 256 cells.
checks=0
for s in (1,2,4,8,16):
    for x,y in product(range(0,16,s),repeat=2):
        indices=sorted(morton((yy<<4)|xx) for xx,yy in product(range(x,x+s),range(y,y+s)))
        assert indices==list(range(indices[0],indices[0]+s*s))
        checks+=1
print('cube checks',64,'chart bijections',256,'dyadic region interval checks',checks)
# Joint geometry versus marginal geometry: same coordinate histograms, different diagonal moments.
A=((0,0),(1,1)); C=((0,1),(1,0))
assert all(sorted(x[i] for x in A)==sorted(x[i] for x in C) for i in range(2))
assert (sum((x+y)**2 for x,y in A),sum((x+y)**2 for x,y in C))==(4,2)
print('diagonal squared sums with identical marginals',4,2)
def ms(fn,reps=7):
    ts=[]
    for _ in range(reps):
        t=time.perf_counter();v=fn();ts.append((time.perf_counter()-t)*1000)
    return round(statistics.median(ts),3)
Q=np.array(rows,dtype=np.int64)
ii,jj=map(np.array,zip(*pairs))
ss=np.array(scale,dtype=np.int64)
def n5(): return abs(Q[ii,2:]-Q[jj,2:]).sum(axis=1)
def n11(): return (((Q[ii]-Q[jj])*ss)**2).sum(axis=1)
for f,g,h in ((ref5,p005,n5),(ref11,p011,n11)):
    baseline=[f(rows[i],rows[j]) for i,j in pairs]
    assert baseline==[g(V[i],V[j]) for i,j in pairs]==h().tolist()
    print(f.__name__,'scalar ms',ms(lambda:[f(rows[i],rows[j]) for i,j in pairs]),'packed ms',ms(lambda:[g(V[i],V[j]) for i,j in pairs]),'vector ms',ms(h))
print('pack setup ms',ms(lambda:[prep(r) for r in rows]),'geometric representation max bits raw/scaled',max(v[0].bit_length() for v in V),max(v[1].bit_length() for v in V),'scaled slot bits',29)
