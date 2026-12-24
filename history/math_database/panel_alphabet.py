"""Finite compositional boundary alphabet, 4 ports, undirected connectivity."""
from itertools import product
def canonical(p):
    m={};return tuple(m.setdefault(v,len(m)) for v in p)
states=sorted({canonical(p) for p in product(range(4),repeat=4)})
assert len(states)==15
ix={p:i for i,p in enumerate(states)}
def make(a,b,kind):
    # Union-find over six join vertices or four overlay vertices.
    parent=list(range(6))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    def union(i,j):parent[root(i)]=root(j)
    maps=((0,1,2,3),(2,3,4,5)) if kind=='join' else ((0,1,2,3),(3,2,4,5)) if kind=='reverse_join' else ((0,1,2,3),(0,1,2,3))
    for s,m in zip((a,b),maps):
        for i in range(4):
            for j in range(i):
                if s[i]==s[j]:union(m[i],m[j])
    boundary=(0,1,4,5) if kind!='overlay' else (0,1,2,3)
    return canonical([root(i) for i in boundary])
tables={}
for kind in ('join','reverse_join','overlay'):
    t=bytearray([255]*256)
    for i,j in product(range(15),repeat=2):t[16*i+j]=ix[make(states[i],states[j],kind)]
    tables[kind]=bytes(t)
def expand(ps,reverse=False,overlay=False):
    # Independent graph with separate nodes and explicit seam links (not shared vertex mapping).
    n=len(ps);adj={ (k,i):set() for k in range(n) for i in range(4)}
    def edge(a,b):adj[a].add(b);adj[b].add(a)
    for k,s in enumerate(ps):
        for i,j in product(range(4),repeat=2):
            if s[i]==s[j]:edge((k,i),(k,j))
    for k in range(n-1):
        if overlay:
            for j in range(4):edge((k,j),(k+1,j))
        else:
            for j in range(2):edge((k,j+2),(k+1,1-j if reverse else j))
    ports=[(0,0),(0,1),(n-1,2),(n-1,3)]
    classes=[]
    for a in ports:
        todo=[a];seen={a}
        while todo:
            for b in adj[todo.pop()]:
                if b not in seen:seen.add(b);todo.append(b)
        classes.append(min(i for i,b in enumerate(ports) if b in seen))
    return canonical(classes)
for kind,t in tables.items():
    for i,j in product(range(15),repeat=2):assert states[t[16*i+j]]==expand((states[i],states[j]),kind=='reverse_join',kind=='overlay')
t=tables['join']
for i,j,k in product(range(15),repeat=3):
    left=t[16*t[16*i+j]+k];right=t[16*i+t[16*j+k]]
    assert left==right==ix[expand([states[i],states[j],states[k]])]
print('15 connectivity alphabet states, each 4-bit ID (one reserved); three 256-byte generative tables, 675 two-panel direct checks, 3375 triple association/expanded-graph checks.')
print('Join table valid only for declared four-port undirected connectivity, hidden interiors and seam order; no distance, failure or authority inference.')
