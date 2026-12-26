import numpy as np,random,time,statistics
from itertools import permutations,product
I=np.eye(3,dtype=np.int64)
X=np.array([[1,0,0],[0,0,-1],[0,1,0]])
Y=np.roll(I,1,axis=0)
Z=np.array([[0,-1,0],[1,0,0],[0,0,1]])
def check(x):
    if not x:raise ValueError('path mismatch')
def group(tetra):
    g=[]
    for p in permutations(range(3)):
        for s in product((1,-1),repeat=3):
            m=I[list(p)]*s
            if round(np.linalg.det(m))==1 and (not tetra or np.prod(s)==1):g.append(m)
    return g
def run(tetra):
    g=group(tetra);n=len(g);check(n==(12 if tetra else 24))
    key=lambda m:gidx[m.tobytes()]
    gidx={m.tobytes():i for i,m in enumerate(g)}
    table=[[key(m@r) for r in g] for m in g]
    check(all(table[table[i][j]][k]==table[i][table[j][k]] for i,j,k in product(range(n),repeat=3)))
    zero=np.zeros(3,dtype=np.int64)
    empty=(key(I),zero,zero,0)
    def join(l,r):
        i,x,a,w=l;j,y,b,v=r
        u=g[i]@y
        return table[i][j],x+u,a+g[i]@b+np.cross(x,u),w+v
    def tree(v):
        if len(v)==1:return v[0]
        m=len(v)//2
        return join(tree(v[:m]),tree(v[m:]))
    def literal(v,R):
        x=zero.copy();area=zero.copy();weight=0
        for j,y,_,w in v:
            u=R@y
            area+=np.cross(x,x+u);x+=u;R=R@g[j];weight+=w
        return key(R),x,area,weight
    def eq(a,b):return all(np.array_equal(x,y) for x,y in zip(a,b))
    rng=random.Random(71)
    for size in [1,7,64,127]:
        v=[(rng.randrange(n),rng.choice(I)*rng.choice([-1,1]),zero,1) for _ in range(size)]
        h=tree(v)
        for i,m in enumerate(g):check(eq(join((i,zero,zero,0),h),literal(v,m)))
    square=[(key(I),t,zero,1) for t in (I[0],I[1],-I[0],-I[1])]
    back=[square[i] for i in (0,2,1,3)]
    check(eq(tree(square),(key(I),zero,2*I[2],4)) and eq(tree(back),(key(I),zero,zero,4)))
    check(not eq(tree(square+back),tree(square+square)))
    check(eq(tree(square+back),tree(back+square)))
    check(key(Y)!=key(I))
    def timed(f):
        values=[]
        for _ in range(21):
            t=time.perf_counter_ns();f();values.append(time.perf_counter_ns()-t)
        return round(statistics.median(values)/1000,2)
    print(n,'frames, bytes uint8',n*n,'build/tree replay apply us',timed(lambda:tree(v)),timed(lambda:literal(v,Y)),timed(lambda:join((key(Y),zero,zero,0),h)))
if __name__=='__main__':
    run(False);run(True)
