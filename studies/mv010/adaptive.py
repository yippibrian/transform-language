"""Sustained point replacements and arbitrary forward distance queries on 128 regions."""
from boundary import *
from time import perf_counter_ns as clock
from statistics import median
from random import Random
from array import array
import sys,os
N=128
Z=10000
I=(0,Z,Z,0)
def dot(a,b):
    i,j,k,l=a;u,v,w,x=b
    return min(Z,i+u,j+w),min(Z,i+v,j+x),min(Z,k+u,l+w),min(Z,k+v,l+x)
def base(n):
    if not n:return I
    return (2*n,2*n+1,2*n+1,2*n)
def leaf(mask):return tuple(Z if x==INF else x for x in cross(obs(mask)))
def packed(w):return sum((x if x<Z else 7)<<(3*i) for i,x in enumerate(w))
def unpack(z):return tuple(Z if i==7 else i for i in [(z>>j)&7 for j in (0,3,6,9)])
def generate():
    start=clock();plain=[leaf(m) for m in range(4096)];t=clock()
    small=array('H',map(packed,plain));end=clock()
    ck(list(map(unpack,small))==plain and plain[-1]==base(1))
    return plain,small,((t-start)/1e6,(end-t)/1e6)
class M:
    def __init__(self,name,masks):
        self.cache={}
        self.table=plain
        if name.startswith('lazy'):
            class Lazy(dict):
                def __missing__(self,k):
                    self[k]=leaf(k)
                    return self[k]
            self.table=Lazy()
            name=name[4:]
        self.name=name;self.masks=masks[:];self.dirty=0
        if name=='tree':
            self.tree=[I]*N+[self.table[i] for i in masks]
            for i in reversed(range(1,N)):self.tree[i]=dot(self.tree[i*2],self.tree[i*2+1])
        if name=='patch':
            for i,m in enumerate(masks):
                if self.table[m]!=base(1):self.dirty|=1<<i
    def edit(self,i,m):
        self.masks[i]=m
        if self.name=='patch':
            if self.table[m]==base(1):self.dirty&=~(1<<i)
            else:self.dirty|=1<<i
        if self.name=='tree':
            i+=N;v=self.table[m]
            while self.tree[i]!=v:
                self.tree[i]=v;i//=2
                if not i:break
                v=dot(self.tree[2*i],self.tree[2*i+1])
    def query(self,l,r):
        if self.name=='tree':
            a=b=I;l+=N;r+=N
            while l<r:
                if l&1:a=dot(a,self.tree[l]);l+=1
                if r&1:r-=1;b=dot(self.tree[r],b)
                l//=2;r//=2
            return dot(a,b)
        if self.name=='patch':
            z=self.dirty&((1<<r)-(1<<l));a=I
            if not z:return base(r-l)
            while z:
                p=z&-z;i=p.bit_length()-1
                if i>l:a=dot(a,base(i-l))
                a=dot(a,self.table[self.masks[i]]);l=i+1;z-=p
            return dot(a,base(r-l)) if r>l else a
        a=I;name=self.name
        for i in range(l,r):
            k=self.masks[i]
            if name=='packed':v=unpack(small[k])
            elif name=='memo':
                if k not in self.cache:self.cache[k]=leaf(k)
                v=self.cache[k]
            else:v=self.table[k]
            a=dot(a,v)
        return a
def trace(seed,dirty,gap,short):
    rng=Random(seed);choices=rng.sample(range(N),dirty)
    masks=[4095]*N
    def changed():return 4095^(1<<rng.randrange(8))
    for i in choices:masks[i]=changed()
    steps=[]
    for j in range(2048):
        i=rng.choice(choices);m=changed() if j%gap==0 else None
        l=rng.randrange(N);r=min(N,l+rng.randint(1,2)) if short else rng.randint(l+1,N)
        steps.append((i,m,l,r))
    return masks,steps
def run(name,tr):
    ms,steps=tr;t=clock();obj=M(name,ms);start=clock();results=[]
    for i,m,l,r in steps:
        if m!=None:obj.edit(i,m)
        results.append(obj.query(l,r))
    end=clock()
    return results,((start-t)/1000,(end-start)/len(steps),(end-t)/len(steps))
def verify(tr):
    ms,steps=tr;obj=M('patch',ms)
    for j,(i,m,l,r) in enumerate(steps):
        if m!=None:obj.edit(i,m)
        if j%61:continue
        # whole graph BFS; avoid the 99 sentinel by using independent unlimited queue
        adj=[[] for _ in range(4*(r-l)+2)]
        for k in range(l,r):
            for u,v in arcs(obj.masks[k]):adj[u+4*(k-l)].append(v+4*(k-l))
        out=[]
        for s in [0,1]:
            ds=[Z]*len(adj);ds[s]=0;q=deque([s])
            while q:
                v=q.popleft()
                for w in adj[v]:
                    if ds[w]==Z:ds[w]=ds[v]+1;q.append(w)
            out+=ds[-2:]
        ck(tuple(out)==obj.query(l,r))
def footprint(o,seen):
    if id(o) in seen:return 0
    seen.add(id(o));n=sys.getsizeof(o)
    if isinstance(o,(list,tuple)):n+=sum(footprint(v,seen) for v in o)
    if isinstance(o,dict):n+=sum(footprint(k,seen)+footprint(v,seen) for k,v in o.items())
    return n
if __name__=='__main__':
    plain,small,prep=generate()
    print('table build then pack ms',prep,'resident estimates',footprint(plain,set()),footprint(small,set()))
    names=['memo','shared','packed','tree','patch','lazytree','lazypatch']
    for shape in [(2,16,False),(110,16,False),(110,1,True),(12,1,False)]:
        print('shape',shape)
        for seed in (431,790):
            tr=trace(seed,*shape);verify(tr);ref=run('shared',tr)[0]
            results={}
            for name in names:
                runs=[]
                for _ in range(3):
                    got,z=run(name,tr);ck(got==ref);runs.append(z)
                results[name]=list(map(median,zip(*runs)))
            cold={k:v[-1]+(0 if k.startswith('lazy') or k=='memo' else 1e6*(prep[0]+(prep[1] if k=='packed' else 0))/len(tr[1])) for k,v in results.items()}
            if seed==431:
                coldpick=min(cold,key=cold.get)
                choice=min(names,key=lambda k:results[k][-1]);continue
            print('held-out setup_us ns_per_step total_ns_per_step')
            for k,v in results.items():print(k,*[round(x,1) for x in v])
            best=min(names,key=lambda k:results[k][-1])
            print('cold',coldpick,'fastest',min(cold,key=cold.get),'ratio',round(cold[coldpick]/min(cold.values()),2))
            print('calibrated',choice,'fastest',best,'ratio',round(results[choice][-1]/results[best][-1],2))
