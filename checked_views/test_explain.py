import unittest
from itertools import product, combinations
from .explain import behavior
from .explain_demo import run


class Explanation(unittest.TestCase):
    def test_demo(self):
        bases, trace, report = run()
        self.assertEqual(bases, [("remaining",), ("high", "low")])
        self.assertEqual(trace, ("advance", "advance"))
        self.assertIsNotNone(report.missing)
        self.assertIsNotNone(report.redundant)
        self.assertFalse(report.exact)

    def test_constant_and_refusal(self):
        b = behavior([None, 1], lambda _: None, {})
        self.assertEqual(list(b.bases({})), [()])
        self.assertIsNone(b.separate(None, 1))
        b = behavior([None, 1], lambda _: None, {"try": lambda x: (x is None, x)})
        self.assertEqual(b.separate(None, 1), ("try",))
        self.assertTrue(b.compare({None: (1,), 1: (0,)}).exact)
        self.assertEqual(list(b.bases({"bad": lambda _: 0})), [])
        self.assertRaises(ValueError, list, b.bases({"x": int}, limit=0))
        self.assertRaises(ValueError, b.compare, {None: [], 1: []})
        self.assertRaises(ValueError, b.compare, {1: (1,)})
        self.assertRaises(ValueError, behavior, [0], bool, {"move": lambda _: (0, 1)})

    def test_exhaustive_three_state(self):
        # One unary operation. Compare direct observation traces to the first
        # repeated ordered pair, independent of partition construction.
        states = range(3)
        for row in product(states, repeat=3):
            for obs in product(range(2), repeat=3):
                b = behavior(states, obs.__getitem__, {"go": lambda x: (0, row[x])})
                for x, y in combinations(states, 2):
                    i, j = x, y
                    seen = set()
                    while (i, j) not in seen and obs[i] == obs[j]:
                        seen.add((i, j))
                        i, j = row[i], row[j]
                    same = obs[i] == obs[j]
                    self.assertEqual(b.partition[x] == b.partition[y], same)
                    self.assertEqual(b.separate(x, y), None if same else ("go",)*len(seen))
                    report = b.compare({s: (s not in (x, y),) for s in states})
                    self.assertEqual(report.missing is None, same)
