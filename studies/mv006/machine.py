"""Bounded exploratory collection Fold–Spin. Times are in signed tick units."""
from pathlib import Path
import ctypes as ct
import numpy as np

def require(ok,what):
    if not ok:raise ValueError(what)

lib=ct.CDLL(str(Path(__file__).with_name('kernel.so')))
f64=np.ctypeslib.ndpointer(dtype=np.float64, flags=('C_CONTIGUOUS',))
i64=np.ctypeslib.ndpointer(dtype=np.int64, flags=('C_CONTIGUOUS',))
lib.direct.argtypes=[ct.c_int,f64,f64,ct.c_int,f64]
lib.batch.argtypes=[ct.c_int,f64,f64,ct.c_int,i64,ct.c_int,f64,f64]
lib.direct.restype=lib.batch.restype=None

def fold(h,d):
    if h.shape[-1]==d:return h
    require(h.shape[-1]%d==0,'resolution must divide carrier')
    return h.reshape(*h.shape[:-1],-1,d).sum(axis=-2)

def simd(h,s):
    out=np.empty_like(h[0])
    lib.direct(h.shape[-1],h[0],h[1],s,out)
    return out

def fft(h,s):
    a,u,b,v=np.fft.rfft(h.reshape(4,-1),axis=1)
    if s==1:b,v=b.conj(),v.conj()
    z=np.fft.irfft(np.array([a*b,u*b-s*a*v]),n=h.shape[-1])
    require(np.max(abs(z-np.rint(z)))<0.01,'FFT residual')
    return np.rint(z)

