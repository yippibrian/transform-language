from boundary import *
from time import perf_counter_ns as now
from statistics import median
from random import Random
def paths():
    def walk(s,u,seen,m):
        if u in [4,5]:yield (s*2+u-4,m)
        for i,(a,b) in enumerate(edges):
            if a==u and b not in seen:yield from walk(s,b,seen|{b},m|1<<i)
    return sorted(item for s in [0,1] for item in walk(s,s,{s},0))
P=paths()
valid=(1<<len(P))-1
avoid=[sum(1<<k for k,(_,m) in enumerate(P) if not(m>>i&1)) for i in range(12)]
def encode_paths(mask):
    return sum(1<<k for k,(_,m) in enumerate(P) if not m&~mask)
def answer(z):
    out=[INF]*4
    while z:
        b=z&-z;j,m=P[b.bit_length()-1]
        out[j]=min(out[j],m.bit_count());z^=b
    return tuple(out)
if __name__=='__main__':
    labels=list(map(encode_paths,range(4096)))
    ans={z:answer(z) for z in set(labels)}
    ck(len(ans)==113)
    for m,z in enumerate(labels):
        ck(ans[z]==cross(obs(m)))
        for i in range(12):ck(z&avoid[i]==labels[m&~(1<<i)])
    print('paths',len(P),'realized',len(ans),'edge invalidation checks',4096*12)
    print('path counts',Counter(j for j,m in P))
    ck(obs(1127)==obs(1126) and cross(obs(1125))!=cross(obs(1124)))
    print('cyclic example',[(x,hex(labels[x]),ans[labels[x]]) for x in (1127,1126,1125,1124)])
    # For many identical regions, index offsets per edge, update only affected records.
    rng=Random(3)
    n=8192;orig=[4095-32-2]*n
    for j in rng.sample(range(n),128):orig[j]=rng.choice((1126,1127))
    orig=[labels[m] for m in orig]
    t=now()
    inv=[[] for _ in edges]
    for j,z in enumerate(orig):
        for i in range(12):
            if z&~avoid[i]:inv[i].append(j)
    print('index build us',(now()-t)/1000,'memberships',sum(map(len,inv)))
    for edge in (1,5,10,6):
        # Immutable snapshot, one deletion per copy. Emit a sparse complement
        # of changed *repair* states, even when the current distance is unchanged.
        def diff(js):return {j:orig[j]&avoid[edge] for j in js if orig[j]&~avoid[edge]}
        def run(js):
            ts=[]
            for _ in range(21):
                t=now();out=diff(js);ts.append((now()-t)/1000)
            return out,median(ts)
        ref,a=run(range(n));out,b=run(inv[edge]);ck(ref==out)
        print('edge',edges[edge],'affected',len(out),'answer changes',sum(ans[orig[j]]!=ans[v] for j,v in out.items()),'scan/index us',a,b)
