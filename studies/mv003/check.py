"""Independent graph replay. No discovery imports. All checks mandatory under -O."""
from itertools import product
import json
from pathlib import Path
import sys


def need(ok, why):
    if not ok:
        raise ValueError(why)


def arcs(r):
    return {(i, j) for i, row in enumerate(r) for j in range(4) if row & (1 << j)}


def graph(a, b, overlay):
    g = [set() for _ in range(8)]
    for i, j in a:
        g[i].add(j)
    for i, j in b:
        g[i+4].add(j+4)
    for i, j in ([(0,4),(1,5),(2,6),(3,7)] if overlay else [(2,4),(3,5)]):
        g[i].add(j)
        g[j].add(i)
    ports = (0,1,6,7)
    rows = []
    for u in ports:
        seen, stack = {u}, [u]
        while stack:
            for v in g[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        rows.append(sum(2**j for j, v in enumerate(ports) if v in seen))
    return tuple(rows)


def bits(r):
    return (r[0] >> 2) | ((r[1] >> 2) << 2)


def multiply(a, b):
    # Two independent row selections, packed into one nibble.
    def row(x):
        return ((b & 3) if x & 1 else 0) | ((b >> 2) if x & 2 else 0)
    return row(a) | row(a >> 2) << 2


def check(kind, data):
    states = list(map(tuple, data['states']))
    size = 15 if kind == 'U' else 355
    need(len(states) == len(set(states)) == size, 'state count')
    # Exhaust the twelve off-diagonal choices, then check transitivity by triples.
    edges = [(i,j) for i in range(4) for j in range(4) if i != j]
    universe = set()
    for flags in product((0,1), repeat=12):
        a = {e for e, flag in zip(edges, flags) if flag} | {(i,i) for i in range(4)}
        if kind == 'U' and any((j,i) not in a for i,j in a):
            continue
        if all((i,k) in a for i,j in a for u,k in a if j == u):
            universe.add(frozenset(a))
    need({frozenset(arcs(r)) for r in states} == universe, 'universe')
    need(all(len(r)==4 and all(type(x) is int and 0<=x<16 for x in r) for r in states), 'rows')
    index = {r:i for i,r in enumerate(states)}
    raw = [arcs(r) for r in states]
    flip = lambda i: (i+2)%4
    rev = [index[tuple(sum(1<<flip(j) for u,j in a if u==flip(i)) for i in range(4))] for a in raw]
    tables = {op:[[index[graph(a,b,op=='O')] for b in raw] for a in raw] for op in 'JO'}
    obs = [((0,2) in a and (1,3) in a) for a in raw]
    expected = dict(zip(('J','O','JR','JO','JOR'), (12,14,12,15,15) if kind=='U' else (16,49,166,355,355)))
    need(data['results'].keys()==expected.keys(), 'grammars')
    masks = [bits(r) for r in states]
    for i,j in product(range(size),repeat=2):
        need(multiply(masks[i],masks[j])==masks[tables['J'][i][j]], 'Boolean product')
    for ops, count in expected.items():
        cert = data['results'][ops]
        c, laws = cert['classes'], cert['laws']
        need(len(c)==size and set(c)==set(range(count)), 'class coverage')
        need(len(set(zip(c,obs)))==count, 'observation')
        need(set(laws)==set(ops), 'operations')
        if ops == 'J':
            need(len(set(zip(c,masks)))==len(set(masks))==count, 'forward factor')
        if ops == 'JR':
            pairs = [(masks[i],masks[rev[i]]) for i in range(size)]
            need(len(set(zip(c,pairs)))==len(set(pairs))==count, 'two factors')
        for op in ops:
            t = laws[op]
            need(len(t)==count, 'law size')
            if op=='R':
                need(all(t[c[i]]==c[rev[i]] for i in range(size)), 'reverse')
            else:
                need(all(len(row)==count for row in t), 'row size')
                for i,j in product(range(size), repeat=2):
                    need(t[c[i]][c[j]]==c[tables[op][i][j]], 'composition')
        def signature(i):
            out = []
            for steps in cert['tests']:
                x = i
                for step in steps:
                    op = step[0]
                    need(op in ops, 'operation outside grammar')
                    if op == 'R':
                        need(step==['R'], 'reverse step')
                        x = rev[x]
                    else:
                        _,side,k = step
                        need(side in ('left','right') and 0<=k<size, 'context')
                        x = tables[op][k][x] if side=='left' else tables[op][x][k]
                out.append(obs[x])
            return tuple(out)
        signatures = [signature(i) for i in range(size)]
        need(len(set(signatures))==len(set(zip(signatures,c)))==count, 'witness coverage')
        print(kind,ops,count,'classes,',count*(count-1)//2,'distinguished pairs')
        if len(sys.argv)>1 and sys.argv[1:3]==[kind,ops]:
            i,j = map(int,sys.argv[3:])
            print('first witness:', next((p for p,x,y in zip(cert['tests'],signatures[i],signatures[j]) if x!=y),None))
    print('forward codes',sorted(set(masks)))


if __name__ == '__main__':
    d = json.loads(Path('certificate.json').read_text())
    for kind in 'UD':
        check(kind,d[kind])
