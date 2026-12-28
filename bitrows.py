"""Alternative direct closure with six small integer rows."""
from panels import CODE, WORDS, canonical, validate


def rows(word, ports):
    return tuple(sum(1 << ports[j] for j, y in enumerate(word) if x == y) for x in word)


MAPS = {"join": (2, 3, 4, 5), "reverse_join": (3, 2, 4, 5), "overlay": (0, 1, 2, 3)}
LEFT = [rows(w, range(4)) for w in WORDS]
RIGHT = {m: [rows(w, ports) for w in WORDS] for m, ports in MAPS.items()}


def closure(a, b, mode="join"):
    r = [*LEFT[validate(a)], 16, 32]
    ports = MAPS[mode]
    for dest, bits in zip(ports, RIGHT[mode][validate(b)]):
        r[dest] |= bits
    for k in range(6):
        for i in range(6):
            if r[i] & (1 << k):
                r[i] |= r[k]
    return CODE[canonical([r[0], r[1], r[ports[2]], r[ports[3]]])]


class PlanarBitRows:
    """Wide counterpart of closure(): precompute masks, close via bit operations."""
    def __init__(self, algebra):
        self.algebra = algebra
        self.w = w = algebra.width
        self.left = tuple(rows(word,range(2*w)) for word in algebra.words)
        self.right = tuple(rows(word,range(w,3*w)) for word in algebra.words)

    def join(self, a, b):
        p,w = self.algebra,self.w
        a,b = p.validate(a),p.validate(b)
        r = [*self.left[a], *(1<<i for i in range(2*w,3*w))]
        for i,bits in enumerate(self.right[b],w):
            r[i] |= bits
        for k in range(3*w):
            mask = 1<<k
            for i in range(3*w):
                if r[i] & mask:
                    r[i] |= r[k]
        return p.code[canonical(r[i] for i in p._outer)]
