"""Exploratory SQLite spatial/rotation index comparisons; no canonical changes."""
import sqlite3, math, random, time, statistics, tempfile, pathlib, sys, itertools
import numpy as np
SIDE=1024; MASK=0x55555; YMASK=MASK<<1
def dilate(x):
    x=(x|(x<<8))&0x00FF00FF;x=(x|(x<<4))&0x0F0F0F0F
    x=(x|(x<<2))&0x33333333;x=(x|(x<<1))&0x55555555
    return x
def morton(x,y): return dilate(x)|(dilate(y)<<1)
def east(z):
    if z&MASK==MASK:return None
    return (z&YMASK)|((((z&MASK)|YMASK)+1)&MASK)
def word(a): return sum(int(v)<<(8*i) for i,v in enumerate(a))
def rotations(w):return sorted({((w<<8*k)|(w>>(32-8*k)))&0xffffffff for k in range(4)})
def orbit(w):return min(rotations(w))
def unword(w):return [(w>>(8*i))&255 for i in range(4)]
def packkey(w): return w|(sum(x*x for x in unword(w))<<32)
def correlations(a,b):
    inv=int.from_bytes((b&0xffffffff).to_bytes(4,'little'),'big')
    p=(a&0xffffffff)*inv
    return ((p&0xffffffff)+(p>>32))&0xffffffff
def distance(a,b):
    c=correlations(a,b)
    return (a>>32)+(b>>32)-2*max(unword(c))
def cover(r):
    x0,y0,x1,y1=r;out=[]
    def walk(x,y,s,z):
        if x+s<=x0 or y+s<=y0 or x>=x1 or y>=y1:return
        if x>=x0 and y>=y0 and x+s<=x1 and y+s<=y1:
            lo,hi=z,z+s*s-1
            if out and out[-1][1]+1==lo:out[-1]=(out[-1][0],hi)
            else:out.append((lo,hi))
            return
        h=s//2
        for k in range(4):walk(x+(k&1)*h,y+(k>>1)*h,h,z+k*h*h)
    walk(0,0,SIDE,0);return out
def ms(fn,reps=3):
    samples=[];ret=None
    for _ in range(reps):
        t=time.perf_counter_ns();ret=fn();samples.append((time.perf_counter_ns()-t)/1e6)
    return statistics.median(samples),ret
def data(n,cluster=False):
    rng=np.random.default_rng(20261224+n+cluster)
    points=rng.integers(0,SIDE,(n,2))
    if cluster:points=np.clip(rng.normal(512,105,(n,2)).astype('int64'),0,SIDE-1)
    letters=rng.integers(0,8,(n,4),dtype=np.int64)
    words=letters@np.array([1,256,65536,16777216],dtype=np.int64)
    return points,words
def build(path,points,words,mode):
    c=sqlite3.connect(path)
    c.executescript('PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL; PRAGMA cache_size=-4096; CREATE TABLE r(id INTEGER PRIMARY KEY,x INTEGER NOT NULL,y INTEGER NOT NULL,w INTEGER NOT NULL,o INTEGER NOT NULL,k INTEGER NOT NULL'+(',z INTEGER NOT NULL' if mode=='morton' else '')+');')
    t=time.perf_counter_ns()
    rows=[(i,int(x),int(y),int(w),orbit(int(w)),packkey(int(w)))+((morton(int(x),int(y)),) if mode=='morton' else ()) for i,((x,y),w) in enumerate(zip(points,words))]
    prep=(time.perf_counter_ns()-t)/1e6;t=time.perf_counter_ns()
    c.executemany('INSERT INTO r VALUES('+','.join('?' for _ in rows[0])+')',rows)
    c.execute('CREATE INDEX raw ON r(w)');c.execute('CREATE INDEX orb ON r(o)')
    if mode=='morton':
        c.execute('CREATE INDEX spatial ON r(z)');c.execute('CREATE INDEX compound ON r(o,z)')
    else:
        c.execute('CREATE INDEX xy ON r(x,y)');c.execute('CREATE INDEX compound ON r(o,x,y)')
        c.execute('CREATE VIRTUAL TABLE spatial USING rtree_i32(id,x0,x1,y0,y1)')
        c.execute('INSERT INTO spatial SELECT id,x,x,y,y FROM r')
    c.commit();elapsed=(time.perf_counter_ns()-t)/1e6
    sizes=dict(c.execute('SELECT name,sum(pgsize) FROM dbstat GROUP BY name'))
    print(mode,'prep_ms',round(prep,2),'insert+indexes+commit_ms',round(elapsed,2),'bytes',path.stat().st_size,'page_bytes',sizes,flush=True)
    return c
def region_rtree(c,r):
    x,y,X,Y=r
    return c.execute('SELECT id FROM spatial WHERE x0>=? AND x1<? AND y0>=? AND y1<?',(x,X,y,Y)).fetchall()
