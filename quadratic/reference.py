"""Conventional sparse polynomials. No kernel, mask, grid or product imports."""
from fractions import Fraction
from itertools import product

NAMES = {(0, 0): "1", (1, 0): "a", (0, 1): "b", (1, 1): "ab"}


def poly(values):
    return dict(zip(NAMES, map(Fraction, values), strict=True))


def expand(*factors):
    # Multiply raw terms first. Reduce only at the end.
    out = poly([0]*4)
    for terms in product(*(f.items() for f in factors)):
        a = b = 0
        coefficient = Fraction(1)
        for (i, j), value in terms:
            a += i
            b += j
            coefficient *= value
        while a >= 2:
            a -= 2
            coefficient *= 2
        while b >= 2:
            b -= 2
            coefficient *= 3
        out[a, b] += coefficient
    return out


def conjugate(p, index):
    return {k: (-v if k[index] else v) for k, v in p.items()}


def relative(p):
    return expand(p, conjugate(p, 0))


def norm(p):
    u = conjugate(p, 0)
    return expand(p, u, conjugate(p, 1), conjugate(u, 1))


def symbolic(p):
    return " + ".join(f"({v})*{NAMES[k]}" for k, v in p.items() if v) or "0"


def staged_norm(p):
    r = relative(p)
    return expand(r, conjugate(r, 1))[0, 0]
