"""Exploratory cross-geometry product and dense phase filters."""
from complementary import *
def main():
    rng=np.random.default_rng(20261224); B=2**32; M=B**48-1; N=1000
    a=rng.integers(0,8,(N,12),dtype=np.int64); b=rng.integers(0,8,(N,16),dtype=np.int64)
    k=rng.integers(1,5,(3,4),dtype=np.int64)
    assert max(a.sum(axis=1)*b.sum(axis=1))*math.prod(k.sum(axis=1))<B-1
    def numpy_path():
        t=time.perf_counter_ns()
        aa=a.reshape(N,3,4).transpose(0,2,1); bb=b.reshape(N,4,4).transpose(0,2,1)
        matrices=k[:,np.mod(np.arange(4)[:,None]-np.arange(4),4)]
        t1=time.perf_counter_ns()
        # 4 phase lags, 4 columns, 3 rows. No individual query loop.
        out=np.stack([np.einsum('ntu,ntv->nvu',aa,np.roll(bb,d,axis=1)) for d in range(4)],axis=1).reshape(N,4,12)
        for mat in matrices: out=mat@out
        t2=time.perf_counter_ns()
        out=out.reshape(N,48)
        return out,[t1-t,t2-t1,time.perf_counter_ns()-t2]
    def packed_path():
        t=time.perf_counter_ns()
        pa=[]; pb=[]
        for ar,br in zip(a,b):
            xa=[0]*39; xb=[0]*46
            for h in range(4):
                for u in range(3): xa[u+12*h]=ar[h+4*u]
                for v in range(4): xb[3*v+12*((-h)%4)]=br[h+4*v]
            pa.append(pack(xa,B)); pb.append(pack(xb,B))
        pk=[sum(int(row[d])*B**(12*d) for d in range(4)) for row in k]
        t1=time.perf_counter_ns()
        out=[x*y%M for x,y in zip(pa,pb)]
        for kernel in pk: out=[x*kernel%M for x in out]
        t2=time.perf_counter_ns()
        out=np.array([unpack(x,48,B) for x in out],dtype=np.int64)
        return out,[t1-t,t2-t1,time.perf_counter_ns()-t2]
    ref=np.asarray([cross_ref(ar.tolist(),br.tolist()) for ar,br in zip(a,b)]).reshape(N,4,12)
    for row in k: ref=np.stack([sum(int(row[h])*ref[:,(d-h)%4,:] for h in range(4)) for d in range(4)],axis=1)
    for name,fn in [('numpy batched einsum',numpy_path),('packed cross product',packed_path)]:
        times=[]
        for i in range(7):
            out,p=fn(); assert np.array_equal(out,ref.reshape(N,48)); times.append(p)
        print(name,'1000 distinct journeys, cross-product + 3 dense phase filters, median ms',round(statistics.median(map(sum,times))/1e6,3),'phases', [round(statistics.median(row)/1e6,3) for row in zip(*times)])
if __name__=='__main__': main()
