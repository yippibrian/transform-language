"""Finite observations, context refinement and quotient laws. No external packages."""
from itertools import product, combinations
from collections import Counter
import json
from pathlib import Path


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def refine(obs, moves):
    """Greedy separating tests. Every path acts from left to right."""
    def rank(values):
        ids = {}
        return [ids.setdefault(x, len(ids)) for x in values]
    tests = [([], obs)]
    labels = rank(obs)
    for path, output in tests:
        for name, fn in moves.items():
            new = [output[x] for x in fn]
            r = rank(zip(labels, new))
            if labels != r:
                tests.append(([name]+path, new))
                labels = r
    count = max(labels)+1
    laws = {}
    for name, fn in moves.items():
        row = [None]*count
        for i, j in enumerate(fn):
            need(row[labels[i]] in (None, labels[j]), 'undefined quotient')
            row[labels[i]] = labels[j]
        laws[name] = row
    sig = []
    for i in range(len(obs)):
        outcomes = []
        for path, _ in tests:
            j = i
            for step in path:
                j = moves[step][j]
            outcomes.append(obs[j])
        sig.append(tuple(outcomes))
    need(len(set(sig)) == len(set(zip(labels, sig))) == count, 'separators')
    return dict(classes=labels, laws=laws, tests=[p for p,_ in tests], count=count)


def compare(result, expected):
    a = result['classes']
    need(len(a)==len(expected) and len(set(zip(a,expected)))==len(set(a))==len(set(expected)), 'wrong fibers')


def mul(a,b):
    return tuple(a[x] for x in b)


def cube():
    # Faces ordered +X,-X,+Y,-Y,+Z,-Z. Permutations map source to destination.
    ident = tuple(range(6))
    turns = {'X':(0,1,4,5,3,2), 'Z':(2,3,1,0,4,5)}
    group = [ident]
    for g in group:
        for t in turns.values():
            if mul(t,g) not in group:
                group.append(mul(t,g))
    need(len(group)==24,'rotation count')
    # Independent proper frame check using oriented cross products.
    unit = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    def cross(a,b):
        return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
    for g in group:
        need(cross(unit[g[0]],unit[g[2]])==unit[g[4]] and
             all(g[k+1]==g[k]^1 for k in (0,2,4)), 'frame')
    obs = [int(g[4]==4) for g in group]
    left = {'L'+k:[group.index(mul(t,g)) for g in group] for k,t in turns.items()}
    right = {'R'+k:[group.index(mul(g,t)) for g in group] for k,t in turns.items()}
    face = refine(obs,left)
    frame = refine(obs,{**left,**right})
    compare(face,[g[4] for g in group])
    compare(frame,group)
    # Recover the class product from raw products and verify its full law.
    c = frame['classes']
    table = [[None]*24 for _ in group]
    for i,j in product(range(24),repeat=2):
        table[c[i]][c[j]] = c[group.index(mul(group[i],group[j]))]
    for i,j,k in product(range(24),repeat=3):
        need(table[table[i][j]][k]==table[i][table[j][k]], 'association')
    # I and Z agree on +Z. X on the right then X^-1 on the left separates.
    x,z = turns.values()
    outcomes = [mul(mul(mul(mul(x,x),x),g),x)[4]==4 for g in (ident,z)]
    need(outcomes==[True,False],'cube witness')
    # Mixed radix: image of +Z, then index of perpendicular image of +X.
    def code(g):
        return 4*g[4]+[k for k in ident if k//2!=g[4]//2].index(g[0])
    need({code(g) for g in group}==set(range(24)), '6 by 4')
    need(any(code(mul(a,b))!=(code(a)+code(b))%24 for a,b in product(group,repeat=2)), 'cyclic control')
    need(mul(x,z)!=mul(z,x),'noncommutation')
    print('cube',face['count'],frame['count'],'witness',outcomes)
    return dict(group=group,face=face,frame=frame,product=table,mixed=[code(g) for g in group])


def wheel(m):
    points = list(combinations(range(48),m))
    index = {p:i for i,p in enumerate(points)}
    moves = {name:[index[tuple(sorted((a*x+b)%48 for x in p))] for p in points]
             for name,a,b in [('turn',1,1),('reflect',-1,0)]}
    results = {}
    for moduli in [(12,),(16,),(12,16),(48,)]:
        obs = [tuple(sum(x%d==0 for x in p) for d in moduli) for p in points]
        r = refine(obs,moves)
        compare(r,[tuple(tuple(sorted(x%d for x in p)) for d in moduli) for p in points])
        results[str(moduli)] = r
    both = results['(12, 16)']['classes']
    print('wheel',m,[r['count'] for r in results.values()],Counter(Counter(both).values()))
    if m==2:
        need(both[index[0,4]]==both[index[16,36]],'lost pairing')
        need(Counter(Counter(both).values())=={1:984,2:72},'collision structure')
    # Find an affine multiplier whose mod-12 and mod-16 observations separate
    # a lost pair? All affine maps descend through both reductions, so use an
    # explicitly non-affine adjacent swap to expose the missing pairing.
    swap = [index[tuple(sorted(1-x if x<2 else x for x in p))] for p in points]
    extra = refine([tuple(sum(x%d==0 for x in p) for d in (12,16)) for p in points],
                   {**moves,'swap01':swap})
    compare(extra,points)
    print('adding swap',extra['count'])
    results['both+swap']=extra
    return dict(points=points,results=results)


if __name__=='__main__':
    data = dict(cube=cube(),single=wheel(1),pair=wheel(2))
    Path('geometry.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
