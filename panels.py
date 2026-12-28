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


def noncrossing_words(width):
    """Canonical noncrossing partitions, ports L top-down then R top-down.

    Cyclic boundary order reverses the right column. Widths 2..4 only;
    historical four-port codes and unrestricted operations are untouched.
    """
    from itertools import combinations
    if type(width) is not int or not 2 <= width <= 4:
        raise ValueError("supported planar widths are 2, 3, 4")
    order = tuple(range(width)) + tuple(range(2*width-1,width-1,-1))
    quadruples = tuple(combinations(order,4))

    def generate(prefix):
        if len(prefix) == 2*width:
            if not any(prefix[a] == prefix[c] != prefix[b] == prefix[d]
                       for a,b,c,d in quadruples):
                yield prefix
            return
        for v in range(max(prefix, default=-1)+2):
            yield from generate(prefix+(v,))

    return tuple(generate(()))


class PlanarBoundary:
    """Finite planar partition monoid: serial aligned gluing, discard loops."""
    def __init__(self, width):
        self.words = noncrossing_words(width)
        self.width = width
        self.code = {word:i for i,word in enumerate(self.words)}
        self.count = len(self.words)
        self.identity = self.code[tuple(range(width))*2]
        self._outer = tuple(range(width)) + tuple(range(2*width,3*width))
        links = [tuple((i,word.index(label)) for i,label in enumerate(word)
                       if i != word.index(label)) for word in self.words]
        self._left = tuple(links)
        self._right = tuple(tuple((a+width,b+width) for a,b in es) for es in links)

    def validate(self, rank):
        if type(rank) is not int or not 0 <= rank < self.count:
            raise ValueError("invalid planar partition rank")
        return rank

    def direct(self, a, b):
        """Direct union-find on three columns; returns canonical rank."""
        a,b = self.validate(a),self.validate(b)
        parent = list(range(3*self.width))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for edges in (self._left[a],self._right[b]):
            for i,j in edges:
                parent[root(i)] = root(j)
        return self.code[canonical(root(i) for i in self._outer)]

    def table(self):
        """Compact full pair table. A build checks closure by ranking every result."""
        from array import array
        kind = "B" if self.count <= 256 else "H"
        return array(kind, (self.direct(a,b) for a in range(self.count)
                            for b in range(self.count)))

    def lookup(self, table, a, b):
        return table[self.count*self.validate(a)+self.validate(b)]

    def connected(self, rank, a, b):
        word = self.words[self.validate(rank)]
        if not 0 <= a < len(word) or not 0 <= b < len(word):
            raise ValueError("invalid port")
        return word[a] == word[b]

    def grid_generators(self):
        """All partitions induced by edge subsets of a two-column unit grid."""
        w = self.width
        edges = ([(i,i+1) for i in range(w-1)] +
                 [(w+i,w+i+1) for i in range(w-1)] +
                 [(i,w+i) for i in range(w)])
        result = []
        for mask in range(1<<len(edges)):
            labels = list(range(2*w))
            for k,(a,b) in enumerate(edges):
                if mask & (1<<k):
                    x,y = labels[a],labels[b]
                    labels = [x if v == y else v for v in labels]
            result.append(self.code[canonical(labels)])
        return tuple(result)
