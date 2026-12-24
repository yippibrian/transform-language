from collections import deque
from itertools import product
from fractions import Fraction
M=(8,9,12)
def code(n): return tuple(n%m for m in M)
D={code(n):n for n in range(72)}
assert len(D)==72
for x in product(*(range(m) for m in M)):
    a,b,c=x
    assert (x in D)==(a%4==c%4 and b%3==c%3)
for x,y in product(D,repeat=2):
    for op in (lambda a,b:a+b, lambda a,b:a*b):
        z=tuple(op(a,b)%m for a,b,m in zip(x,y,M))
        assert D[z]==op(D[x],D[y])%72
S,A,B=1,9,64
def bfs(ops):
    d={0:0}; q=deque([0])
    while q:
        x=q.popleft()
        for k in ops:
            y=(x+k)%72
            if y not in d: d[y]=d[x]+1; q.append(y)
    return d
for ops in [(S,),(A,B),(S,A,B),(2,),(3,), (A,)]:
    d=bfs(ops)
    print(ops,len(d),Fraction(sum(d.values()),len(d)),max(d.values()),d.get(36))
assert all(bfs((A,B))[n]==n%8+n%9 for n in range(72))
assert all(bfs((S,A,B))[n]==min(k+(n-k)%8+(n-k)%9 for k in range(72)) for n in range(72))
print('example 11 x 7:',code(11),code(7),code(77))
print('error detection for single change by +/-1')
for i in range(3):
    assert all(tuple((v+s)%M[j] if j==i else v for j,v in enumerate(x)) not in D for x in D for s in (-1,1))
print('all checked')