def region_xy(c,r,orb=None):
    x,y,X,Y=r
    if orb is None:return c.execute('SELECT id FROM r INDEXED BY xy WHERE x>=? AND x<? AND y>=? AND y<?',(x,X,y,Y)).fetchall()
    return c.execute('SELECT id FROM r INDEXED BY compound WHERE o=? AND x>=? AND x<? AND y>=? AND y<?',(orb,x,X,y,Y)).fetchall()
def region_morton(c,ranges,orb=None):
    out=[]
    for j in range(0,len(ranges),256):
        batch=ranges[j:j+256]
        sql='WITH q(lo,hi) AS (VALUES '+','.join('(?,?)' for _ in batch)+') SELECT r.id FROM q CROSS JOIN r INDEXED BY '+('spatial' if orb is None else 'compound')+' WHERE r.z BETWEEN q.lo AND q.hi'+(' AND r.o=?' if orb is not None else '')
        args=[x for ab in batch for x in ab]+([] if orb is None else [orb])
        out.extend(c.execute(sql,args).fetchall())
    return out
def ids(rows):return sorted(x[0] for x in rows)
def report(name,fn,truth,conn):
    warm,out=ms(fn);assert ids(out)==truth
    conn.execute('PRAGMA shrink_memory')
    cold,out=ms(fn,1);assert ids(out)==truth
    print(name,'warm_ms',round(warm,4),'after_shrink_ms',round(cold,4),'rows',len(out),flush=True)
def nearest(c,query,k=10):
    # exact finite-domain orbit dictionary. Rank occupied orbits, not records; SQL retrieves only k rows.
    dom=[x[0] for x in c.execute('SELECT DISTINCT o FROM r INDEXED BY orb')]
    rank=[];q=packkey(query)
    for o in dom: rank.append((distance(q,packkey(o)),o))
    rank.sort();out=[]
    for score,group in itertools.groupby(rank,key=lambda p:p[0]):
        os=[o for _,o in group]
        # globally deterministic tie-break id; skip no candidates.
        rows=c.execute('SELECT id FROM r INDEXED BY orb WHERE o IN ('+','.join('?' for _ in os)+') ORDER BY id LIMIT ?',os+[k-len(out)]).fetchall()
        out.extend((score,i[0]) for i in rows)
        if len(out)==k:break
    return out