def lanes(max_mass_a,max_mass_b,H):
    P=int(max_mass_a)*int(max_mass_b)
    L=1<<max(1,(4*H*P).bit_length())
    # Each outer digit stores C + L*(D+2HC) + L^2*high.
    bound=P*(1+2*H*L)**2
    return L, max(1,((bound+1).bit_length()+7)//8)

def packed(h,s,H):
    if not h[0,0].any() or not h[1,0].any():return np.zeros_like(h[0])
    n=h.shape[-1]
    L,w=lanes(int(h[0,0].sum()),int(h[1,0].sum()),H)
    def enc(v,sign,order):
        return int.from_bytes(b''.join((int(v[0,i])+L*(H*int(v[0,i])+sign*int(v[1,i]))).to_bytes(w,'little')
                                       for i in order),'little')
    a=enc(h[0],1,range(n))
    b=enc(h[1],-s,((-s*i)%n for i in range(n)))
    z=((a*b)%((1<<(8*w*n))-1)).to_bytes(w*n,'little')
    out=np.empty((2,n))
    for i in range(n):
        q=int.from_bytes(z[i*w:i*w+w],'little')
        c=q%L
        out[:,i]=c,(q//L)%L-2*H*c
    return out

def histograms(n,events):
    h=np.zeros((2,2,n))
    for side,x,w in events:
        h[side,0,x%n]+=w
        h[side,1,x%n]+=x*w
    return h

def plan(ds,H,mass):
    from math import lcm
    n=lcm(*ds)
    require(min(ds)>0 and mass>0 and H>0 and 4*H*mass**2 < 2**52,'outside bounded replay')
    # If only d|n is needed, the quotient by n is sufficient.
    from itertools import combinations
    maximal=sorted({d for d in ds if not any(e!=d and e%d==0 for e in ds)})
    L,w=lanes(mass,mass,H)
    return dict(carrier=n,maximal=maximal,packed_bytes_per_bin=w,inner_stride=L,
                table_lower_log2=n if mass>=n else None)

class Engine:
    """Trusted trace kernel. Raw source ownership and edit validation are external."""
    def __init__(self,policy,n,events,H,ds):
        self.n=n;self.policy=policy;self.H=H
        self.h=histograms(n,events)
        self.cache=np.empty(0)
        self.memo={}
        self.idx={d:np.arange(d) for d in ds}
        self.tables={}
        if policy=='table':
            for d,k in self.idx.items():
                for sign in (-1,1):
                    self.tables[d,sign]=(sign*k[None,:]+k[:,None])%d
        if policy=='incremental':
            self.cache=np.stack([simd(self.h,s) for s in (1,-1)])
        self.sums=self.h[:,1].sum(axis=1)
        self.mass=self.h[:,0].sum(axis=1)

    def edit(self,edits):
        if not len(edits):return
        self.memo.clear()
        lib.batch(self.n,self.h,self.cache,len(edits),edits,2 if self.cache.size else 0,self.sums,self.mass)

    def planes(self,d,s):
        if self.cache.size:return fold(self.cache[int(s<0)],d)
        key=(d,s)
        if key not in self.memo:
            h=fold(self.h,d)
            if self.policy=='packed':z=packed(h,s,self.H)
            elif self.policy=='square':z=square(h,s,self.H)
            else:z={'simd':simd,'table':simd,'fft':fft}[self.policy](h,s)
            self.memo[key]=z
        return self.memo[key]

    def query(self,d,sa,ta,sb,tb):
        # Frames x -> sa*x+ta and y -> sb*y+tb. No payload shuffling on turns.
        k=self.idx[d]; shift=ta-tb
        c,u=self.planes(d,sa*sb)
        def index(sign,t):
            return self.tables[d,sign][t%d] if self.tables else (sign*k+t)%d
        ix=index(sa,-sa*shift)
        count=c[ix].astype(np.int64)
        first=sa*u[ix].astype(np.int64)+shift*count
        winding=(first-k*count)//d
        totals=[]
        for side,e,t in ((0,sa,ta),(1,sb,tb)):
            mass=int(self.mass[side])
            total=e*int(self.sums[side])+mass*t
            dist=fold(self.h[side,0],d)
            spin=(total-int(dist@index(e,t)))//d
            totals.append((mass,total,spin))
        return count,winding,totals

    def payload(self):
        return sum(v.nbytes for v in self.tables.values())+self.h.nbytes+self.cache.nbytes+sum(v.nbytes for v in self.memo.values())+self.sums.nbytes+self.mass.nbytes+sum(v.nbytes for v in self.idx.values())

def oracle(events,d,sa,ta,sb,tb):
    """Independent small replay directly on lifted records, including negative times."""
    streams=[[],[]]
    for i,x,w in events:
        streams[i].append(((sa*x+ta if i==0 else sb*x+tb),w))
    count=[0]*d;wind=[0]*d
    for x,a in streams[0]:
        for y,b in streams[1]:
            q,r=divmod(int(x-y),d)
            count[r]+=a*b
            wind[r]+=a*b*q
    return np.array(count),np.array(wind),[(sum(w for _,w in v),sum(x*w for x,w in v),
               sum((x//d)*w for x,w in v)) for v in streams]

def square_width(d,H,P):
    t=(H+d-1)//d
    return t,max(1,((4*t*P+1).bit_length()+7)//8)

def square(h,s,H):
    if not h[0,0].any() or not h[1,0].any():return np.zeros_like(h[0])
    # Shift BOTH signed inputs up by t*d before multiplying. No negative digits.
    d=h.shape[-1]
    t,w=square_width(d,H,int(h[0,0].sum())*int(h[1,0].sum()))
    require(w in (1,2,4,8) or w<8,'experiment uses at most 64-bit lanes')
    w=next(i for i in (1,2,4,8) if i>=w)
    bits=8*w*d;m=(1<<bits)-1
    k=np.arange(d)
    def encode(v,sign):
        c,z=v[:,(sign*k)%d].astype(np.int64)
        spins=t*c+(sign*z-k*c)//d
        def pack(vals):return int.from_bytes(vals.astype('<u'+str(w)).tobytes(),'little')
        return pack(c)+m*pack(spins)
    z=encode(h[0],1)*encode(h[1],-s)
    # X=1+m. Reduce the four base-X pieces using X^j = 1+j*m mod m^2.
    a=z&m
    b=0
    for j in (1,2,3):
        z>>=bits
        v=z&m
        a+=v
        b+=j*v
    while a>=m:
        a-=m
        b+=1
    while b>=m:b-=m
    def unpack(v):return np.frombuffer(v.to_bytes(w*d,'little'),dtype='<u'+str(w)).astype(np.int64)
    c=unpack(a)
    f=unpack(b)-2*t*c
    return np.array([c,k*c+d*f],dtype=np.float64)

class Charts:
    """Maintain only the divisibility-maximal requested views."""
    def __init__(self,ds,events,H):
        self.views={m:Engine('incremental',m,events,H,[d for d in ds if m%d==0])
                    for m in set(ds) if not any(e!=m and e%m==0 for e in ds)}
    def query(self,d,*args):
        return next(v for m,v in self.views.items() if m%d==0).query(d,*args)
    def edit(self,e):
        for v in self.views.values():v.edit(e)
    def payload(self):return sum(v.payload() for v in self.views.values())
