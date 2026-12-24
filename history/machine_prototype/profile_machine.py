"""Separate more stable phase medians and a prepared compiled kernel comparator."""
from quotient_machine import *
from ctypes import c_void_p
def medphase(fn,reps=21):
    z=[fn()[2] for _ in range(reps)]
    return dict(zip(PHASES,[round(statistics.median(row)/1e6,6) for row in zip(*z)]))
rng=np.random.default_rng(20261224)
for n in (384,6144):
    x=rng.integers(0,8,n,dtype=np.uint32)
    sig=Sigil(frozenset(i for i in range(1,n+1) if n%i==0))
    for name in ('A','B'):
        events=journeys()[name]
        for po in ((GREEDY,FULL) if name=='A' else (GREEDY,JOIN,ORACLE,FULL)):
            for be in ('packed','array','compiled'):
                if be=='compiled':
                    f=lambda:compiled(compiled_input(x,events,sig),po,sig)
                    g=lambda:compiled(compiled_input(x,events,sig),po,sig,True)
                else:
                    f=lambda:run(x,events,be,po,sig)
                    g=lambda:run(x,events,be,po,sig,profile=True)
                res=f();ref=run(x,events,'array',po,sig)
                assert np.array_equal(res[0],ref[0]) and res[1][:7]==ref[1][:7]
                print(n,name,PN[po],be,'median end_to_end ms',median(f,21),'phase medians ms',medphase(g))
# repeated prepared calculation with no per-journey planner/verification; compare explicitly.
many=LIB.prepared_many
many.argtypes=[POINTER(c_uint32),c_int,POINTER(c_int),c_int,c_int,POINTER(c_uint32)]
many.restype=None
d=12; reps=1000
A=rng.integers(0,32,(reps,d),dtype=np.uint32);words=[pack(x) for x in A]
for k in (1,4,8,16):
    es=steps(k);ev=np.array(es,dtype=np.int32).ravel();out=np.empty_like(A)
    def pyker():
        ans=[]
        for v in words:
            for op,j in es:v=operation(v,d,op,j,'packed')
            ans.append(unpack(v,d))
        return np.stack(ans)
    def cp():
        many(A.ctypes.data_as(POINTER(c_uint32)),d,ev.ctypes.data_as(POINTER(c_int)),len(es),reps,out.ctypes.data_as(POINTER(c_uint32)))
    cp();assert np.array_equal(out,pyker())
    print('prepared kernel rounds',k,'packed per journey ms',median(pyker,7)/reps,'compiled per journey ms',median(cp,7)/reps)
