"""Exact finite orbit indexing with query-relative cached rank; no approximation."""
from database import *
domain=np.array(sorted({orbit(word(a)) for a in itertools.product(range(8),repeat=4)}),dtype=np.int64)
coords=np.stack([(domain>>(8*j))&255 for j in range(4)],axis=1)
def scores(query):
    v=np.array(unword(query))
    return np.min(np.stack([((coords-np.roll(v,k))**2).sum(axis=1) for k in range(4)]),axis=0)
def indexed(c,s,k=10):
    out=[]
    for v in sorted(set(s)):
        if v==0:continue # require non-equivalent nearest representatives
        os=domain[s==v].tolist()
        rows=c.execute('SELECT id FROM r INDEXED BY orb WHERE o IN ('+','.join('?'*len(os))+') ORDER BY id LIMIT ?',os+[k-len(out)]).fetchall()
        out.extend((int(v),row[0]) for row in rows)
        if len(out)==k:break
    return out
def topk(d,k=10):
    d=np.where(d==0,999,d);cut=np.partition(d,k-1)[k-1]
    less=np.flatnonzero(d<cut);same=np.flatnonzero(d==cut)[:k-len(less)]
    ix=np.concatenate([less,same]);ix=ix[np.lexsort((ix,d[ix]))]
    return [(int(d[i]),int(i)) for i in ix]
for n in (4096,65536,262144):
    p,w=data(n);t=time.perf_counter_ns()
    os=np.fromiter((orbit(int(x)) for x in w),dtype='int64',count=n)
    classes=np.searchsorted(domain,os)
    columns=np.stack([(w>>(8*j))&255 for j in range(4)],axis=1)
    prep=(time.perf_counter_ns()-t)/1e6
    with tempfile.TemporaryDirectory() as td:
        path=pathlib.Path(td)/'orbit.db';c=sqlite3.connect(path);t=time.perf_counter_ns()
        c.execute('create table r(id integer primary key,o integer)');c.executemany('insert into r values(?,?)',enumerate(os.tolist()));c.execute('create index orb on r(o)');c.commit()
        build=(time.perf_counter_ns()-t)/1e6
        print('N',n,'class prep_ms',round(prep,3),'index build_ms',round(build,3),'db bytes',path.stat().st_size)
        for q in [int(w[n//2]),0x01070602]:
            qr=np.array(unword(q))
            def full():return topk(np.min(np.stack([((columns-np.roll(qr,j))**2).sum(axis=1) for j in range(4)]),axis=0))
            s=scores(q)
            a,ref=ms(full,5);b,v=ms(lambda:topk(s[classes]),5);assert ref==v
            d,v=ms(lambda:indexed(c,s),5);assert ref==v
            e,v=ms(lambda:indexed(c,scores(q)),5);assert ref==v
            print('query',hex(q),'min/max',ref[0][0],ref[-1][0],'full_scan_ms',round(a,4),'precomp_class_vector_scan_ms',round(b,4),'indexed_cached_score_ms',round(d,4),'indexed_including_scores_ms',round(e,4))
        print('plan',c.execute('explain query plan select id from r indexed by orb where o=?',(0,)).fetchall());c.close()
