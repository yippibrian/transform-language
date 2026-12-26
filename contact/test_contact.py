import unittest
from fractions import Fraction
from . import rolling, hinge
from .rolling import word, read, join


class Contact(unittest.TestCase):
    def test_mark(self):
        for d, spin in [(1, -6), (-1, -18)]:
            self.assertEqual(read(word([d] * 6)), ((0, 0), 0, 0, 0, spin, 6))
            self.assertEqual(read(word([d] * 30))[-1], 0)

    def test_order(self):
        a, b = word([1]), word([-1])
        self.assertNotEqual(join(a, b), join(b, a))

    def test_all_small_routes(self):
        rolling.run()

    def test_fold(self):
        self.assertEqual(
            rolling.hinge(Fraction(3, 5), Fraction(4, 5)),
            (Fraction(1, 2), Fraction(3, 10), Fraction(2, 5)),
        )
        hinge.run()
