"""Exploratory finite exact shortest words; no timing or model experiment."""
from collections import deque, Counter
from itertools import product, permutations
from math import gcd
from statistics import mean
# Selectors are 00,01,10,11; A xor 2, C xor 1.
def bfs(m, rules, radices=(2,2)):
    X=list(product(*(range(r) for r in radices)))
    ix={x:i for i,x in enumerate(X)}; N=len(X)
    steps=[tuple(int(i==j) for i in range(len(radices))) for j in range(len(radices))]
    plus=lambda x,y: tuple((a+b)%r for a,b,r in zip(x,y,radices))
    shifts=[[ix[plus(x,s)] for x in X] for s in X]
    moves=[[ix[plus(s,t)] for t in steps] for s in X]
    root=(0,(0,)*N)
    parents={root:(None,'')}; dist={root:0}; todo=deque([root])
    while todo:
        st=todo.popleft(); s,f=st
        ns=[((t,f),"AC"[i]) for i,t in enumerate(moves[s])]
        ns += [((s,tuple((f[x]+g[shifts[s][x]])%m for x in range(N))),"BD"[j]) for j,g in enumerate(rules)]
        for q,l in ns:
            if q not in dist:
                dist[q]=dist[st]+1;parents[q]=(st,l);todo.append(q)
    def word(f):
        st=(0,tuple(f)); w=[]
        while parents[st][0] is not None:
            st,l=parents[st];w.append(l)
        return ''.join(reversed(w))
    return {f:d for (s,f),d in dist.items() if s==0},word,len(dist)

def direct_eval(word,rules,m,radices=(2,2)):
    X=list(product(*(range(r) for r in radices)));ix={x:i for i,x in enumerate(X)}
    result=[]
    for start in X:
        x=list(start);b=0
        for ch in word:
            if ch in 'AC':
                i='AC'.index(ch); x[i]=(x[i]+1)%radices[i]
            else:b=(b+rules['BD'.index(ch)][ix[tuple(x)]])%m
        assert tuple(x)==start
        result.append(b)
    return tuple(result)

H=[[(-1)**((x&t).bit_count()%2) for x in range(4)] for t in range(4)]
def walsh(f,m):return [sum(v*w for v,w in zip(row,f))%m for row in H]
def synth_coeff(f,rules,m):
    # Walsh mode allocation, one rule per mode, invertible coefficients only.
    assert gcd(4,m)==1
    h=walsh(f,m); spectra=[walsh(g,m) for g in rules]
    coeff=[[0]*4 for g in rules]
    for k,target in enumerate(h):
        if target:
            j=next(j for j,g in enumerate(spectra) if gcd(g[k],m)==1)
            coeff[j][k]=target*pow(spectra[j][k],-1,m)%m
    return [tuple(v*pow(4,-1,m)%m for v in walsh(c,m)) for c in coeff]
def move(x,y):
    return ('A' if (x^y)&2 else '')+('C' if (x^y)&1 else '')
def compile_coeff(coeff):
    # Optimize selector path exactly over required offsets; unit positive letters.
    required=[t for t in range(4) if any(c[t] for c in coeff)]
    if not required:return ''
    def build(order):
        s=0;w=''
        for t in order:
            w+=move(s,t)+''.join('BD'[j]*c[t] for j,c in enumerate(coeff));s=t
        return w+move(s,0)
    return min((build(q) for q in permutations(required)),key=lambda x:(len(x),x))

gate=(1,0,0,0); dense=(1,1,1,2); pair=(1,0,0,1); opposite=(1,0,0,-1); uniform=(1,1,1,1)
families={'gate':[gate],'dense':[dense],'complementary':[pair,opposite],'gate+uniform':[gate,uniform]}
targets={'point00':gate,'uniform':uniform,'diagonal':pair,'opposing':(1,0,0,2),'checker':(1,2,2,1)}
for name,rules in families.items():
    ds,word,total=bfs(3,rules); assert total==324
    gaps={}; stronger={}
    for f,d in ds.items():
        w=compile_coeff(synth_coeff(f,rules,3));assert direct_eval(w,rules,3)==f
        assert direct_eval(word(f),rules,3)==f
        gaps[f]=len(w)-d
        assert gaps[f]>=0
        if len(rules)==1:assert len(w)==d
    print(name,'total',total,'mean',round(mean(ds.values()),4),'sum',sum(ds.values()),'max',max(ds.values()),'hist',dict(sorted(Counter(ds.values()).items())))
    print('  Walsh optimal',sum(v==0 for v in gaps.values()),'mean extra',round(mean(gaps.values()),4),'max extra',max(gaps.values()))
    for label,f in targets.items(): print(' ',label,ds[f],word(f),'Walsh:',compile_coeff(synth_coeff(f,rules,3)))
    worst=max(gaps,key=gaps.get);print('  worst',worst,'gap',gaps[worst],word(worst),compile_coeff(synth_coeff(worst,rules,3)))

# Complementary alphabet: optimize all admissible coefficient allocations.
for name in ('complementary','gate+uniform'):
    rules=families[name];ds,word,_=bfs(3,rules);best={}
    translated=[[tuple(g[x^t]%3 for x in range(4)) for t in range(4)] for g in rules]
    for c in product(range(3),repeat=8):
        f=tuple(sum(c[4*j+t]*translated[j][t][x] for j in range(2) for t in range(4))%3 for x in range(4))
        w=compile_coeff([c[:4],c[4:]])
        if f not in best or len(w)<best[f]: best[f]=len(w)
    assert best==ds
    print(name,'coefficient-optimized exact',len(best))

# General modulus. Single-rule dense exact inverse (sum f = 5 sum c).
for m in (2,3,4,5,6,9):
    for name,rules in families.items():
        ds,word,total=bfs(m,rules)
        print('mod',m,name,'restored patterns',len(ds),'total',total,'mean',round(mean(ds.values()),4),'max',max(ds.values()))
        if name in ('gate','dense') and (name=='gate' or gcd(5,m)==1):
            for f,d in ds.items():
                if name=='gate': c=f
                else:
                    S=sum(f)*pow(5,-1,m)%m
                    c=tuple((f[t^3]-S)%m for t in range(4))
                w=compile_coeff([c])
                assert len(w)==d and direct_eval(w,rules,m)==f

# Mixed radix vs single cyclic selector, same six states, single point gate, same register.
# A-only cyclic length 6 vs A,C digits lengths 2,3. Both use positive unit increments;
# A-only one fewer primitive letter. A toggle + C step each cost 1.
for radix in ((6,),(2,3)):
    g=(1,0,0,0,0,0)
    ds,word,total=bfs(3,[g],radix)
    assert total==6*3**6
    singles=[]
    for i in range(6):
        f=tuple(int(i==j) for j in range(6))
        assert direct_eval(word(f),[g],3,radix)==f
        singles.append(ds[f])
    print('selector',radix,'mean',round(mean(ds.values()),4),'max',max(ds.values()),'point costs',singles,'all maps',total)
