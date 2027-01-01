import unittest
from itertools import product

from .finite import Failure, check, combine, factor, distinguish, residual, traverse


class Contribution(unittest.TestCase):
    def test_all_binary_coordinates(self):
        maps = [dict(enumerate((v,) for v in values))
                for values in product(range(2), repeat=4)]
        for a, b in product(maps, repeat=2):
            result = factor(a, b)
            joined = combine(a, b)
            if isinstance(result, Failure):
                x, y = result.left, result.right
                self.assertEqual(a[x], a[y])
                self.assertNotEqual(b[x], b[y])
                self.assertGreater(len(set(joined.values())), len(set(a.values())))
            else:
                self.assertEqual({x: result[k] for x, k in a.items()}, b)
                self.assertEqual(len(set(joined.values())), len(set(a.values())))

    def test_source_alignment_and_preconditions(self):
        a = {0: (0,), 1: (0,)}
        self.assertEqual(combine(a, {1: (4,), 0: (5,)})[0], (0, 5))
        for b in ({0: (1,)}, {0: (), 1: ()}, {0: (0,), 1: (1, 2)},
                  {0: (0,), 2: (0,)}, {0: 0, 1: 1}):
            with self.assertRaises(ValueError):
                combine(a, b)
        with self.assertRaises(ValueError):
            combine({}, {})

    def test_boundary_change(self):
        for width in range(1, 7):
            sites = range(2 * width)
            obs = lambda x: x % width
            codes = {x: (obs(x),) for x in sites}
            for wrap in (False, True):
                ops = {"next": traverse(sites, cyclic=wrap)}
                self.assertEqual(distinguish(codes, obs, ops, 0, width),
                                 None if wrap else ("next",) * width)
                self.assertEqual(isinstance(check(codes, obs, ops), Failure), not wrap)
                more = residual(codes, obs, ops)
                self.assertEqual(bool(more), not wrap)
                if more:
                    repaired = combine(codes, {x: (more[x],) for x in sites})
                    self.assertEqual(len(set(repaired.values())), len(sites))
                    self.assertNotIsInstance(check(repaired, obs, ops), Failure)
