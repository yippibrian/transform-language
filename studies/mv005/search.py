"""Select additive wheel geometries from a specified size, with exact feasibility gates."""
from math import isqrt
from itertools import product,combinations_with_replacement
from solids import need

def prime(n):
    return n>=2 and all(n%d for d in range(2,isqrt(n)+1))

def candidates(n,limit=128):
    # Prime or quadratic extension by j^2=-1. This is a bounded library.
    for p in range(3,limit+1,2):
        if not prime(p):continue
        for ext,q in [(False,p),(True,p*p)]:
            if q>limit or (ext and p%4!=3) or (q-1)%n:continue
            def times(x,y):
                a,b=x;c,d=y
                return (a*c-b*d)%p,(a*d+b*c)%p
            def add(x,y):return (x[0]+y[0])%p,(x[1]+y[1])%p
            for g in product(range(p),range(p) if ext else [0]):
                t=[(1,0)]
                for _ in range(n):t.append(times(t[-1],g))
                if len(set(t))!=n or t[n]!=t[0]:continue
                s=[(i,t[i]) for i in range(n)]
                diffs={((i-j)%n,((x[0]-y[0])%p,(x[1]-y[1])%p)) for i,x in s for j,y in s if i!=j}
                need(len(diffs)==n*(n-1),'ordered differences')
                points={}
                for (i,x),(j,y) in combinations_with_replacement(s,2):
                    key=((i+j)%n,add(x,y))
                    need(key not in points,'collision')
                    points[key]=(i,j)
                for (a,b),(i,j) in points.items():
                    for sign,k in [(1,1),(-1,0)]:
                        target=((sign*a+2*k)%n,times(b,t[(k-(a if sign<0 else 0))%n]))
                        need(points[target]==tuple(sorted(((sign*i+k)%n,(sign*j+k)%n))),'action')
                yield n*q,(n*q-1).bit_length(),p,q,g
                break

if __name__=='__main__':
    for n in [6,8,12,16,24,30,48]:
        r=sorted(candidates(n))
        print('wheel',n,'passed',len(r),'minimum (ambient, bits, p, q, g)',r[0])
        if n==48:
            need([x[3] for x in r]==[49,97],'selected fields')
            print('all 48 candidates',r)
