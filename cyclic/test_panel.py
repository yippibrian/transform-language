import random
import unittest
from itertools import product
from math import inf
from .panel import Chain, EDGES, word, distances, SURVIVE


def oracle(masks):
    # All-port closure on the glued graph. Independent of path enumeration.
    n = 4 * len(masks) + 2
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for j, m in enumerate(masks):
        for bit, (u, v) in enumerate(EDGES):
            if m >> bit & 1:
                d[u + 4 * j][v + 4 * j] = 1
    for k in range(n):
        for row in d:
            if row[k] == inf:
                continue
            for i, c in enumerate(d[k]):
                row[i] = min(row[i], row[k] + c)
    return d


def cross(d):
    return tuple(d[i][j] for i, j in product((0, 1), (-2, -1)))


class TestPanel(unittest.TestCase):
    def test_all_masks(self):
        words = [word(i) for i in range(4096)]
        self.assertEqual(len(set(words)), 113)
        for m, w in enumerate(words):
            self.assertEqual(distances(w), cross(oracle([m])))
            for i, mask in enumerate(SURVIVE):
                self.assertEqual(w & mask, words[m & ~(1 << i)])

    def test_backup(self):
        ports = (0, 1, 4, 5)

        def view(m):
            d = oracle([m])
            return [d[i][j] for i, j in product(ports, repeat=2)]

        self.assertEqual(view(1127), view(1126))
        c = Chain([1127, 4095])
        old = c.answer
        self.assertEqual(c.delete(0, (2, 3)), 0)
        self.assertEqual(c.answer, old)
        self.assertEqual(c.words[0], word(1127 & ~(1 << 5)))
        c.delete(0, (0, 1))
        self.assertEqual(c.answer[1], inf)
        self.assertEqual(c.delete(0, (0, 1)), 0)

    def test_chain(self):
        rng = random.Random(91)
        for _ in range(30):
            ms = [rng.randrange(4096) for i in range(4)]
            c = Chain(ms)
            for _ in range(10):
                i = rng.randrange(4)
                j = rng.randrange(12)
                ms[i] &= ~(1 << j)
                c.delete(i, EDGES[j])
                self.assertEqual(c.answer, cross(oracle(ms)))

    def test_invalid(self):
        for ms in [[], [0] * 3, [-1], [4096], [True]]:
            with self.assertRaises(ValueError):
                Chain(ms)
        with self.assertRaises(IndexError):
            Chain([0]).delete(-1, (0, 1))
