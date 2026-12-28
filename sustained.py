"""Closed-loop frame workload. See SUSTAINED-CRITERIA.md for the locked comparison."""
from collections import defaultdict
from itertools import combinations, product
from random import Random
from statistics import median
from time import perf_counter_ns
import json
import platform

from coupled_tree import Tree, dense_join
from diagnostic_partitions import partition, role_probe
import frame_selector as ref

OPS = ((1, 0), (2, 1))
STATES = tuple(product(range(7), range(4), range(22), range(4)))
NUM = {s:i for i,s in enumerate(STATES)}
TRIPLES = tuple(combinations(range(9), 3))


def require(test, context):
    if not test:
        raise ValueError(context)


def dense():
    return {c:tuple(NUM[ref.replay([c],s)] for s in STATES) for c in OPS}


def discover(maps, threshold=False):
    # Only black-box successor indices and the visible coordinates are consumed.
    def visible(i):
        p,q,x,z = STATES[i]
        return (p,q,z,x<10) if threshold else (p,q,z)
    labels, _, sizes = partition(range(len(STATES)),
                                 {c:t.__getitem__ for c,t in maps.items()}, visible)
    rejected = []
    for divisor in (d for d in range(1,23) if 22%d==0):
        fibers = defaultdict(set)
        for i,(p,q,x,z) in enumerate(STATES):
            fibers[p,q,x%divisor,z].add(labels[i])
        if len(fibers)==sizes[-1] and all(len(v)==1 for v in fibers.values()):
            break
        rejected.append(divisor)
    else:
        return sizes,rejected,None
    if divisor == 22:
        return sizes,rejected,None
    return sizes,rejected,divisor


def fit(samples, modulus):
    """Identify a univariate affine law by its images of zero and one."""
    values = dict(samples)
    b = values[0]
    a = (values[1]-b)%modulus
    require(all((a*x+b)%modulus==y for x,y in samples), 'non-affine')
    return a,b


def infer(maps):
    sizes,rejected,d = discover(maps)
    require(d is not None, 'use dense fallback')
    m = 22//d
    keys = tuple(product(range(7),range(4),range(d)))
    index = {key:i for i,key in enumerate(keys)}
    decode = {(x%d,x%m):x for x in range(22)}
    require(len(decode)==22,'incompatible complementary residues')
    leaves = {}
    for c,table in maps.items():
        groups = defaultdict(list)
        for i,(p,q,x,z) in enumerate(STATES):
            groups[p,q,x%d].append((x,z,*STATES[table[i]]))
        rows = []
        for key in keys:
            g = groups[key]
            targets = {(p,q,y%d) for x,z,p,q,y,w in g}
            require(len(targets)==1,'selector dependence')
            a,b = fit([(x%m,y%m) for x,z,p,q,y,w in g],m)
            s,t = fit([(z,w) for x,z,p,q,y,w in g],4)
            require(s in (1,3),'not a square symmetry')
            rows.append((index[targets.pop()],a,b,s,t))
        leaves[c] = tuple(rows)

    def join(left,right):
        out = []
        for j,a,b,s,t in left:
            k,c,e,u,v = right[j]
            out.append((k,c*a%m,(c*b+e)%m,u*s%4,(u*t+v)%4))
        return tuple(out)

    def read(root,state):
        p,q,x,z = state
        j,a,b,s,t = root[index[p,q,x%d]]
        p,q,r = keys[j]
        return p,q,decode[r,(a*x+b)%m],(s*z+t)%4

    for c,table in maps.items():
        require(all(read(leaves[c],s)==STATES[table[i]] for i,s in enumerate(STATES)),c)
    # Search for fixed translations that commute with every command.
    shifts = []
    for dx,dz in product(range(22),range(4)):
        def shift(i):
            p,q,x,z = STATES[i]
            return NUM[p,q,(x+dx)%22,(z+dz)%4]
        if all(t[shift(i)]==shift(t[i]) for t in maps.values() for i in range(len(t))):
            shifts.append((dx,dz))
    return leaves,join,read,dict(sizes=sizes,rejected=rejected,divisor=d,
            row_count=len(keys),commuting_shifts=shifts)


def plans():
    return [[role_probe(t,9,r) for t in TRIPLES] for r in (False,True)]


