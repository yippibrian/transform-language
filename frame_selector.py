"""Inherited 7/4 clocks, a parity guard and a square frame. Modern model."""
from itertools import product
from coupled_tree import Tree

KEYS = tuple(product(range(7), range(4), range(2)))
INDEX = {k: i for i, k in enumerate(KEYS)}
IDENTITY = tuple((i, 1, 0, 1, 0) for i in range(len(KEYS)))


def action(command):
    """command = (pace, offset). Row acts on value mod 11 and corner mod 4."""
    pace, offset = command
    rows = []
    for p, q, odd in KEYS:
        sign = -1 if odd else 1
        a = 3 if odd else 7
        b = offset + p - q
        key = ((p + pace*sign) % 7, (q + 1 + odd) % 4, (a*odd+b) % 2)
        rows.append((INDEX[key], a, b % 11, sign, (q + pace) % 4))
    return tuple(rows)


def compose(left, right):
    out = []
    for j, a, b, s, t in left:
        k, c, d, u, v = right[j]
        out.append((k, c*a % 11, (c*b+d) % 11, u*s, (u*t+v) % 4))
    return tuple(out)


def evaluate(rows, state):
    p, q, x, corner = state
    k, a, b, s, t = rows[INDEX[p, q, x % 2]]
    p, q, odd = KEYS[k]
    y = (a*x+b) % 11
    return p, q, y+11*((y-odd) % 2), (s*corner+t) % 4


def replay(commands, state):
    p, q, x, z = state
    for pace, offset in commands:
        if x % 2:
            z = (q+pace-z) % 4
            x = (3*x+offset+p-q) % 22
            p, q = (p-pace) % 7, (q+2) % 4
        else:
            z = (z+q+pace) % 4
            x = (7*x+offset+p-q) % 22
            p, q = (p+pace) % 7, (q+1) % 4
    return p, q, x, z


class Program(Tree):
    def __init__(self, commands):
        super().__init__([action(c) for c in commands], compose)

    def edit(self, pos, command):
        return self.replace(pos, action(command))

    def read(self, state):
        return evaluate(self.nodes[1], state)
