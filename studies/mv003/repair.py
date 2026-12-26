"""Search a four-symbol XOR tag and replay the two-marker wheel independently."""
from itertools import combinations, permutations, product
from collections import defaultdict
import json
from pathlib import Path


def need(ok, why):
    if not ok:
        raise ValueError(why)


def search(q):
    # Normalize by XORing row/column constants. Every rectangle XOR stays fixed.
    # For any two rows the four column differences must all be distinct.
    for row in permutations(range(q),4):
        if row[0] != 0:
            continue
        for other in permutations(range(q),4):
            if other[0] == 0 and len({a^b for a,b in zip(row,other)})==4:
                return [(0,0,0,0),row,other]
    return None


def rc(x):
    return (x%12)//4, (x%16)//4


def margins(p):
    return tuple(tuple(sorted(x%d for x in p)) for d in (12,16))


def pairing(p):
    # Relative order within a shared residue, needed only for ambiguous rectangles.
    a,b = p
    return int((a%12-b%12)*(a%16-b%16)<0)


def run():
    table = search(4)
    need(search(2) is None and table is not None,'tag width')
    print('normalized tag rows',table)
    codes = [table[rc(i)[0]][rc(i)[1]] for i in range(48)]
    def tag(p):
        return codes[p[0]]^codes[p[1]]
    def packed(p):
        return sum(1<<x for x in p)
    masks = [sum(1<<i for i,t in enumerate(codes) if t & bit) for bit in (1,2)]
    print('masks',list(map(hex,masks)))
    states = list(combinations(range(48),2))
    groups = defaultdict(list)
    for p in states:
        groups[margins(p)].append(p)
        w = packed(p)
        need(tag(p)==sum(((w&m).bit_count()%2)<<i for i,m in enumerate(masks)), 'parity')
    need(len(groups)==1056 and max(map(len,groups.values()))==2, 'fibers')
    for code in (pairing,tag):
        decode = {(margins(p),code(p)):p for p in states}
        need(len(decode)==1128,'injectivity')
    # A tag alone need not descend through a rotation.
    examples = {}
    for p in states:
        q = tuple(sorted((x+1)%48 for x in p))
        examples.setdefault(tag(p),{}).setdefault(tag(q),p)
    need(any(len(v)>1 for v in examples.values()),'tag closure control')
    print('same tag, different successors',next((t,v) for t,v in examples.items() if len(v)>1))
    data = json.loads(Path('geometry.json').read_text())['pair']
    need(data['points']==list(map(list,states)), 'state order')
    def rotate(w):
        return ((w<<1)&((1<<48)-1)) | (w>>47)
    def reflect(w):
        return sum(1<<((-i)%48) for i in range(48) if w>>i&1)
    def swap(w):
        return w^3 if w&3 in (1,2) else w
    ops = dict(turn=rotate,reflect=reflect,swap01=swap)
    index = {packed(p):i for i,p in enumerate(states)}
    for key,d in data['results'].items():
        moduli={'(12,)':[12],'(16,)':[16],'(12, 16)':[12,16],'(48,)':[48],'both+swap':[12,16]}[key]
        obs_masks=[sum(1<<i for i in range(0,48,m)) for m in moduli]
        c=d['classes']
        need(set(d['laws'])==set(list(ops)[:3 if key=='both+swap' else 2]),'moves')
        sig={}
        for w,i in index.items():
            for name,row in d['laws'].items():
                need(row[c[i]]==c[index[ops[name](w)]],'quotient transition')
            results=[]
            for path in d['tests']:
                v=w
                for name in path:
                    need(name in d['laws'],'inadmissible step')
                    v=ops[name](v)
                results.append(tuple((v&m).bit_count() for m in obs_masks))
            need(sig.setdefault(c[i],tuple(results))==tuple(results),'signature varies')
        need(d['tests'][0]==[] and len(set(sig.values()))==len(sig)==d['count'],'minimality')
    print('all pair certificates replayed, both supplements exact')
    # A three-marker counterexample for fixed width, not a new model claim.
    triples=list(combinations(range(0,48,4),3))
    for u,v in combinations(triples,2):
        if margins(u)==margins(v) and (codes[u[0]]^codes[u[1]]^codes[u[2]])==(codes[v[0]]^codes[v[1]]^codes[v[2]]):
            print('three-marker limit',u,v)
            return
    raise ValueError('negative control missing')


if __name__=='__main__':
    run()
