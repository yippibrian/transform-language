from words import *
from collections import deque,Counter
INF=99
ports=(0,1,4,5)
template=tensor(encode((0,1,0,1,1,1)),encode((1,0,0,1,1,1)))
edges=graph(template)[1]
def bfs(n,arcs,s):
    adj=[[] for _ in range(n)]
    for i,j in arcs:adj[i].append(j)
    d=[INF]*n;d[s]=0;q=deque([s])
    while q:
        v=q.popleft()
        for u in adj[v]:
            if d[u]==INF:d[u]=d[v]+1;q.append(u)
    return d
def arcs(mask):return [e for i,e in enumerate(edges) if mask>>i&1]
def obs(m):
    a=arcs(m)
    return tuple(bfsrow[j] for i in ports for bfsrow in [bfs(6,a,i)] for j in ports)
def cross(z):return tuple(z[i] for i in (2,3,6,7))
def mp(a,b):return tuple(min(INF,*(a[2*i+k]+b[2*k+j] for k in range(2))) for i,j in product(range(2),repeat=2))
def ids(keys):
    t={};return [t.setdefault(k,len(t)) for k in keys]
def discovery(values,edit):
    labels=ids(values);counts=[len(set(labels))];first=None
    while True:
        rows=[(z,*(labels[edit(m,i)] for i in range(12))) for m,z in enumerate(labels)]
        new=ids(rows)
        if first is None:
            seen={}
            for m,z in enumerate(labels):
                n=seen.setdefault(z,m)
                if new[n]!=new[m]:
                    i=next(i for i in range(12) if rows[n][i+1]!=rows[m][i+1])
                    first=(n,m,i);break
        counts.append(len(set(new)))
        if new==labels:break
        labels=new
    return counts,first
def run():
    print('edges',edges)
    allD=[obs(m) for m in range(4096)]
    for name,view in [('reach',lambda z:tuple(t<INF for t in cross(z))),('cross',cross),('all',lambda z:z)]:
        v=list(map(view,allD))
        for op,edit in [('delete',lambda m,i:m&~(1<<i)),('toggle',lambda m,i:m^(1<<i))]:
            c,f=discovery(v,edit);print(name,op,c,'first split',f)
    import random
    rng=random.Random(12)
    for _ in range(5000):
        a,b=rng.randrange(4096),rng.randrange(4096)
        full=arcs(a)+[(x+4,y+4) for x,y in arcs(b)]
        ck(mp(cross(allD[a]),cross(allD[b]))==tuple(bfs(10,full,i)[j] for i in [0,1] for j in [8,9]))
    print('joined cyclic comparisons',5000)
    # identical all-port answers with an edge whose loss is visible only in one
    for m,d in enumerate(allD):
        for i in range(12):
            if m>>i&1 and d==allD[m^(1<<i)]:
                for j in range(12):
                    if j!=i and m>>j&1 and cross(allD[m^(1<<j)])!=cross(allD[m^(1<<i)^(1<<j)]):
                        print('backup witness',m,m^(1<<i),edges[j],cross(d),cross(allD[m^(1<<j)]),cross(allD[m^(1<<i)^(1<<j)]));return
    raise RuntimeError()
if __name__=='__main__':run()
