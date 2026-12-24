"""Local exploratory timing, not a preregistered experiment.
Coordinate convention x=column, y=row; r clockwise quarter turns.
All methods return exact (mass, sum(x*w), sum(y*w)) then resolve center.
"""
import numpy as np
import time, statistics, platform, tracemalloc
from itertools import product, permutations
N=1024
rng=np.random.default_rng(20261224)
data=rng.integers(0,10,(N,N),dtype=np.int64)
def inv_box(x,y,s,r,n):
    for _ in range(r): x,y=y,n-x-s
    return x,y
def forward_mom(m,r,n):
    w,x,y=map(int,m)
    for _ in range(r): x,y=(n-1)*w-y,x
    return w,x,y
def scan(d,x,y,s):
    v=d[y:y+s,x:x+s]
    a=v.sum(axis=0); b=v.sum(axis=1)
    return int(a.sum()),int(a@np.arange(x,x+s)),int(b@np.arange(y,y+s))
def resolve(m):
    w,x,y=m
    return (w,x/w,y/w) if w else (0,None,None)
def build_eager(d): return d
def build_lazy(d): return d
def prefix(a):
    n=len(a); p=np.zeros((n+1,n+1),dtype=np.int64)
    np.cumsum(np.cumsum(a,axis=0),axis=1,out=p[1:,1:])
    return p
def channels(d):
    return d,d*np.arange(len(d))[None,:],d*np.arange(len(d))[:,None]
def build_integral(d): return tuple(prefix(a) for a in channels(d))
def build_tree(d):
    levels=[None]
    a,b,c=channels(d)
    while a.shape[0]>1:
        def reduce(v): return v[::2,::2]+v[1::2,::2]+v[::2,1::2]+v[1::2,1::2]
        a,b,c=map(reduce,(a,b,c))
        levels.append((a,b,c))
    return d,levels
def integral_q(ps,x,y,s):
    return tuple(p[y+s,x+s]-p[y,x+s]-p[y+s,x]+p[y,x] for p in ps)
def tree_q(t,x,y,s):
    d,levels=t
    if s==1:
        w=int(d[y,x]); return w,x*w,y*w
    return tuple(v[y//s,x//s] for v in levels[s.bit_length()-1])
def run(kind,rep,work,raw=False):
    out=[]
    for r,queries in work:
        if kind=='eager': v=np.rot90(rep,-r).copy() if r else rep
        elif kind=='lazy': v=np.rot90(rep,-r)
        for x,y,s in queries:
            if kind in ('eager','lazy'): m=scan(v,x,y,s)
            else:
                xx,yy=inv_box(x,y,s,r,N)
                m=forward_mom((integral_q if kind=='integral' else tree_q)(rep,xx,yy,s),r,N)
            out.append(m if raw else resolve(m))
    return out
def work(sizes):
    return [(i%4,[(int(rng.integers(N//s))*s,int(rng.integers(N//s))*s,s)
                   for s in rng.choice(sizes,size=16).tolist()]) for i in range(64)]
works={'mixed':work([1,4,16,64,256,512]),'small':work([1,4,16]),'large':work([256,512,1024])}
builders={'eager':build_eager,'lazy':build_lazy,'integral':build_integral,'tree':build_tree}
def median_time(fn,reps=5):
    ts=[]
    for _ in range(reps):
        a=time.perf_counter(); result=fn(); ts.append(time.perf_counter()-a)
    return statistics.median(ts)*1000, min(ts)*1000, max(ts)*1000
def mem(x):
    if isinstance(x,np.ndarray): return x.nbytes
    if isinstance(x,(list,tuple)): return sum(mem(y) for y in x)
    return 0
print(platform.platform(),platform.processor(),"numpy",np.__version__,"N",N)
# Build and query medians; allocations measured separately to avoid timing distortion.
for k,b in builders.items():
    ts=median_time(lambda:b(data))
    tracemalloc.start(); rep=b(data); _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    # additional storage relative to original grid retained, whether referenced by rep or not.
    extra=mem(rep)-(data.nbytes if k!='integral' else 0)
    print(k,"setup median/min/max ms",tuple(round(t,4) for t in ts),"extra array bytes",extra,"build traced peak bytes",peak)
    for name,w in works.items():
        expected=run('lazy',data,w,raw=True)
        actual=run(k,rep,w,raw=True)
        assert actual==expected,(k,name)
        ts=median_time(lambda:run(k,rep,w))
        tracemalloc.start(); run(k,rep,w); _,qpeak=tracemalloc.get_traced_memory(); tracemalloc.stop()
        print(" ",name,"1024 frame+queries ms median/min/max",tuple(round(t,3) for t in ts),"query traced peak",qpeak)
# Exhaust all aligned squares in a small independent array, including all rotations.
d=np.arange(64,dtype=np.int64).reshape(8,8)
t=build_tree(d); p=build_integral(d)
checks=0; scope_checks=0
for r in range(4):
    for s in (1,2,4,8):
        for x,y in product(range(0,8,s),repeat=2):
            xx,yy=inv_box(x,y,s,r,8)
            e=scan(np.rot90(d,-r),x,y,s)
            assert e==forward_mom(tree_q(t,xx,yy,s),r,8)==forward_mom(integral_q(p,xx,yy,s),r,8)
            checks+=1
            # Fixed physical quadrant sigil, target region coverage checked by literal index set.
            ids=np.rot90(d,-r)[y:y+s,x:x+s].ravel()
            for qx,qy in ((0,0),(4,0),(4,4),(0,4)):
                contained=qx<=xx and qy<=yy and xx+s<=qx+4 and yy+s<=qy+4
                assert contained==all(qx<=int(i)%8<qx+4 and qy<=int(i)//8<qy+4 for i in ids)
                scope_checks+=1
print("exhaustive 8x8 aligned query checks",checks,"sigil scope checks",scope_checks)
# Cube: 24 proper signed permutation matrices, centered on a 4^3 grid.
d3=np.arange(64,dtype=np.int64)
xyz=np.array(list(product(range(4),repeat=3)))
w=int(d3.sum()); m=xyz.T@d3
count=0
for perm in permutations(range(3)):
    for signs in product((-1,1),repeat=3):
        R=np.zeros((3,3),dtype=np.int64)
        for i,j in enumerate(perm): R[i,j]=signs[i]
        if round(np.linalg.det(R))!=1: continue
        off=np.array([3 if s<0 else 0 for s in signs])
        dest=xyz@R.T+off
        assert np.array_equal(dest.T@d3,R@m+off*w)
        assert len(set(map(tuple,dest)))==64
        count+=1
assert count==24
print("cube first moment exact checks",count)
