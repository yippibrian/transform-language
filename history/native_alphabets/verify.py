import ctypes,itertools,random,pathlib
from ctypes import c_uint64 as U,c_uint32 as W,POINTER
lib=ctypes.CDLL(str(pathlib.Path(__file__).with_name("native.so")))
for f in (lib.test_red64,lib.test_red64_mask,lib.test_red64_wide):f.argtypes=[U,U];f.restype=U
lib.test_red128.argtypes=[U,U,U,U,POINTER(U)];lib.test_red128.restype=None
for name in ('test_mul128','test_gmp'):
    f=getattr(lib,name);f.argtypes=[U,U,U,U,POINTER(U)];f.restype=None
lib.test_key.argtypes=[W,W];lib.test_key.restype=W
lib.test_linear.argtypes=[W,W];lib.test_linear.restype=U
mask=(1<<64)-1; p64=(1<<64)-(1<<32)+1;p128=(1<<128)-(1<<64)+1
rng=random.Random(20261224);out=(U*2)()
def unfold(xs,bits):return sum(v<<(bits*i) for i,v in enumerate(xs))
def run128(fn,args):
    fn(*args,out);return out[0]+(out[1]<<64)
edges=[0,1,2,(1<<32)-1,1<<32,(1<<32)+1,mask-1,mask]
for v in itertools.product(edges,repeat=4):
    # four 32-bit limbs for raw 128, then four 64-bit limbs for raw 256
    a=unfold([x&((1<<32)-1) for x in v],32)
    assert all(f(a&mask,a>>64)==a%p64 for f in (lib.test_red64,lib.test_red64_mask,lib.test_red64_wide))
    b=unfold(v,64)
    assert run128(lib.test_red128,v)==b%p128
for i in range(50000):
    v=[rng.getrandbits(64) for _ in range(4)]
    a=unfold(v[:2],64);b=unfold(v,64)
    assert all(f(*v[:2])==a%p64 for f in (lib.test_red64,lib.test_red64_mask,lib.test_red64_wide))
    assert run128(lib.test_red128,v)==b%p128
    x=unfold(v[:2],64);y=unfold(v[2:],64)
    assert run128(lib.test_mul128,v)==x*y%p128
    assert run128(lib.test_gmp,v)==x*y%p128
for a,b in itertools.product([0,1,p128-1,p128,p128+1,(1<<128)-1,1<<64],repeat=2):
    v=[a&mask,a>>64,b&mask,b>>64]
    assert run128(lib.test_mul128,v)==a*b%p128
    assert run128(lib.test_gmp,v)==a*b%p128
print("raw 128/256-bit reducers: each 4096 edge + 50,000 random checks; both G multipliers 50,049 independent Python integer comparisons")
for i in range(20000):
    a=[rng.randrange(8) for _ in range(4)]; b=[rng.randrange(8) for _ in range(4)]
    aa,bb=unfold(a,8),unfold(b,8)
    linear=[sum(a[j]*b[3-k+j] for j in range(4) if 0<=3-k+j<4) for k in range(7)]
    cyclic=[sum(a[j]*b[(3+j-k)%4] for j in range(4)) for k in range(4)]
    assert lib.test_linear(aa,bb)==unfold(linear,8)
    assert lib.test_key(aa,bb)==unfold(cyclic,8)
print("20,000 independent 7-lag linear + 4-lag cyclic key comparisons")
lib.test_exhaustive.argtypes=[];lib.test_exhaustive.restype=U
assert lib.test_exhaustive()==4096**2
print("16,777,216 exhaustive alphabet-8 key pairs checked by compiled coordinate reference for cyclic outputs and nearest rotational distance")
lib.test_distance.argtypes=[W,W];lib.test_distance.restype=ctypes.c_uint
for _ in range(10000):
    a=[rng.randrange(8) for _ in range(4)];b=[rng.randrange(8) for _ in range(4)]
    ref=min(sum((a[j]-b[(j+k)%4])**2 for j in range(4)) for k in range(4))
    assert lib.test_distance(unfold(a,8),unfold(b,8))==ref
print("10,000 independent Python nearest-distance cases")
# guard counterexample: 4*8*8=256, spills over an 8-bit field; unsupported.
a=unfold([8]*4,8)
actual=lib.test_linear(a,a)
assert ((actual>>24)&255)!=256
print("carry guard example alphabet value 8 gives central coefficient 256, not representable in one byte")