def benchmark(n,cluster):
    p,w=data(n,cluster); os=np.fromiter((orbit(int(x)) for x in w),dtype='int64',count=n)
    print('\nCONFIG',n,'cluster',cluster,flush=True)
    with tempfile.TemporaryDirectory() as d:
        m=build(pathlib.Path(d)/'m.db',p,w,'morton');r=build(pathlib.Path(d)/'r.db',p,w,'rtree')
        rects=[('aligned',(256,256,320,320)),('unaligned',(273,287,338,352)),('stripe',(501,0,505,1024)),('large',(256,256,768,768))]
        # exact equal ID sets; output delivery included. Full scan independent NumPy reference.
        for name,box in rects:
            x,y,X,Y=box;match=(p[:,0]>=x)&(p[:,0]<X)&(p[:,1]>=y)&(p[:,1]<Y);truth=np.flatnonzero(match).tolist()
            cm,ran=ms(lambda:cover(box));print('REGION',name,'ranges',len(ran),'cover_ms',round(cm,4),flush=True)
            report('Morton',lambda:region_morton(m,ran),truth,m);report('Rtree',lambda:region_rtree(r,box),truth,r);report('xy Btree',lambda:region_xy(r,box),truth,r)
            if name in ('aligned','stripe'):
                o=int(os[np.flatnonzero(match)[0]]) if match.any() else int(os[0]);t=np.flatnonzero(match&(os==o)).tolist()
                report('Morton+orbit',lambda:region_morton(m,ran,o),t,m);report('xy+orbit',lambda:region_xy(r,box,o),t,r)
        q=int(w[n//2]);o=orbit(q);t=np.flatnonzero(os==o).tolist(); rots=rotations(q)
        report('canonical orbit lookup',lambda:m.execute('SELECT id FROM r INDEXED BY orb WHERE o=?',(o,)).fetchall(),t,m)
        report('raw rotation lookup',lambda:m.execute('SELECT id FROM r INDEXED BY raw WHERE w IN ('+','.join('?'*len(rots))+')',rots).fetchall(),t,m)
        # neighbor join indexed point lookup vs coordinate point lookup
        neigh=[i for i in range(min(n,256)) if p[i,0]<SIDE-1]
        def neighbors(mode):
            out=[]
            for i in neigh:
                x,y=map(int,p[i]);z=east(morton(x,y))
                if mode=='morton':rows=m.execute('SELECT id FROM r INDEXED BY spatial WHERE z=?',(z,)).fetchall()
                else:rows=r.execute('SELECT id FROM r INDEXED BY xy WHERE x=? AND y=?',(x+1,y)).fetchall()
                out.extend((i,j[0]) for j in rows)
            return sorted(out)
        tm,a=ms(lambda:neighbors('morton'));tr,b=ms(lambda:neighbors('xy'));assert a==b
        print('neighbor indexed join',len(neigh),'probes','morton_ms',round(tm,3),'xy_ms',round(tr,3),'pairs',len(a),flush=True)
        # finite-domain nearest lookup, independent vectorized all-row distance calculation.
        query=q ^ 0x03010201; qa=np.array(unword(query))
        letters=np.stack([(w>>(8*j))&255 for j in range(4)],axis=1)
        def brute():
            d=np.min(np.stack([((letters-np.roll(qa,k))**2).sum(axis=1) for k in range(4)]),axis=0)
            ix=np.lexsort((np.arange(n),d))[:10];return [(int(d[i]),int(i)) for i in ix]
        mt,a=ms(lambda:nearest(m,query));bt,b=ms(brute);assert a==b
        print('exact nearest top10 finite orbit+index_ms',round(mt,4),'numpy in-memory full array_ms',round(bt,4),'best_squared',a[0][0],flush=True)
        # prepared typed-key arithmetic on retrieved candidate rows, outputs all four correlations
        box=rects[0][1];x,y,X,Y=box
        candidates=r.execute('SELECT r.id,r.k FROM spatial CROSS JOIN r ON r.id=spatial.id WHERE x0>=? AND x1<? AND y0>=? AND y1<?',(x,X,y,Y)).fetchall()
        querykey=packkey(query);t=time.perf_counter_ns();res=[(i,correlations(k,querykey)) for i,k in candidates];kt=(time.perf_counter_ns()-t)/1e6
        for i,c in res:
            aa=unword(int(w[i]));bb=unword(query)
            assert unword(c)==[sum(aa[j]*bb[(3+j-h)%4] for j in range(4)) for h in range(4)]
        print('retrieved candidate computational key all-4 correlation_ms',round(kt,4),'rows',len(res),flush=True)
        # updates: same 128 IDs change coords and word, both indexes maintained in transaction; conversion included.
        rng=random.Random(99); changes=[(i,rng.randrange(SIDE),rng.randrange(SIDE),int(w[(i+11)%n])) for i in range(min(128,n))]
        for mode,c in [('morton',m),('rtree',r)]:
            t=time.perf_counter_ns()
            with c:
                for i,x,y,ww in changes:
                    o=orbit(ww);k=packkey(ww)
                    if mode=='morton':c.execute('UPDATE r SET x=?,y=?,w=?,o=?,k=?,z=? WHERE id=?',(x,y,ww,o,k,morton(x,y),i))
                    else:
                        c.execute('UPDATE r SET x=?,y=?,w=?,o=?,k=? WHERE id=?',(x,y,ww,o,k,i))
                        c.execute('UPDATE spatial SET x0=?,x1=?,y0=?,y1=? WHERE id=?',(x,x,y,y,i))
            print(mode,'128 update transaction_ms',round((time.perf_counter_ns()-t)/1e6,3),flush=True)
        for i,x,y,ww in changes:
            assert m.execute('SELECT x,y,w,o,k FROM r WHERE id=?',(i,)).fetchone()==r.execute('SELECT x,y,w,o,k FROM r WHERE id=?',(i,)).fetchone()==(x,y,ww,orbit(ww),packkey(ww))
            assert r.execute('SELECT x0,x1,y0,y1 FROM spatial WHERE id=?',(i,)).fetchone()==(x,x,y,y)
        m.close();r.close()
def checks():
    for y in range(SIDE):
        for x in (0,1,2,3,255,511,1022,1023):assert east(morton(x,y))==(morton(x+1,y) if x<1023 else None)
    rng=random.Random(42)
    for _ in range(100):
        x,y=rng.randrange(SIDE),rng.randrange(SIDE);X,Y=min(SIDE,x+rng.randrange(1,25)),min(SIDE,y+rng.randrange(1,25))
        rs=cover((x,y,X,Y));assert set(z for a,b in rs for z in range(a,b+1))=={morton(i,j) for i in range(x,X) for j in range(y,Y)}
    assert len({orbit(word(a)) for a in itertools.product(range(8),repeat=4)})==1044
    print('8192 masked east-boundary checks, 100 exact rectangle covers, 1044 C4 orbit representatives',flush=True)
if __name__=='__main__':
    checks()
    for n,cluster in [(4096,False),(65536,False),(262144,False),(65536,True)]:benchmark(n,cluster)
