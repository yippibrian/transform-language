"""An experimental fixed-width grammar. Identity is independent of evaluation."""

from dataclasses import dataclass
from fractions import Fraction
from math import prod, gcd


def ck(v):
    if not v:
        raise ValueError("invalid letter, descriptor or incompatible domain")


@dataclass(frozen=True)
class Letter:
    """Alphabet tag, version, optional space descriptor and assigned integer."""

    alphabet: tuple
    value: int

    def __post_init__(self):
        ck(type(self.value) is int and self.value >= 0)
        ck(
            type(self.alphabet) is tuple
            and len(self.alphabet) >= 2
            and type(self.alphabet[1]) is int
        )
        if self.alphabet == ("atom", 1):
            ck(self.value < 256)
        else:
            ck(
                type(self.alphabet) == tuple
                and len(self.alphabet) == 3
                and self.alphabet[:2] == ("point", 1)
                and self.value < prod(shape(self.alphabet[2]))
            )


def size(ax):
    return 2 ** ax[0] * 3 ** ax[1] * 5 ** ax[2]


# little-endian fields per axis: exponents, slope, shift, cyclic flag
width = (3, 2, 2, 6, 6, 1)


def encode(*axes):
    ck(1 <= len(axes) <= 3)
    v = len(axes)
    k = 2
    for a in axes:
        ck(
            len(a) == 6
            and all(type(x) is int and 0 <= x < 1 << w for x, w in zip(a, width))
        )
        ck(2 <= size(a) <= 64 and 0 <= a[3] < size(a) and 0 <= a[4] < size(a))
        for x, w in zip(a, width):
            ck(0 <= x < 1 << w)
            v += x << k
            k += w
    return v


def decode(v):
    ck(type(v) is int and 0 < v < 1 << 62)
    z = v >> 2
    axes = []
    for _ in range(v & 3):
        a = []
        for w in width:
            a.append(z % 2**w)
            z >>= w
        axes.append(tuple(a))
    ck(encode(*axes) == v)
    return tuple(axes)


def shape(v):
    return tuple(map(size, decode(v)))


def tensor(u, v):
    axes = decode(u) + decode(v)
    ck(len(axes) <= 3)
    w = len(axes) + 4 * ((u >> 2) + ((v >> 2) << (20 * (u & 3))))
    ck(encode(*axes) == w)
    return w


def after(u, v):  # v after u
    ck(shape(u) == shape(v))
    out = []
    for x, y in zip(decode(u), decode(v)):
        ck(x[5] == y[5])
        n = size(x)
        out.append((*x[:3], x[3] * y[3] % n, (y[3] * x[4] + y[4]) % n, x[5]))
    return encode(*out)


def interpret(v, L, role):
    i = 0
    ck(L.alphabet == ("atom", 1))
    axes = list(decode(v))
    a = list(axes[i])
    n = size(a)
    if role == "step":
        return L.value % n
    if role == "scale":
        return (L.value * a[3]) % n
    if role == "expand":
        j = L.value % 3
        a[j] += 1
        axes[i] = tuple(a)
        return encode(*axes)
    raise ValueError("role")


def graph(v):
    """Generate points and directed edges. Last coordinate varies fastest."""
    axes = decode(v)
    ns = shape(v)
    alphabet = ("point", 1, v)
    points = [Letter(alphabet, i) for i in range(prod(ns))]
    edges = []
    for i in range(len(points)):
        for k, (n, a) in enumerate(zip(ns, axes)):
            stride = prod(ns[k + 1 :])
            x = i // stride % n
            # geometric step plus affine jump, directed and unit length
            js = {(a[3] * x + a[4]) % n}
            if a[5] or x + 1 < n:
                js.add((x + 1) % n)
            for j in sorted(js - {x}):
                edges.append((i, i + (j - x) * stride))
    return points, edges


def sym(v):
    return tuple(gcd(size(a), a[3] - 1) if a[5] else 1 for a in decode(v))


ROLES = ("step", "scale", "expand")


def context(v, role):
    decode(v)
    return (ROLES.index(role) << 62) | v


def evaluate(c, letter):
    ck(type(c) is int and 0 < c < 2**64 and c >> 62 < len(ROLES))
    return interpret(c % 2**62, letter, ROLES[c >> 62])


def rescale(x, n, m):
    t = Fraction(x * m, n)
    return t.numerator if t.denominator == 1 else None


def transfer(L, v):
    ck(L.alphabet[:2] == ("point", 1))
    old = shape(L.alphabet[2])
    new = shape(v)
    ck(len(old) == len(new))
    k = 0
    for j, (n, m) in enumerate(zip(old, new)):
        y = rescale((L.value // prod(old[j + 1 :])) % n, n, m)
        if y is None:
            return None
        k = k * m + y
    return Letter(("point", 1, v), k)
