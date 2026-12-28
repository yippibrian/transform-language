import unittest
from .first_word import encode, phase, combine, word, read, join


class FirstWord(unittest.TestCase):
    def test_composition(self):
        states = [word([1]*i) for i in range(30)]
        self.assertEqual({phase(encode(w)) for w in states}, set(range(30)))
        for a in states:
            for b in states:
                c = combine(encode(a), encode(b))
                self.assertEqual(c, encode(join(a, b)))
                self.assertEqual(phase(c), read(word([1]*(a[2]+b[2])))[-1])

    def test_lost(self):
        a, b, c = [word([1]*i) for i in (0, 6, 30)]
        self.assertEqual(read(a)[:4], read(b)[:4])
        self.assertNotEqual(phase(encode(a)), phase(encode(b)))
        self.assertEqual(encode(a), encode(c))
        self.assertNotEqual(read(a)[4], read(c)[4])

    def test_track_and_history(self):
        a, b = word([]), word([0])
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(read(a)[1], read(b)[1])
        self.assertEqual(word([1]*6 + [-1]*6), word([-1]*6 + [1]*6))

    def test_selective_repair(self):
        # Independent occurrence labels serve as the reference history.
        from itertools import permutations
        values = (1, 2, 3, 2)
        displays = {}
        for order in permutations(range(4)):
            visible = tuple(values[i] for i in order)
            targets = [j for j,x in enumerate(visible) if x == 2]
            bit = order.index(1) == targets[1]
            actual = list(visible)
            actual[targets[bit]] = 5
            reference = tuple(5 if i == 1 else values[i] for i in order)
            self.assertEqual(tuple(actual), reference)
            displays.setdefault(visible, set()).add(reference)
        self.assertEqual(len(displays), 12)
        self.assertEqual({len(v) for v in displays.values()}, {2})
