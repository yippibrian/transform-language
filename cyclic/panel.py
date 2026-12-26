"""Directed unit edges. Bit positions are part of this example's contract."""

from math import inf
from itertools import product

EDGES = (
    (0, 2),
    (0, 1),
    (1, 3),
    (1, 0),
    (2, 4),
    (2, 3),
    (3, 5),
    (3, 2),
    (4, 0),
    (4, 5),
    (5, 1),
    (5, 4),
)


def paths(start, vertex, seen, mask):
    """Enumerate simple paths, including ones passing through other ports."""
    if vertex in (4, 5):
        yield 2 * start + vertex - 4, mask
    for i, (u, v) in enumerate(EDGES):
        if u == vertex and v not in seen:
            yield from paths(start, v, seen | {v}, mask | (1 << i))


PATHS = sorted(p for s in (0, 1) for p in paths(s, s, {s}, 0))
SURVIVE = tuple(
    sum(1 << k for k, (_, p) in enumerate(PATHS) if not (p >> j) & 1)
    for j in range(len(EDGES))
)


def word(mask):
    if type(mask) is not int or not 0 <= mask < 1 << len(EDGES):
        raise ValueError("Expected a 12-bit edge mask")
    return sum(1 << k for k, (_, p) in enumerate(PATHS) if p & ~mask == 0)


def distances(bits):
    out = [inf] * 4
    for k, (pair, p) in enumerate(PATHS):
        if bits >> k & 1:
            out[pair] = min(out[pair], p.bit_count())
    return tuple(out)


def join(a, b):
    """Two matching seam vertices, fresh interiors and nonnegative costs."""
    return tuple(
        min(a[2 * i + k] + b[2 * k + j] for k in range(2))
        for i, j in product(range(2), repeat=2)
    )


class Chain:
    """Fixed sequence of panels. Deletions only. Leaf order is left to right."""

    def __init__(self, masks):
        self.words = list(map(word, masks))
        n = len(self.words)
        if not n or n & (n - 1):
            raise ValueError("Use a positive power of two")
        self._tree = [None] * n + list(map(distances, self.words))
        for i in reversed(range(1, n)):
            self._tree[i] = join(self._tree[2 * i], self._tree[2 * i + 1])

    @property
    def answer(self):
        return self._tree[1]

    def delete(self, index, edge):
        """Return parent recalculations. Deleting a missing edge is harmless."""
        if type(index) is not int or not 0 <= index < len(self.words):
            raise IndexError(index)
        j = EDGES.index(edge)
        # Save the new repair state even if none of today's distances change.
        self.words[index] &= SURVIVE[j]
        i = len(self.words) + index
        new = distances(self.words[index])
        count = 0
        while self._tree[i] != new:
            self._tree[i] = new
            i //= 2
            if not i:
                break
            new = join(self._tree[2 * i], self._tree[2 * i + 1])
            count += 1
        return count
