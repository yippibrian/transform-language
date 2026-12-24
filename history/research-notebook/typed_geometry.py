"""Exploratory exact geometry prototype; not a chemical endpoint experiment."""
import math, sys, time, statistics, platform
from pathlib import Path
from itertools import combinations
import numpy as np
CHEM=Path(__file__).resolve().parents[4]/'reasoning-bundle-chemical-table-of-elements'
# file parents: symbolic-machines, research, .scratch, reasoning bundle, bundles
sys.path.insert(0,str(CHEM/'scripts'))
import periodic_projection as p
E=p.load_elements(CHEM/'data/elements-v2/source-bulk.csv')
names=list(sorted(E,key=lambda s:E[s]['atomic_number']))
R=np.array([118,7,3,7,11,15],dtype=np.int64)
M=R-1
width=np.array([int(2*m).bit_length() for m in M],dtype=np.int64)
shift=np.r_[0,np.cumsum(width)[:-1]]
mask=(1<<width)-1
base=np.int64(8190)
scale=base//np.array([117,6,2,6,10,14],dtype=np.int64)
def coordinates(e):
    return np.array([e['atomic_number']-1,e['period']-1,*[e['features']['occ'][o] for o in 'spdf']],dtype=np.int64)
X=np.stack([coordinates(E[n]) for n in names])
assert np.all((X>=0)&(X<R))
def encode(x): return np.sum(x<<shift,axis=-1,dtype=np.int64)
bias=encode(M)
def displacement(words,q):
    return (((bias+words-q)[...,None]>>shift)&mask)-M
words=encode(X)
# Directly read the geometric displacement from one word subtraction.
D=displacement(words[None,:],words[:,None])
assert np.array_equal(D,X[None,:,:]-X[:,None,:])
assert len(set(words.tolist()))==118
def reduce(d,pid):
    if pid==0: return abs(d[...,0])
    if pid==1: return abs(d[...,2:]).sum(axis=-1)
    return ((d*scale)**2).sum(axis=-1)
def exact_rank(keys,i,k=8):
    # stable atom-number ordering, explicitly excluding self
    rank=np.argsort(keys,kind='stable')
    return rank[rank!=i][:k]
ids=('P003','P005','P011')
L=p.build_distance_matrices(E,ids)
rankdiff=[]; maxerr=[]
for j,pid in enumerate(ids):
    keys=reduce(D,j)
    f=keys/117 if j==0 else keys/32 if j==1 else np.sqrt(keys)/base
    expected=np.array([[p.distance(L,pid,a,b,E) for b in names] for a in names])
    err=float(np.max(abs(f-expected))); assert err<1e-14; maxerr.append(err)
    differs=[]
    for i,a in enumerate(names):
        official=p.nearest_neighbors(a,names,pid,8,L,E)
        new=[names[k] for k in exact_rank(keys[i],i)]
        if new!=official:
            # Any inversion must be an exact tie (legacy float rounding), not metric mismatch.
            official_idx=[names.index(v) for v in official]
            assert [keys[i,k] for k in official_idx]==[keys[i,k] for k in exact_rank(keys[i],i)]
            differs.append(a)
    rankdiff.append(len(differs))
    print(pid,'all 6903 pair distances match tolerance; max abs error',err,'top8 order/member differences from legacy',len(differs),'example',differs[:3])
print('radices',R.tolist(),'ordinary cardinality',math.prod(R.tolist()),'guard width',width.tolist(),'bits',int(sum(width)),'scale',scale.tolist())
# Counterexample to displacement-only spherical geometry on actual pairs.
seen={}; collision=None
for i,j in combinations(range(118),2):
    key=tuple(D[i,j]); v=p.projection_distance('P007',E[names[i]]['features'],E[names[j]]['features'])
    if key in seen and abs(v-seen[key][2])>1e-9:
        collision=(seen[key],(names[i],names[j],v),key); break
    seen[key]=(names[i],names[j],v)
print('P007 equal displacement unequal distance',collision)
# Marginal histograms: exact aggregate L1 and squared L2 for a population.
def hist(x):
    return [np.bincount(x[:,j],minlength=int(R[j])) for j in range(6)]
