import numpy as np,ctypes as ct,time,statistics
lib=ct.CDLL('./direct.so')
arr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
lib.add.argtypes=[ct.c_int]*3+[arr]*3
lib.add.restype=None
def check(b):
    if not b: raise ValueError('mismatch')
def hist(a,n):
    z=np.zeros((3,n))
    for x,w in a:z[:,x%n]+=(w,w*x,w*x*x)
    return z
def decode(o):
    c,u,s=np.rint(o).astype(np.int64)
    n=len(c);k=np.arange(n)
    return np.array([c,(u-k*c)//n,(s-2*k*u+k*k*c)//(n*n)])
def direct(a,b):
    n=a.shape[1];z=np.zeros_like(a)
    lib.add(n,0,n,a,b,z)
    return decode(z)
def fft(a,b):
    c,u,s=np.fft.rfft(a)
    d,v,r=np.conj(np.fft.rfft(b))
    return decode(np.fft.irfft([c*d,u*d-c*v,s*d-2*u*v+c*r],n=a.shape[1]))
def cube(a,b,n,H):
    t=(H+n-1)//n
    P=sum(w for x,w in a)*sum(w for x,w in b)
    if not P:return np.zeros((3,n),np.int64)
    bits=(1+P*max(1,4*t,4*t*(4*t-1)//2)).bit_length()
    m=(1<<(bits*n))-1
    def word(v,e):
        return sum(w<<(bits*(t*n+e*x)) for x,w in v)%(m**3)
    z=word(a,1)*word(b,-1)% (m**3)
    out=[]
    for _ in range(3):
        z,r=divmod(z,m)
        out.append(np.array([(r>>(bits*i))&((1<<bits)-1) for i in range(n)],dtype=np.int64))
    c,l,h=out
    return np.array([c,l-2*t*c,2*h+(1-4*t)*l+4*t*t*c])
def oracle(a,b,n):
    z=np.zeros((3,n),dtype=np.int64)
    for x,w in a:
        for y,v in b:
            q,k=divmod(x-y,n)
            z[:,k]+=(w*v,w*v*q,w*v*q*q)
    return z
def replay():
    rng=np.random.default_rng(42)
    for n in [1,3,12,48,192,768]:
        H=2*n
        def draws(l):return [(int(rng.integers(-H,H+1)),int(rng.integers(1,4))) for _ in range(l)]
        for a,b in [([],[(1,1)]),([(-H,1),(H,1)],[(0,1)]), ([(0,2)],[(0,1)])]+[(draws(9),draws(11)) for _ in range(10)]:
            want=oracle(a,b,n)
            for z in [cube(a,b,n,H),direct(hist(a,n),hist(b,n)),fft(hist(a,n),hist(b,n))]:check(np.array_equal(z,want))
        if n<12:continue
        a,b=draws(n),draws(n);A,B=hist(a,n),hist(b,n)
        start=time.perf_counter_ns();z=np.zeros_like(A);lib.add(n,0,n,A,B,z)
        init=(time.perf_counter_ns()-start)/1000
        times=[[] for _ in range(4)]
        for i,(x,_) in enumerate(draws(33)):
            old,w=a[i%n];a[i%n]=(x,w)
            def inc():
                for p,e in [(old,-w),(x,w)]:
                    D[:,p%n]=(e,e*p,e*p*p)
                    lib.add(n,p%n,1,D,B,z)
                    D[:,p%n]=0
                return decode(z)
            D=np.zeros_like(A)
            A[:,old%n]-=(w,w*old,w*old*old)
            A[:,x%n]+=(w,w*x,w*x*x)
            for j,f in enumerate([inc,lambda:direct(A,B),lambda:fft(A,B),lambda:cube(a,b,n,H)]):
                t=time.perf_counter_ns();got=f();elapsed=(time.perf_counter_ns()-t)/1000
                if i:times[j].append(elapsed)
                if not j:want=got
                else:check(np.array_equal(got,want))
        print(n,'initial cache us',round(init,2),'inc direct fft cube us',*[round(statistics.median(v),2) for v in times])
if __name__=='__main__':replay()
