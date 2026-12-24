import ctypes as c, pathlib,random
from ctypes import c_uint64 as U, POINTER
lib=c.CDLL(str(pathlib.Path(__file__).with_name('native.so')))
lib.portfolio_step.argtypes=[POINTER(U),POINTER(U),U,c.c_int];lib.portfolio_step.restype=c.c_int
lib.portfolio_q24.argtypes=[POINTER(U),POINTER(U)];lib.portfolio_q24.restype=c.c_int
B=16; mods=[B**12-1,B**16-1,B**8-B**4+1,B**16-B**8+1]
rng=random.Random(20261224);out=(U*2)()
def word(a):return sum(v*B**i for i,v in enumerate(a))
def residues(a):return [word(a)%m for m in mods]
def conv(a,b):return [sum(a[j]*b[(i-j)%48] for j in range(48)) for i in range(48)]
def q24(a):return word([a[i]+a[i+24] for i in range(24)])
for i in range(1000):
    a=[0]*48
    for _ in range(rng.randrange(1,4)):a[rng.randrange(48)]+=1
    x=residues(a);s=(U*5)(*x,sum(a)); s2=(U*5)(*x[:3],0,sum(a))
    assert lib.portfolio_q24(s2,out)==1 and out[0]+(out[1]<<64)==q24(a)
    for j in range(5):
        k=[0]*48
        for _ in range(2 if j in (1,3) else 1):k[rng.randrange(48)]+=1
        kk=(U*4)(*residues(k));assert lib.portfolio_step(s,kk,sum(k),1)==lib.portfolio_step(s2,kk,sum(k),0)==1
        a=conv(a,k); assert list(s)[:4]==residues(a) and s[4]==sum(a)
        assert list(s2)[:3]==residues(a)[:3] and s2[3]==0
        assert lib.portfolio_q24(s2,out)==1 and out[0]+(out[1]<<64)==q24(a)
    k=[0]*48;k[0]=14
    old=list(s2);assert lib.portfolio_step(s2,(U*4)(*residues(k)),14,0)==0 and list(s2)==old
bad=(U*5)(0,1,0,0,0);assert lib.portfolio_q24(bad,out)==0
print('1000 exact B=16 source states; 5000 sustained native modular rotation/superposition steps with and without G; 6000 partial CRT 24-fold checks; 1000 prospective mass rejections without mutation; shared residue inconsistency rejected.')
