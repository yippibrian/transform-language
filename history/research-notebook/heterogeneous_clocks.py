from itertools import product
from math import lcm, gcd
radices = (26,22,3)
period = lcm(*radices)
states = set(product(*(range(m) for m in radices)))
def encode(n,e):
    return n%26,(n+e)%22,n%3
def positional(x):
    a,b,c=x
    return a+26*b+572*c
def add(x,y):
    return tuple((u+v)%m for u,v,m in zip(x,y,radices))
def mul(x,y):
    return tuple((u*v)%m for u,v,m in zip(x,y,radices))
decode = {encode(n,e):(n,e) for n in range(period) for e in (0,1)}
assert set(decode)==states
assert len(decode)==1716
print("period",period,"states",len(states),"classes",len(states)//period)
for n in range(period):
    for e in (0,1):
        x=encode(n,e)
        assert decode[x]==(n,e)
        assert (x[1]-x[0])%2==e
        assert decode[add(x,(1,1,1))]==((n+1)%period,e)
        # Bridge is +1 on second clock; two applications need not be identity.
        assert decode[add(x,(0,1,0))][1]==1-e
# A cleaner additive splitting: offset 11, order two.
def split(n,e):
    return n%26,(n+11*e)%22,n%3
split_decode={split(n,e):(n,e) for n in range(period) for e in (0,1)}
assert set(split_decode)==states
for x in states:
    n,e=split_decode[x]
    assert split_decode[add(x,(1,1,1))]==((n+1)%period,e)
    assert split_decode[add(x,(0,11,0))]==(n,1-e)
    # Compare one clock increment across positional and independent modes.
    assert split_decode[add(x,(0,11,0))][0]==n
print("split",split_decode[(5,7,2)],"positional",positional((5,7,2)))
print("clock increment from",split(25,0),"to",split(26,0))
print("positional increment from",(25,0,0),"to",(0,1,0))
# Independent residues yield CRT ring with redundant parity on synchronized class.
for n in range(period):
    for k in range(period):
        assert mul(split(n,0),split(k,0))==split(n*k%period,0)
        assert add(split(n,0),split(k,0))==split((n+k)%period,0)
print("all synchronized pairwise sums/products verified")
print("example 58*89",58*89%period,split(58,0),split(89,0),mul(split(58,0),split(89,0)))
# all single-position +/-1 error detectability
for x in states:
    if split_decode[x][1]!=0: continue
    for i in range(3):
        for delta in (-1,1):
            y=list(x);y[i]=(y[i]+delta)%radices[i]
            assert split_decode[tuple(y)][1]==(i!=2)
print("single +/-1 errors detected on 26 and 22, not 3")
