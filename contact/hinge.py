"""Fold a triangle about two different seams in the triangular grid."""

from fractions import Fraction as F
from .rolling import ck
from math import sqrt
import itertools


# (x,sqrt(3)y,sqrt(3)z) in physical coordinates.
def turn(v):
    x, y, z = v
    return (x / 2 - 3 * y / 2, x / 2 + y / 2, z)


def spin(v, k):
    for i in range(k % 6):
        v = turn(v)
    return v


def fold(v, k, s=1):
    x, y, z = spin(v, -k)
    return spin((x, (3 * y - s * 4 * z) / 5, (s * 4 * y + 3 * z) / 5), k)


def dot(a, b):
    return a[0] * b[0] + 3 * (a[1] * b[1] + a[2] * b[2])


def xyz(v):
    return tuple(float(x) * r for x, r in zip(v, (1, sqrt(3), sqrt(3))))


def rod(v, k):
    import math

    a = (math.cos(k * math.pi / 3), math.sin(k * math.pi / 3), 0)
    dot = sum(x * y for x, y in zip(a, v))
    return tuple(
        0.6 * v[i]
        + 0.8 * (a[(i + 1) % 3] * v[(i + 2) % 3] - a[(i + 2) % 3] * v[(i + 1) % 3])
        + 0.4 * dot * a[i]
        for i in range(3)
    )


def run():
    v = (F(1), F(0), F(0))
    for k in range(6):
        edge = spin(v, k)
        ck(fold(edge, k) == edge)
        for seq in itertools.product(range(6), repeat=3):
            w = edge
            p = xyz(w)
            for i in seq:
                u = fold(w, i)
                p = rod(p, i)
                ck(fold(u, i, -1) == w and dot(u, u) == dot(w, w))
                ck(max(abs(x - y) for x, y in zip(p, xyz(u))) < 1e-12)
                w = u
    print("ordered folds", fold(fold(v, 0), 1), fold(fold(v, 1), 0))
    ck(fold(fold(v, 0), 1) != fold(fold(v, 1), 0))
    print("fold triples checked", 6**4)
