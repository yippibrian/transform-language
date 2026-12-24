"""Exact two-rule alphabet optimization for mod3, two binary selectors."""
from pathlib import Path
exec(Path(__file__).with_name("program_lengths.py").read_text().split("for name,rules in families.items():")[0])
from itertools import combinations
gs=list(product(range(3),repeat=4))[1:] # identity rule is never useful in shortest positive words
support={g:{i for i,v in enumerate(walsh(g,3)) if v} for g in gs}
best=None; best_pairs=[]; best_worst=99; worst_pairs=[]; considered=0
single=[]
for g in gs:
    if len(support[g])==4:
        ds,_,_=bfs(3,[g]); single.append((sum(ds.values()),max(ds.values())))
assert set(single)=={(612,12)}
for g,h in combinations(gs,2):
    if len(support[g]|support[h])!=4: continue
    ds,_,_=bfs(3,[g,h]);assert len(ds)==81
    considered+=1
    key=sum(ds.values()); w=max(ds.values())
    if best is None or key<best:best=key;best_pairs=[]
    if key==best:best_pairs.append((g,h,w))
    if w<best_worst:best_worst=w;worst_pairs=[]
    if w==best_worst:worst_pairs.append((g,h,key))
print('fully controllable singles',len(single),'all same sum and max',single[0])
print('full pairs considered',considered,'best uniform total',best,'mean',best/81,'num best',len(best_pairs),'examples',best_pairs[:5])
print('best worst-case',best_worst,'num best',len(worst_pairs),'examples',worst_pairs[:5])
# Single-point workload optimum and uniform rotation workload optimum may select different alphabets.
# Point shift target delta at any selector, one positive step. Compare distinct prior examples and global mean-optimal.
for name,rs in list(families.items())+[('uniform-mean-optimal',list(best_pairs[0][:2]))]:
    ds,word,_=bfs(3,rs)
    pts=[ds[tuple(int(i==j) for j in range(4))] for i in range(4)]
    print(name,'point costs',pts,'mean',mean(pts),'uniform repeat',ds[(1,1,1,1)])