def run(mode, starts, commands, events, probes, maps, learned):
    start = perf_counter_ns()
    seq = list(commands)
    joins = 0
    if mode=='prefix':
        cache = []
        for state in starts:
            row = [NUM[state]]
            for c in seq:
                row.append(maps[c][row[-1]])
            cache.append(row)
    elif mode!='direct':
        if mode=='learned':
            leaves,join,read,_ = learned
        elif mode=='supplied':
            leaves,join,read = {c:ref.action(c) for c in OPS},ref.compose,ref.evaluate
        else:
            leaves,join = maps,dense_join
            read = lambda root,s:STATES[root[NUM[s]]]
        tree = Tree([leaves[c] for c in seq],join)
    built = perf_counter_ns()
    previous = 0
    trace = []
    for token,challenge in events:
        pos = (token+previous)%len(seq)
        c = OPS[seq[pos]==OPS[0]]
        seq[pos] = c
        if mode=='prefix':
            for row in cache:
                for j in range(pos,len(seq)):
                    v = maps[seq[j]][row[j]]
                    if row[j+1]==v:
                        break
                    row[j+1] = v
            answers = tuple(STATES[row[-1]] for row in cache)
        elif mode=='direct':
            answers = tuple(ref.replay(seq,s) for s in starts)
        else:
            joins += tree.replace(pos,leaves[c])
            answers = tuple(read(tree.nodes[1],s) for s in starts)
        p,q,x,z = answers[0]
        i = (challenge+12*p+3*q+z)%84
        # The device sees the placement. The decoder sees only the changed set.
        shift,undo,decoder = probes[0][i]
        a = TRIPLES[i]
        k = x%3
        original = a[k:]+a[:k]
        u,v,w = original
        moved = (v+shift)%9
        decoded = decoder[frozenset((u,moved,w))]
        require(decoded==original and (u,(moved+undo)%9,w)==original,'return')
        previous = decoded[1]
        trace.append((pos,answers,i,previous,probes[1][i] is None))
    end = perf_counter_ns()
    if mode not in ('prefix','direct'):
        final = [read(tree.nodes[1],s) for s in STATES]
    else:
        final = None
    return (built-start)/1e6,(end-built)/1e6,trace,seq,final,joins


def main():
    rng = Random(613)
    commands = [rng.choice(OPS) for _ in range(128)]
    events = [(rng.randrange(128),rng.randrange(84)) for _ in range(256)]
    population = rng.sample(STATES,16)
    # A common prefix permits messages to share work if they actually coalesce.
    modes = ['direct','prefix','dense','supplied','learned']
    setup = defaultdict(list)
    for _ in range(5):
        a = perf_counter_ns()
        maps = dense()
        b = perf_counter_ns()
        learned = infer(maps)
        c = perf_counter_ns()
        probes = plans()
        e = perf_counter_ns()
        for name,x in [('maps',b-a),('inference',c-b),('probes',e-c)]:
            setup[name].append(x/1e6)
    timing = {k:median(v) for k,v in setup.items()}
    report = dict(machine=platform.machine(),python=platform.python_version(),
                  discovered=learned[3],threshold=discover(maps,True),
                  setup_ms=timing,workloads={})
    for n in (1,16):
        data = defaultdict(list)
        for rep in range(5):
            for mode in modes[rep:]+modes[:rep]:
                build,elapsed,trace,seq,final,joins = run(mode,population[:n],commands,
                                                         events,probes,maps,learned)
                if rep==0 and mode=='direct':
                    oracle = trace
                    target = [ref.replay(seq,s) for s in STATES]
                    check = list(commands)
                    for pos,*_ in trace:
                        check[pos] = OPS[check[pos]==OPS[0]]
                    require(check==seq,'unrelated change')
                require(trace==oracle and check==seq, mode)
                if final is not None:
                    require(target==final,mode)
                overhead = timing['probes']
                if mode in ('prefix','dense','learned'):
                    overhead += timing['maps']
                if mode=='learned':
                    overhead += timing['inference']
                data[mode].append([build,elapsed,build+elapsed+overhead,joins])
        med = {k:list(map(median,zip(*rows))) for k,rows in data.items()}
        best = min(med[k][2] for k in modes if k!='learned')
        report['workloads'][n] = dict(build_run_total_ms_joins=med,
                    speed_pass=med['learned'][2]<=.9*best,
                    distinct_memberships=len({e[2] for e in oracle}),
                    restricted_failures=sum(e[4] for e in oracle))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
