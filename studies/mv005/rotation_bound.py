"""Count necessary pair distinctions, not candidate t_i assignments."""
from itertools import combinations
from collections import Counter,defaultdict

def need(ok, msg):
    if not ok:raise ValueError(msg)

def reduce_poly(w,g):
    while w.bit_length()>=g.bit_length():w^=g<<(w.bit_length()-g.bit_length())
    return w

def times(a,b):
    r=0
    while b:
        if b&1:r^=a
        a<<=1;b>>=1
    return r

def powers(a):
    x=[1]
    for _ in range(16):x.append(times(x[-1],a))
    return x

def main():
    ps=list(combinations(range(48),2))
    words=[(1<<i)|(1<<j) for i,j in ps]
    charts=[(tuple(sorted((i%12,j%12))),tuple(sorted((i%16,j%16)))) for i,j in ps]
    need(len(set(charts))==1056,'charts')
    q=powers(7)
    need(q[9]==0x70707,'factor')
    r=[reduce_poly(w,q[9]) for w in words]
    need(Counter(Counter(r).values())=={1:768,2:168,8:3},'multiplicities')
    # Second calculation by the recurrence x^18=x^17+x^16+x^10+x^9+x^8+x^2+x+1.
    a=[1]
    for _ in range(47):
        t=a[-1];a.append(((t<<1)&0x3ffff)^(0x30707 if t&0x20000 else 0))
    need(r==[a[i]^a[j] for i,j in ps],'independent recurrence')
    hist=Counter()
    for x in powers(3):
        for j,y in enumerate(q):
            g=times(x,y)
            need(reduce_poly((1<<48)|1,g)==0,'divisor')
            tags=[reduce_poly(w,g) for w in words]
            good=len(set(zip(charts,tags)))==1128
            need(good==(j>=9),'threshold')
            if good:
                need(all(reduce_poly(u,q[9])==v for u,v in zip(tags,r)),'refinement')
                hist[len(set(tags))]+=1
    print('q^9 pair fibers:',sorted(Counter(Counter(r).values()).items()))
    print('reachable labels, number of admissible divisors:', sorted(hist.items()))
    print('binary width lower bound:',(min(hist)-1).bit_length())
    # Bounded reduction only: equal-tag requirements on each output bit.
    bases={}
    representative={}
    for w,c in zip(words,r):
        x=w^representative.setdefault(c,w)
        while x:
            j=x.bit_length()-1
            if j not in bases:
                bases[j]=x
                break
            x^=bases[j]
    dim=48-len(bases)
    print('10-bit required equalities: rank',len(bases),'free per bit',dim,'effective',dim-1)
    # Known upper bound: XOR the two 6-bit components (x,x^3) over F_64.
    def atom(x):return x|(reduce_poly(times(times(x,x),x),67)<<6)
    code=[atom(i)^atom(j) for i,j in ps]
    need(len(set(code))==1128 and max(code)<4096,'upper bound')
    print('12-bit construction: distinct tags',len(set(code)))
if __name__=='__main__':main()
