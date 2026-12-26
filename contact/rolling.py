"""Oriented equal-edge contacts. Positive side of each edge holds the triangle."""

from math import pi, cos, sin, sqrt
from fractions import Fraction as F
from itertools import product


def ck(ok):
    if not ok:
        raise ValueError("contact check failed")


D = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))


def rot(p, k):
    a, b = p
    for _ in range(k % 6):
        a, b = -b, a + b
    return a, b


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def xy(p):
    return complex(p[0] + p[1] / 2, sqrt(3) * p[1] / 2)


def cis(t):
    return complex(cos(t), sin(t))


def word(seq):  # unit axial step, then heading increment
    p = (0, 0)
    h = 0
    for d in seq:
        p = add(p, D[h % 6])
        h += d
    return p, h, len(seq)


def join(a, b):
    p, h, n = a
    q, k, m = b
    return add(p, rot(q, h)), h + k, n + m


def read(w):
    p, h, n = w
    return p, h % 6, n % 3, (h - 2 * n) % 6, h - 2 * n, (5 * h + 6 * n) % 30


def independent(seq):
    # Rotate all three labeled vertices about successive contact pivots.
    verts = [0j, 1 + 0j, cis(pi / 3)]
    s = 0j
    theta = 0
    gear = 0
    for i, d in enumerate(seq):
        u = cis(theta)
        pivot = s + u
        ck(abs(verts[i % 3] - s) < 1e-8 and abs(verts[(i + 1) % 3] - pivot) < 1e-8)
        angle = (d - 2) * pi / 3
        verts = [pivot + (z - pivot) * cis(angle) for z in verts]
        theta += d * pi / 3
        s = pivot
        gear += d * pi / 3 - (12 / 20) * (angle - d * pi / 3)
    p, h, side, t, spin, g = read(word(seq))
    ck(abs(xy(p) - s) < 1e-8 and abs(verts[1] - verts[0] - cis(t * pi / 3)) < 1e-8)
    ck(abs(verts[side] - s) < 1e-8 and abs(cis(gear) - cis(g * pi / 15)) < 1e-8)
    return verts


def hinge(co, si):
    # Fold vertex (1/2,sqrt(3)/2,0) about base (0,0,0) to (1,0,0).
    ck(co * co + si * si == 1)
    p = (F(1, 2), co / 2, si / 2)  # y and z in units sqrt(3)
    for x in [0, 1]:
        ck((p[0] - x) ** 2 + 3 * (p[1] ** 2 + p[2] ** 2) == 1)
    return p


def run():
    count = 0
    for k in range(9):
        for seq in product((-1, 0, 1), repeat=k):
            independent(seq)
            for i in range(k + 1):
                ck(word(seq) == join(word(seq[:i]), word(seq[i:])))
            count += 1
    print("routes", count)
    for d in [1, -1, 0]:
        print("turn", d, "six contacts", read(word([d] * 6)))
    # Continuous sweep sanity check against hexagon half-planes.
    for d in [1, -1]:
        corners = [xy(word([d] * i)[0]) for i in range(6)]

        def inside(z, eps):
            return all(
                d * ((corners[(i + 1) % 6] - p).conjugate() * (z - p)).imag >= eps
                for i, p in enumerate(corners)
            )

        for i in range(6):
            v = independent([d] * i)
            p = corners[(i + 1) % 6]
            for a in range(121):
                for z in v:
                    u = p + (z - p) * cis((d - 2) * pi / 3 * a / 120)
                    ck(inside(u, -1e-9) if d == 1 else not inside(u, 1e-9))
    # Closure of regular hexagon, box-gear phase extension.
    for d in [1, -1]:
        ck(
            next(
                i
                for i in range(1, 31)
                if read(word([d] * i))[:4] == read(word([]))[:4]
                and read(word([d] * i))[-1] == 0
            )
            == 30
        )
    print("fold", hinge(F(3, 5), F(4, 5)), hinge(F(-7, 25), F(24, 25)))
    # For a nested hexagonal carrier, multiplication order matters.
    a = word([1])
    b = word([-1])
    ck(join(a, b) != join(b, a))
    print("nested orders", join(a, b), join(b, a))


if __name__ == "__main__":
    run()
