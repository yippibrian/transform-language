from words import *
from fractions import Fraction
ROLES=('step','scale','expand')
def context(v,role):
    decode(v)
    return (ROLES.index(role)<<62)|v
def evaluate(c,letter):
    ck(0<c<2**64 and c>>62<len(ROLES))
    return interpret(c%2**62,letter,ROLES[c>>62])
def rescale(x,n,m):
    t=Fraction(x*m,n)
    return t.numerator if t.denominator==1 else None
def transfer(L,v):
    old=shape(L.alphabet[2]);new=shape(v)
    ck(len(old)==len(new))
    k=0
    for j,(n,m) in enumerate(zip(old,new)):
        y=rescale((L.value//prod(old[j+1:]))%n,n,m)
        if y is None:return None
        k=k*m+y
    return Letter(('point',1,v),k)
if __name__=='__main__':
    a=Letter(('atom',1),5)
    v=encode((2,1,0,5,2,1))
    vals=[evaluate(context(v,r),a) for r in ROLES];w=vals[2]
    ck(vals[:2]==[5,1] and shape(w)==(60,))
    L=Letter(('point',1,v),5);M=transfer(L,w)
    ck(M.value==25 and transfer(M,v)==L and transfer(Letter(M.alphabet,26),v) is None)
    for f in (lambda:context(0,'step'),lambda:after(w,v),lambda:evaluate(context(w,'expand'),a),lambda:evaluate(context(v,'step'),M)):
        try:f()
        except ValueError:pass
        else:raise RuntimeError('invalid context accepted')
    count=0
    for n in range(2,65):
        for m in range(2,65):
            ck(sum(rescale(x,n,m)!=None for x in range(n))==gcd(n,m));count+=1
    print('atom 5 contexts',[(r,hex(context(v,r))) for r in ROLES],vals,'angle ratios',count)
