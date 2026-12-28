"""Canonical finite-observation signature for unrestricted width-three distance joins.

Exact integers/Fractions and +infinity; nonnegative undirected weights.
Five zero-cost partitions per side give 100 distinct block-pair probes.
Not a compact storage format or a general dynamic distance engine.
"""
from fractions import Fraction
from itertools import combinations, product
from math import inf

from panels import canonical

PARTITIONS = ((0,0,0), (0,0,1), (0,1,0), (0,1,1), (0,1,2))
PAIRS = tuple(combinations(range(3), 2))
PROBES = tuple((p,q,i,j) for p,q in product(PARTITIONS,repeat=2)
               for i in range(3) if p.index(p[i])==i
               for j in range(3) if q.index(q[j])==j)


def valid_weight(x):
    return (type(x) in (int,Fraction) and x >= 0) or (
        type(x) is float and x == inf)


def validate(matrix, size):
    m = tuple(tuple(row) for row in matrix)
    if len(m)!=size or any(len(row)!=size for row in m):
        raise ValueError(f"expected {size}x{size} matrix")
    if any(not valid_weight(x) for row in m for x in row):
        raise ValueError("expected exact nonnegative weights or +infinity")
    if any(m[i][i]!=0 or any(m[i][j]!=m[j][i] for j in range(i))
           for i in range(size)):
        raise ValueError("expected symmetric weights and zero diagonal")
    return m


def _sum_weights(*values):
    # Do not coerce arbitrarily large integers to float when an edge is absent.
    return inf if inf in values else sum(values)


def closure(matrix):
    """Floyd closure of a validated symmetric edge-weight matrix."""
    d = [list(row) for row in matrix]
    for k in range(len(d)):
        for i in range(len(d)):
            for j in range(len(d)):
                d[i][j] = min(d[i][j], _sum_weights(d[i][k],d[k][j]))
    return tuple(tuple(row) for row in d)


def weight_matrix(size, edges):
    d = [[0 if i==j else inf for j in range(size)] for i in range(size)]
    for i,j,w in edges:
        if type(i) is not int or type(j) is not int or not (
                0 <= i < size and 0 <= j < size) or not valid_weight(w):
            raise ValueError("invalid weighted edge")
        d[i][j] = d[j][i] = min(d[i][j],w)
    return tuple(tuple(row) for row in d)


def profile(matrix):
    """100 values, indexed by PROBES; canonical observational signature."""
    matrix = validate(matrix,6)
    values = []
    for p,q in product(PARTITIONS,repeat=2):
        d = [list(row) for row in matrix]
        for offset,part in ((0,p),(3,q)):
            for i,j in PAIRS:
                if part[i]==part[j]:
                    d[offset+i][offset+j] = d[offset+j][offset+i] = 0
        c = closure(d)
        values.extend(c[i][j+3] for i in range(3) if p.index(p[i])==i
                      for j in range(3) if q.index(q[j])==j)
    return tuple(values)


def _partition_costs(weights):
    """Minimum sum of an edge subset realizing each zero partition."""
    m = validate(weights,3)
    costs = {p:inf for p in PARTITIONS}
    for mask in range(8):
        labels = list(range(3))
        cost = 0
        for k,(a,b) in enumerate(PAIRS):
            if mask & (1<<k):
                x,y = labels[a],labels[b]
                labels = [x if v==y else v for v in labels]
                cost = _sum_weights(cost,m[a][b])
        part = canonical(labels)
        costs[part] = min(costs[part],cost)
    return costs


def observed_distance(signature, left, right, source, target):
    """Exact outer cross distance with arbitrary exterior nonnegative weights.

    left/right: three seam-to-seam weights (symmetric 3x3 matrices).
    source/target: three incident weights from the queried outer ports.
    These may be shortest distances in larger exterior panels.
    """
    signature = tuple(signature)
    source,target = tuple(source),tuple(target)
    if (len(signature)!=len(PROBES) or len(source)!=3 or len(target)!=3
            or not all(valid_weight(x) for x in (*signature,*source,*target))):
        raise ValueError("invalid signature or selector weights")
    lc,rc = _partition_costs(left),_partition_costs(right)
    return min(_sum_weights(value,lc[p],rc[q],
               min(source[k] for k in range(3) if p[k]==p[i]),
               min(target[k] for k in range(3) if q[k]==q[j]))
               for (p,q,i,j),value in zip(PROBES,signature))
