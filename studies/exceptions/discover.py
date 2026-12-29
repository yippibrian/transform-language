"""Independent matrix replay, observational refinement and reversible key search."""
import numpy as np,itertools as it,math,collections
def ck(x):
    if not x:raise ValueError('failed')
I=np.eye(3,dtype=int)
R=[]
for p in it.permutations(range(3)):
    for a,b,c in it.product([1,-1],repeat=3):
        M=np.diag([a,b,c])@I[list(p)]
        if round(np.linalg.det(M))==1:R.append(M)
def num(m):return next(i for i,u in enumerate(R) if np.array_equal(m,u))
turn=[num(np.array(m)) for m in [[[0,-1,0],[1,0,0],[0,0,1]],[[0,0,1],[1,0,0],[0,1,0]],[[1,0,0],[0,0,-1],[0,1,0]]]]
mul=[[num(u@v) for v in R] for u in R]
tetra=[i for i,u in enumerate(R) if np.all(np.prod(u,axis=1)==0) and np.prod(u.sum(axis=1))==1]
ck(len(tetra)==12 and all(mul[i][j] in tetra for i,j in it.product(tetra,repeat=2)))
ck(mul[turn[0]][turn[1]]!=mul[turn[1]][turn[0]])
axis=[int(abs(u[2]).argmax()) for u in R]
def leaf(x,a,s,extra=False):
    m=0 if x<60 else 1 if x<150 else 2
    h,r=divmod(x-[0,60,150][m],30)
    q,rem=divmod(r,6);t,b=divmod(rem,2)
    e=(q+2*t+a+h+s+extra)%3
    l=(t+b+e+s)%3
    high=h if l==m else (q+s+e)%[2,3,5][l]
    lo=(b+t+q+s+e)%2+2*((t+[1,2,1][e]*b+h+a)%3)+6*((q+q*e+t+s+a)%5)
    return [0,60,150][l]+30*high+lo,e,(e+b)%3,1 if t<2 else -1,int(l!=m)
with open('oracle.tsv') as f:
    seeds=list(map(int,next(f).split()))
    for row in f:
        i,j,x,k,*want=map(int,row.split())
        F=R[k];p=np.zeros(3,dtype=int);c=0
        for s in seeds[i:j]:
            x,e,u,sign,z=leaf(x,int(abs(F[2]).argmax()),s)
            p+=F[:,u]*sign;F=F@R[turn[e]];c+=z
        ck([x,num(F),*p,c,e]==want)
print('512 literal matrix routes verified. noncommuting XY/YX',mul[turn[0]][turn[1]],mul[turn[1]][turn[0]])
def refine(labels):
    while True:
        dic={};v=[dic.setdefault((labels[i],*(labels[mul[i][t]] for t in turn)),len(dic)) for i in range(24)]
        if v==labels:return v
        labels=v
# Query black box on all pairs, classify frames by output on all inputs
base=[tuple(leaf(x,a,s) for s in range(31) for x in range(300)) for a in range(3)]
for kind in ['regular','signed','one']:
    def obs(f):
        if kind=='one' and f==0:return (leaf(0,axis[f],0,True),)+base[axis[f]][1:]
        if kind=='signed' and R[f][2].sum()<0:return base[axis[f]]+(1,)
        return base[axis[f]]
    labels=refine([obs(f) for f in range(24)])
    print(kind,'control classes',len(set(labels)),collections.Counter(labels).most_common(2))
    if kind=='regular':ck(all((axis[i]==axis[j])==(labels[i]==labels[j]) for i,j in it.product(range(24),repeat=2)))
# Discover unit/shear and deliberately ambiguous codes with two useful readings.
mods=[60,90,150]
def fibres(a,b):return tuple(math.gcd(a+b,n) for n in mods)
for target in [(1,1,1),(5,5,5),(2,3,5)]:
    pairs=[(a,b) for a in range(1,9) for b in range(1,9) if a!=b and fibres(a,b)==target]
    print('target',target,'candidates',len(pairs),'least sum then a',min(pairs,key=lambda k:(sum(k),*k),default=None))
    if pairs:
        a,b=min(pairs,key=lambda k:(sum(k),*k))
        for n in mods:
            hits=collections.Counter(((x+y)%n,(a*x-b*y)%n) for x,y in it.product(range(n),repeat=2))
            ck(set(hits.values())=={math.gcd(n,a+b)})
# Generalize beyond two linear readings: search small weights for a perfect typed address
items=[]
for m,p in enumerate((2,3,5)):
    for h,q,t,b in it.product(range(p),range(5),range(3),range(2)):
        items.append((m,h,q,t,b))
# Assign contiguous bands via prefix sums. Enumerate all digit orders and minimize
# maximum distance for a one-step increase in either b or t (nonwrapping).
def strides(order,p):
    k=1;out=[0]*4
    for j in order:out[j]=k;k*=[p,5,3,2][j]
    return out
def score(o):return max(max(strides(o,p)[2:]) for p in [2,3,5])
order=min(it.permutations(range(4)),key=score)
print('best least-significant first h,q,t,b indexed',order,score(order))
ck(len({[0,60,150][m]+sum(u*v for u,v in zip(row,strides(order,[2,3,5][m]))) for m,*row in items})==300)
# Measure non-affinity on cyclic domain with gate x mod 6
for x in range(54):
    u,v=[leaf(y,0,17) for y in (x,x+6)]
    if u[1]!=v[1]:print('same residue different exit',x,x+6,u,v);break
