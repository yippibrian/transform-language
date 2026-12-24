"""Four ports in column order LT, LB, RT, RB. Codes match the historical table."""
from itertools import product


def canonical(labels):
    seen = {}
    return tuple(seen.setdefault(k, len(seen)) for k in labels)


WORDS = sorted({canonical(p) for p in product(range(4), repeat=4)})
CODE = {p: i for i, p in enumerate(WORDS)}
CROSS = CODE[0, 1, 1, 0]
MODES = ("join", "reverse_join", "overlay")


def validate(code):
    if type(code) is not int or not 0 <= code < 15:
        raise ValueError("reserved or invalid partition")
    return code


def edges_checked(edges):
    rows = []
    for a, b in edges:
        if any(type(x) is not int or x < 0 for x in (a, b)):
            raise ValueError("vertices must be nonnegative integers")
        rows.append((a, b))
    return rows


def partition(edges, ports=range(4)):
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[root(a)] = root(b)
    return CODE[canonical(root(x) for x in ports)]


def direct(a, b, mode="join"):
    left, right = WORDS[validate(a)], WORDS[validate(b)]
    mapping = {"join": (2, 3, 4, 5), "reverse_join": (3, 2, 4, 5),
               "overlay": (0, 1, 2, 3)}[mode]
    edges = [(m[i], m[s.index(k)]) for s, m in ((left, range(4)), (right, mapping))
             for i, k in enumerate(s)]
    return partition(edges, (0, 1, mapping[2], mapping[3]))


TABLE = {mode: bytes(direct(i, j, mode) if max(i, j) < 15 else 255
                     for i, j in product(range(16), repeat=2)) for mode in MODES}


def combine(a, b, mode="join"):
    return validate(TABLE[mode][16 * validate(a) + validate(b)])


def planar(a, b, mode="join"):
    c = combine(a, b, mode)
    if CROSS in (a, b, c):
        raise ValueError("crossing partition")
    return c
