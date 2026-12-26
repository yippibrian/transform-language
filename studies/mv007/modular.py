"""Exact frequency-domain feasibility check. Direct DFT, no speed inference."""
from moments import check,oracle,np,hist
def test(n):
    H=2*n
    a=[((i*43)%(2*H+1)-H,i%3+1) for i in range(n)]
    b=[((i*17+11)%(2*H+1)-H,3-i%3) for i in range(n)]
    P=sum(w for x,w in a)*sum(w for x,w in b)
    M=1;z=np.zeros((3,n),dtype=object);fields=[]
    for p in range(n+1,100000,n):
        if any(p%i==0 for i in range(2,int(p**.5)+1)):continue
        g=next(x for x in range(2,p) if pow(x,n,p)==1 and all(pow(x,i,p)!=1 for i in range(1,n) if n%i==0))
        W=np.array([[pow(g,i*j,p) for j in range(n)] for i in range(n)],dtype=np.int64)
        V=W[(-np.arange(n))%n]
        c,u,s=(hist(a,n).astype(np.int64)%p@W)%p
        d,v,r=(hist(b,n).astype(np.int64)%p@V)%p
        w=(((np.array([c*d,u*d-c*v,s*d-2*u*v+c*r])%p)@V)%p*pow(n,-1,p))%p
        z+=M*((w-z)*pow(M,-1,p)%p);M*=p;fields.append((p,g))
        if M>2*P*(2*H)**2:break
    check(M>2*P*(2*H)**2)
    z[z>M//2]-=M
    c,u,s=z;k=np.arange(n)
    check(np.array_equal([c,(u-k*c)//n,(s-2*k*u+k*k*c)//(n*n)],oracle(a,b,n)))
    print(n,fields,M)
for n in (12,48,192):test(n)