# Preimage of one exceptional state through changing prefixes
D=7200;ids=np.arange(D);pool={}
def step(s):
    if s not in pool:
        z=[leaf(x,a,s) for a in range(3) for x in range(300)]
        pool[s]=np.array([300*mul[f][turn[e]]+y for f in range(24) for y,e,*_ in z[axis[f]*300:(axis[f]+1)*300]])
    return pool[s]
v=ids.copy()
for i,s in enumerate(seeds,1):
    v=step(s)[v]
    if i in (1,4,16,64,128):
        c=np.bincount(v,minlength=D)
        print('prefix, distinct, max fibre, complement bits worst, unreachable',i,np.count_nonzero(c),max(c),int(max(c)-1).bit_length(),sum(c==0))
        if i==64:
            j=int(np.argmax(c));patch=np.flatnonzero(v==j)
            ck(np.array_equal(patch,np.where(v==j)[0]))
            # sorted complementary rank restores original entry
            sort=np.argsort(v,kind='stable');starts=np.cumsum(c)-c
            rank=ids-starts[v[sort]]
            ck(np.array_equal(sort[starts[v[sort]]+rank],sort))
            print('hot state',j,'preimages',len(patch),'cold state',int(np.argmin(c)))
            for w in (1,2,3,4,8,16,32,64):
                h=ids.copy()
                for seed in seeds[64-w:64]:h=step(seed)[h]
                print('suffix length and exceptions',w,sum(h==j))
# For a whole fixed region, identify the minimal frame partition as a
# response (local displacement, relative rotation, output state, switches, exit).
def fixed(frames,exception):
    answer=[]
    for f in frames:
        sub=[]
        for x in range(300):
            rel=0;d=[0,0,0];switches=0
            for j,s in enumerate(seeds):
                k=mul[f][rel]
                y,e,u,sg,z=leaf(x,axis[k],s,exception and j==64 and x==240 and k==0)
                w=R[rel][:,u]
                for h in range(3):d[h]+=int(w[h])*sg
                x=y;rel=mul[rel][turn[e]];switches+=z
            sub.append((x,rel,*d,switches,e))
        answer.append(tuple(sub))
    return answer
def classes(ans):
    print('fixed region frame classes',len(set(ans)))
reg=fixed(range(24),False);ir=fixed(range(24),True)
classes(reg);classes(ir)
print('fixed exceptional differences',sum(a!=b for u,v in zip(reg,ir) for a,b in zip(u,v)))
# Select exact angular control for each pair of local prime thread resolutions.
for p in (2,3,5):
    for x in range(p):
        ck((p*x)*p==x*p*p)
        ck(len([j for j in range(p*p) if j%p==x])==p)
    print('p',p,'refine 1 to',p,'then residue',p%p,'exact inverse',p//p)
# Native code for first two additive reading families.
for a,b in [(1,6),(1,4)]:
    for n in mods:
        g=math.gcd(a+b,n);m=n//g
        for x,y in it.product(range(n),repeat=2):
            u=(x+y)%n;v=(a*x-b*y)%n
            y0=((a*u-v)//g*pow((a+b)//g,-1,m))%m
            tag=y//m
            ck(y==y0+tag*m and x==(u-y)%n)
# Alternate space design: 4,9,25 digit registers. Fine digits of dormant
# threads remain live, a reversible control. These are different semantics.
def reversible(z,back=False):
    b,t,q,a=z
    if back:
        a=(a-q)%3;q=(q-t)%25;t=(t-b)%9;b=(b-a)%4
    else:
        b=(b+a)%4;t=(t+b)%9;q=(q+t)%25;a=(a+q)%3
    return b,t,q,a
def read(z):
    b,t,q,a=z
    return (b if a==0 else b%2,t if a==1 else t%3,q if a==2 else q%5,a)
pool=list(it.product(range(4),range(9),range(25),range(3)))
ck(all(reversible(reversible(z),True)==z for z in pool))
by=collections.defaultdict(set)
for z in pool:by[read(z)].add(read(reversible(z)))
print('reversible controls, visible states, ambiguous visible successors',len(pool),len(by),sum(len(v)>1 for v in by.values()))
print('example hidden',read((0,0,0,0)),read(reversible((0,0,0,0))),read(reversible((0,3,0,0))))
# Verify discovery of an address step on a 900 tick carrier as well as tuples.
mods=[4,9,25];wt=[900//n*pow(900//n,-1,n)%900 for n in mods]
for b,t,q,a in pool:
    x=sum(c*w for c,w in zip((b,t,q),wt))%900
    x=(x+a*wt[0])%900
    x=(x+(x%4)*wt[1])%900
    x=(x+(x%9)*wt[2])%900
    ck(tuple(x%n for n in mods)+((a+x%25)%3,)==reversible((b,t,q,a)))
print('coupled CRT add weights',wt)
labels={z:read(z) for z in pool}
while True:
    dct={};nxt={z:dct.setdefault((labels[z],labels[reversible(z)]),len(dct)) for z in pool}
    print('future visible classes',len(dct))
    if len(dct)==len(set(labels.values())):break
    labels=nxt
groups=collections.defaultdict(list)
for z in pool:groups[nxt[z]].append(z)
for g in groups.values():
    if len(g)>1:print('equivalent',g,'next',[reversible(z) for z in g])
