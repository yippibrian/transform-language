"""Exploratory exact arithmetic, no registered experiment."""
import math, random, time, statistics, ctypes, pathlib
import numpy as np

def pack(a,B):
    w=0
    for v in reversed(a): w=w*B+int(v)
    return w
def unpack(w,d,B):
    a=[]
    for _ in range(d): w,v=divmod(w,B); a.append(v)
    assert w==0
    return a
def fold(a,d):
    assert len(a)%d==0
    return [sum(a[i::d]) for i in range(d)]
def conv(a,b):
    d=len(a); assert len(b)==d
    return [sum(a[j]*b[(i-j)%d] for j in range(d)) for i in range(d)]
def crt(a,m,b,n):
    g=math.gcd(m,n); assert (b-a)%g==0
    return (a+m*((b-a)//g*pow(m//g,-1,n//g)%(n//g)))%math.lcm(m,n)
class Alphabet:
    def __init__(self,B):
        self.B=B; self.m={d:B**d-1 for d in (4,8,12,16,24,48)}
        self.f=B**8-B**4+1; self.g=B**16-B**8+1
        self.L=math.lcm(self.m[12],self.m[16])
        assert self.L*self.f*self.g==self.m[48]
        assert math.gcd(self.L,self.f*self.g)==math.gcd(self.f,self.g)==1
        self.port=(self.m[12],self.m[16],self.f)
        self.m128=math.lcm(self.m[12],self.m[8])
        self.inv128=pow(self.m[12]//self.m[4],-1,self.m[8]//self.m[4])
        self.inv24=pow(self.m128,-1,self.f)
    def q24(self,r):
        a,b,f=r
        if not all(0<=v<m for v,m in zip(r,self.port)) or (a-b)%self.m[4]:
            raise ValueError("inconsistent or noncanonical quotient words")
        # mod 8 is already contained in mod 16.  Never forms full wheel.
        b=b%self.m[8]
        z=a+self.m[12]*(((b-a)//self.m[4])*self.inv128%(self.m[8]//self.m[4]))
        return z+self.m128*((f-z)*self.inv24%self.f)
    def q48(self,r):
        a,b,f,g=r
        return crt(crt(crt(a,self.m[12],b,self.m[16]),self.L,f,self.f),self.L*self.f,g,self.g)
def cross(a,b,B):
    A=pack([0],B); C=0
    for t in range(4):
        for u in range(3): A+=a[t+4*u]*B**(u+12*t)
        for v in range(4): C+=b[t+4*v]*B**(3*v+12*((-t)%4))
    return A*C%(B**48-1)
def cross_ref(a,b):
    return [sum(a[t+4*u]*b[(t-d)%4+4*v] for t in range(4))
            for d in range(4) for v in range(4) for u in range(3)]
def fill_minimal(r,c,interior):
    # r is 3 row sums, c is 4 column sums; six selected cells.
    a=[[0]*4 for _ in range(3)]
    for i in range(2):
        for j in range(3): a[i][j]=interior[i*3+j]
        a[i][3]=r[i]-sum(a[i][:3])
    for j in range(4): a[2][j]=c[j]-a[0][j]-a[1][j]
    assert sum(a[2])==r[2] and min(map(min,a))>=0
    return a

def checks():
    rng=random.Random(20261224)
    for B in (2,3,5,10,256,2**32):
        z=Alphabet(B)
        for _ in range(100):
            w=rng.randrange(z.m[48]); rr=tuple(w%m for m in (*z.port,z.g))
            assert z.q48(rr)==w and z.q24(rr[:3])==w%z.m[24]
    print('600 exact arbitrary packed-ring CRT/partial reconstruction checks, bases 2,3,5,10,256,2^32')
    B=2**32; z=Alphabet(B)
    try: z.q24((0,1,0))
    except ValueError: print("inconsistent shared mod4 rejected")
    else: raise AssertionError("inconsistent input accepted")
    for p,q in [([0,4],[16,36]),([24,32],[0,8])]:
        a=[int(i in p) for i in range(48)]; b=[int(i in q) for i in range(48)]
        x,y=pack(a,B),pack(b,B)
        print('witness',p,q,'equal residues',[(name,x%m==y%m) for name,m in [('12',z.m[12]),('16',z.m[16]),('F24',z.f),('24',z.m[24]),('F48',z.g)]])
        assert fold(a,12)==fold(b,12) and fold(a,16)==fold(b,16)
    count=0
    for _ in range(100):
        a=[rng.randrange(5) for _ in range(48)]
        r=fold(a,12); c=fold(a,16)
        for t in range(4):
            mat=[[a[t+4*((4*u+9*v)%12)] for v in range(4)] for u in range(3)]
            assert fill_minimal([r[t+4*u] for u in range(3)],[c[t+4*v] for v in range(4)],
                                [mat[u][v] for u in range(2) for v in range(3)])==mat
            count+=1
        # Rich, dense kernels, repeated arithmetic entirely within independent alphabets.
        w=pack(a,B); r=tuple(w%m for m in (*z.port,z.g)); mass=sum(a)
        for j in range(3):
            k=[rng.randrange(2) for _ in range(48)]; mass*=sum(k); assert mass<B-1
            kw=pack(k,B); a=conv(a,k); r=tuple(x*kw%m for x,m in zip(r,(*z.port,z.g)))
            assert unpack(z.q48(r),48,B)==a
            assert unpack(z.q24(r[:3]),24,B)==fold(a,24)
            for d,x in zip((12,16),r): assert unpack(x,d,B)==fold(a,d)
        # Cross geometry product with independently drawn inputs, not joint source recovery.
        a=[rng.randrange(8) for _ in range(12)]; b=[rng.randrange(8) for _ in range(16)]
        w=cross(a,b,B); expected=cross_ref(a,b); assert unpack(w,48,B)==expected
        # Dense phase weighting (four phase lags), then another dense phase convolution.
        for j in range(3):
            k=[rng.randrange(1,5) for _ in range(4)]
            # conservative mass guard before multiplication
            assert sum(expected)*sum(k)<B-1
            w=w*sum(k[d]*B**(12*d) for d in range(4))%z.m[48]
            expected=[sum(k[h]*expected[((d-h)%4)*12+i] for h in range(4)) for d in range(4) for i in range(12)]
            assert unpack(w,48,B)==expected
    print(count,'minimal cell reconstructions; 300 sustained dense-convolution steps, 100 cross products and 300 phase filters verified against direct loops')
    # Low prime witness: scalar moduli have exact CRT even at base 2,3; polynomial
    # CRT over characteristic 2/3 does not share this guarantee.
    print('base 256 alphabet sizes bits',[(m.bit_length()) for m in (*Alphabet(256).port,Alphabet(256).g)])

def bench():
    rng=np.random.default_rng(20261224); B=2**32; z=Alphabet(B)
    N=1000; src=rng.integers(0,5,(N,48),dtype=np.int64)
    kernels=rng.integers(0,2,(3,48),dtype=np.int64)
    assert max(src.sum(axis=1))*math.prod(kernels.sum(axis=1))<B-1
    ds=(12,16,24)
    goal=lambda a: np.concatenate([a.reshape(N,48//d,d).sum(axis=1) for d in ds],axis=1)
    def matrices(d):
        return np.array([np.asarray(fold(k.tolist(),d))[np.mod(np.arange(d)[:,None]-np.arange(d),d)] for k in kernels])
    def array_run(mode):
        t=time.perf_counter_ns()
        if mode=='full':
            x=src.copy(); ks=matrices(48)
        else:
            x=[src.reshape(N,48//d,d).sum(axis=1) for d in (24,16)]; ks=[matrices(d) for d in (24,16)]
        t1=time.perf_counter_ns()
        if mode=='full':
            for k in ks: x=x@k.T
        else:
            for i in range(2):
                for k in ks[i]: x[i]=x[i]@k.T
        t2=time.perf_counter_ns()
        if mode=='full': out=goal(x)
        else: out=np.concatenate([x[0].reshape(N,2,12).sum(axis=1),x[1],x[0]],axis=1)
        return out,[t1-t,t2-t1,time.perf_counter_ns()-t2]
    def packed_run(mode):
        t=time.perf_counter_ns()
        mods=(z.m[48],) if mode=='full' else z.port if mode=='complement' else (z.m[24],z.m[16])
        x=[[w%m for m in mods] for w in map(lambda a:pack(a,B),src)]
        # materialize kernels once; no coefficient extraction during operation
        ks=[[w%m for m in mods] for w in map(lambda a:pack(a,B),kernels)]
        t1=time.perf_counter_ns()
        for k in ks: x=[[a*b%m for a,b,m in zip(row,k,mods)] for row in x]
        t2=time.perf_counter_ns()
        if mode=='full': out=[sum([unpack(row[0]%z.m[d],d,B) for d in ds],[]) for row in x]
        elif mode=='complement': out=[unpack(a,12,B)+unpack(b,16,B)+unpack(z.q24((a,b,f)),24,B) for a,b,f in x]
        else: out=[unpack(a%z.m[12],12,B)+unpack(b,16,B)+unpack(a,24,B) for a,b in x]
        out=np.asarray(out,dtype=np.int64)
        return out,[t1-t,t2-t1,time.perf_counter_ns()-t2]
    truth,_=array_run('full')
    funcs=[('numpy full',lambda:array_run('full')),('numpy quotient24+16',lambda:array_run('quotient')),
           ('packed full',lambda:packed_run('full')),('packed 12+16+Phi24',lambda:packed_run('complement')),
           ('packed 24+16',lambda:packed_run('quotient'))]
    libpath=pathlib.Path(__file__).with_name('dense_kernel.so')
    if libpath.exists():
        lib=ctypes.CDLL(str(libpath)); fn=lib.run
        P=np.ctypeslib.ndpointer(dtype=np.int64,flags='C_CONTIGUOUS')
        fn.argtypes=[P,P,P,ctypes.c_int,ctypes.c_int]; fn.restype=None
        def native(mode):
            t=time.perf_counter_ns(); out=np.empty((N,52),dtype=np.int64); t1=time.perf_counter_ns()
            fn(src,kernels,out,N,mode)
            return out,[t1-t,time.perf_counter_ns()-t1,0]
        funcs.extend([('C++ full',lambda:native(0)),('C++ quotient24+16',lambda:native(1))])
    for name,fun in funcs:
        samples=[]
        for _ in range(7):
            out,ph=fun(); assert np.array_equal(truth,out); samples.append(ph)
        print(name,'1000 distinct journeys median ms',round(statistics.median(map(sum,samples))/1e6,3),
              'phase medians', [round(statistics.median(row)/1e6,3) for row in zip(*samples)])
if __name__=='__main__': checks(); bench()
