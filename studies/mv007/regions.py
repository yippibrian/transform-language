from paths import group,I,check,np,random,time,statistics
def run(tetra):
    g=group(tetra);idx={a.tobytes():i for i,a in enumerate(g)}
    mul=np.array([[idx[(a@b).tobytes()] for b in g] for a in g],dtype=np.uint8)
    inv=[idx[a.T.tobytes()] for a in g]
    z=np.zeros(3,dtype=np.int64)
    e=idx[I.tobytes()],z,z,0
    def compose(l,r):
        i,x,a,p=l;j,y,b,q=r;u=g[i]@y
        return int(mul[i,j]),x+u,a+g[i]@b+np.cross(x,u),p+q
    def inverse(l):
        i,x,a,p=l;R=g[i].T
        return inv[i],-R@x,-R@a,-p
    def serial(seq):
        R=I;x=z;a=z;p=0
        for j,y,b,q in seq:
            u=R@y;a=a+R@b+np.cross(x,u);x=x+u;R=R@g[j];p+=q
        return idx[R.tobytes()],x,a,p
    def view(v):
        i,x,a,p=v;turn,r=divmod(p,768)
        return i,tuple(x),tuple(a),turn,r,pow(11,r,769),r%12,r%16
    rng=random.Random(579);n=256
    v=[(rng.randrange(len(g)),rng.choice(I)*rng.choice([-1,1]),z,rng.randrange(-200,201)) for _ in range(n)]
    def prefixes():
        p=[e]
        for h in v:p.append(compose(p[-1],h))
        return p
    def build():
        b=[e]*n+v
        for i in reversed(range(1,n)):b[i]=compose(b[i*2],b[i*2+1])
        return b
    def query(l,r):
        a=b=e;l+=n;r+=n
        while l<r:
            if l%2:a=compose(a,T[l]);l+=1
            if r%2:r-=1;b=compose(T[r],b)
            l//=2;r//=2
        return compose(a,b)
    def repair(k):
        i=n+k;T[i]=v[k]
        while i>1:
            i//=2;T[i]=compose(T[2*i],T[2*i+1])
    def clock(f):
        t=time.perf_counter_ns();out=f()
        return out,(time.perf_counter_ns()-t)/1e3
    P,t=clock(prefixes);T,u=clock(build)
    delays=[]
    for _ in range(96):
        i,j=sorted(rng.sample(range(n+1),2))
        a,x=clock(lambda:view(serial(v[i:j])))
        b,y=clock(lambda:view(compose(inverse(P[i]),P[j])))
        c,w=clock(lambda:view(query(i,j)))
        check(a==b==c)
        check(view(compose(inverse(P[j]),P[i]))==view(inverse(serial(v[i:j]))))
        delays.append((x,y,w))
    edits=[]
    for _ in range(32):
        i=rng.randrange(n);v[i]=inverse(v[i])
        _,x=clock(lambda:repair(i))
        def refresh():
            for j in range(i,n):P[j+1]=compose(P[j],v[j])
        _,y=clock(refresh)
        check(view(T[1])==view(P[-1])==view(serial(v)))
        edits.append((x,y))
    print(len(g),'prefix/tree build us',round(t),round(u),'serial prefix tree query us',np.median(delays,axis=0),'tree prefix edit us',np.median(edits,axis=0))
for flag in (False,True):run(flag)
