"""Independent unit distance checks and closure certificates."""
from boundary import *
from collections import defaultdict
def floyd(m):
    a=[[0 if i==j else INF for j in range(6)] for i in range(6)]
    for i,j in arcs(m):a[i][j]=1
    for k,i,j in product(range(6),repeat=3):a[i][j]=min(a[i][j],a[i][k]+a[k][j])
    return tuple(a[i][j] for i,j in product(ports,repeat=2))
def run():
    ds=[floyd(i) for i in range(4096)]
    ck(ds==[obs(i) for i in range(4096)])
    for kind,vals in [('reach',[tuple(y<INF for y in cross(x)) for x in ds]),('cross',list(map(cross,ds))),('all',ds)]:
        # minimal sets of surviving edges witnessing each finite threshold,
        # collected together as masks with their output. Reconstruct by
        # entrywise minimum over all retained submasks.
        if kind=='reach':vals=[tuple(1-int(y) for y in x) for x in vals]
        supports=[]
        for m,v in enumerate(vals):
            children=[m^(1<<i) for i in range(12) if m>>i&1]
            union=set().union(*(supports[j] for j in children))
            if not children or any(x<min(vals[j][k] for j in children) for k,x in enumerate(v)):union.add(m)
            supports.append(frozenset(union))
            ck(v==tuple(map(min,zip(*(vals[j] for j in union)))))
        # Each minimal threshold witness has to survive exactly when its mask
        # is contained in the current configuration. Deletions can isolate it.
        ids0=ids(supports)
        nxt={};by=defaultdict(set)
        for m,i in enumerate(ids0):
            by[vals[m]].add(i)
            for j in range(12):
                k=i,j;z=ids0[m&~(1<<j)]
                ck(nxt.setdefault(k,z)==z)
        essential=[j for j in range(12) if any(vals[m]!=vals[m^(1<<j)] for m in range(4096))]
        # For XOR toggles, equal future functions iff XOR difference a period.
        periods=[p for p in range(4096) if vals[p]==vals[0] and all(vals[m]==vals[m^p] for m in range(4096))]
        print(kind,'supports',len(set(supports)),'max tags',max(map(len,by.values())),'toggle periods',periods,'unused',[edges[i] for i in range(12) if i not in essential])
        ck(len(set(supports))==discovery(vals,lambda m,i:m&~(1<<i))[0][-1])
        ck(4096//len(periods)==discovery(vals,lambda m,i:m^(1<<i))[0][-1])
        if kind=='cross':
            for m in range(4096):
                for bit in range(12):
                    t=m&~(1<<bit)
                    if vals[t]!=vals[m]:
                        ck(any(bit in [i for i in range(12) if s>>i&1] for s in supports[m]))
            print('cross 103/102 certificates',sorted(supports[103]),sorted(supports[102]))
if __name__=='__main__':run()