def hist_answer(h,q,j):
    axes=range(1) if j==0 else range(2,6) if j==1 else range(6)
    return sum(int(a @ (abs(np.arange(len(a))-q[t]) if j!=2 else ((np.arange(len(a))-q[t])*scale[t])**2)) for t in axes if (a:=h[t]) is not None)
# Test all anchors in every groupBlock and full dataset; aggregate squared not ordinary P011.
groups=[X]+[X[[e['group_block']==g for e in (E[n] for n in names)]] for g in sorted(set(E[n]['group_block'] for n in names),key=str)]
checks=0
for group in groups:
    h=hist(group)
    for q in X:
        for j in range(3):
            assert hist_answer(h,q,j)==int(reduce(group-q,j).sum()); checks+=1
print('aggregate exact comparisons',checks,'hist bins',sum(R))
# Derive the minimal moments for the normalized squared L2 aggregate.
def moments(x):
    return len(x),np.sum(x,axis=0),np.sum(x*x,axis=0)
def moment_answer(t,q):
    n,s,v=t
    return int(((n*q*q-2*q*s+v)*(scale*scale)).sum())
for group in groups:
    t=moments(group)
    for q in X: assert moment_answer(t,q)==int(reduce(group-q,2).sum())
print('moment record integers',13,'compared',len(groups)*len(X))
# Timing: exact rational rank semantics for every method, not floating legacy.
def timed(fn,reps=5):
    z=[]
    for _ in range(reps):
        t=time.perf_counter(); out=fn(); z.append((time.perf_counter()-t)*1000)
    return round(statistics.median(z),3)
queries=[(i,j) for i in range(len(X)) for j in range(3)]
def scalar(i,j):
    q=X[i].tolist()
    def score(row):
        d=[a-b for a,b in zip(row,q)]
        if j==0: return abs(d[0])
        if j==1: return sum(abs(v) for v in d[2:])
        return sum((v*s)**2 for v,s in zip(d,scale.tolist()))
    return tuple(sorted((k for k in range(len(X)) if k!=i),key=lambda k:(score(rows[k]),k))[:8])
rows=X.tolist()
def vector(i,j): return tuple(exact_rank(reduce(X-X[i],j),i))
def packed(i,j): return tuple(exact_rank(reduce(displacement(words,words[i]),j),i))
expected=[vector(*q) for q in queries]
for fn in (scalar,packed): assert [fn(*q) for q in queries]==expected
def make_tables(): return np.stack([reduce(X[None,:,:]-X[:,None,:],j) for j in range(3)])
V=make_tables()
def table(i,j): return tuple(exact_rank(V[j,i],i))
def make_cache(): return np.array([vector(*q) for q in queries],dtype=np.uint8)
C=make_cache()
def cached(i,j): return tuple(C[i*3+j])
for fn in (table,cached): assert [fn(*q) for q in queries]==expected
print(platform.platform(),'numpy',np.__version__)
print('setup pack ms',timed(lambda:encode(X)),'table ms',timed(make_tables),'top8 cache ms',timed(make_cache))
for f in (scalar,vector,packed,table,cached): print('354 top8 queries median ms',f.__name__,timed(lambda:[f(*q) for q in queries]))
print('retained bytes coordinate/word/table/top8 cache',X.nbytes,words.nbytes,V.nbytes,C.nbytes)
# Synthetic controls same coordinate alphabets, not extra elements or chemical claims.
rng=np.random.default_rng(9)
for n in (118,100000):
    xx=X if n==118 else rng.integers(0,R,size=(n,6),dtype=np.int64)
    qq=X[:64]; t=moments(xx); h=hist(xx)
    for q in qq:
        assert moment_answer(t,q)==int(reduce(xx-q,2).sum())
        for j in range(3): assert hist_answer(h,q,j)==int(reduce(xx-q,j).sum())
    print('population',n,'moment build ms',timed(lambda:moments(xx)),'64 squared sum scans ms',timed(lambda:[int(reduce(xx-q,2).sum()) for q in qq]),'64 moment queries ms',timed(lambda:[moment_answer(t,q) for q in qq]),'hist build ms',timed(lambda:hist(xx)),'192 aggregate scans ms',timed(lambda:[int(reduce(xx-q,j).sum()) for q in qq for j in range(3)],3),'192 hist queries ms',timed(lambda:[hist_answer(h,q,j) for q in qq for j in range(3)]))
