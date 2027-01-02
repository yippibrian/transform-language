from itertools import product
import unittest
from .differences import construct, Instrument, Segment


class Differences(unittest.TestCase):
    def test_all_splits(self):
        for m in range(1, 5):
            f = construct(range(m))
            for n in range(1, 6):
                for xs in product(range(m), repeat=n):
                    s = f.fold(xs)
                    self.assertEqual(s.initial_answer(), xs[0])
                    self.assertEqual(s.delta, (xs[-1] - xs[0]) % m)
                    self.assertEqual(s.close(), sum(x != y for x, y in zip(xs, xs[1:]+xs[:1])))
                    for j in range(1, n):
                        self.assertEqual(s, f.fold(xs[:j]).then(f.fold(xs[j:])))

    def test_changed_requirement(self):
        f = construct([0, 1, 0])
        self.assertEqual(f.modulus, 2)
        self.assertEqual(f.fold([2, 1]).initial_answer(), 0)
        with self.assertRaises(ValueError):
            f.fold([0]).then(f.fold([2]))
        with self.assertRaises(ValueError):
            f.fold([2, 0]).close()
        g = construct(f.answers, identity=True)
        self.assertEqual(g.fold([0]).then(g.fold([2])).close(), 2)
        with self.assertRaises(ValueError):
            f.fold([0]).then(g.fold([2]))

    def test_distinct_contracts(self):
        f = construct([False, 0, None, (1,), (True,)])
        self.assertEqual(f.modulus, 5)
        self.assertIs(f.fold([0, 2]).initial_answer(), False)
        with self.assertRaises(ValueError) as cm:
            Instrument((1, True), (0, 0), 1)
        self.assertEqual(cm.exception.args[1:], (0, 1))
        a, b = f.fold([0, 0, 0]), f.fold([0, 1, 0])
        self.assertEqual(a.delta, b.delta)
        self.assertNotEqual(a.changes, b.changes)

    def test_domain(self):
        f = construct(range(3))
        for xs in ([], [True], [-1], [1, 3]):
            self.assertRaises(ValueError, f.fold, xs)
        self.assertRaises(ValueError, construct, [])
        self.assertRaises(ValueError, Segment, f, 0, 3, 0)
        self.assertRaises(ValueError, Instrument, (1,), (0,), True)

    def test_discovery(self):
        from .differences import discover
        rows = list(product(range(2), repeat=2))
        answers = (0, 1, 1, 0)
        r = discover(rows, answers, modulus=2, limit=4)
        self.assertEqual(r.weights, (1, 1))
        self.assertEqual(r.instrument.fold([2, 0]).initial_answer(), 1)
        self.assertEqual(discover(rows, answers, modulus=2, limit=3).status, 'unknown')
        full = discover(rows, answers, identity=True, modulus=2, limit=4)
        self.assertEqual(full.status, "exhausted")
        for a, b in product(range(2), repeat=2):
            keys = [(a*x+b*y) % 2 for x, y in rows]
            self.assertTrue(any(keys[i] == keys[j] for i, j in full.excluded))
        self.assertEqual(discover(rows, answers, modulus=4, identity=True,
                                  limit=16).instrument.labels, (0, 2, 1, 3))
        with self.assertRaises(ValueError):
            discover([[True]], [0], modulus=2, limit=0)
