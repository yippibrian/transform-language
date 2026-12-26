from dataclasses import FrozenInstanceError
from math import gcd
import unittest
from .words import (
    Letter,
    encode,
    decode,
    context,
    evaluate,
    ROLES,
    transfer,
    graph,
    shape,
    tensor,
    after,
    sym,
    rescale,
)


class Contexts(unittest.TestCase):
    def test_identity(self):
        wheel = encode((2, 1, 0, 5, 2, 1))
        letter = Letter(("atom", 1), 5)
        self.assertEqual(
            [evaluate(context(wheel, r), letter) for r in ROLES], [5, 1, 2165417]
        )
        with self.assertRaises(FrozenInstanceError):
            letter.value = 7
        p = Letter(("point", 1, wheel), 5)
        self.assertNotEqual(letter, p)
        self.assertEqual(transfer(p, 2165417).value, 25)
        self.assertIsNone(transfer(Letter(("point", 1, 2165417), 26), wheel))
        for bad in [
            lambda: transfer(letter, wheel),
            lambda: evaluate(context(wheel, "step"), p),
            lambda: context(wheel, "oops"),
            lambda: decode(wheel + 2**60),
            lambda: encode((-1, 2, 0, 1, 1, 1)),
            lambda: evaluate(context(2165417, "expand"), letter),
            lambda: Letter(("atom", True), 5),
            lambda: after(wheel, 2165417),
        ]:
            with self.assertRaises(ValueError):
                bad()

    def test_angles(self):
        for n in range(2, 65):
            for m in range(2, 65):
                self.assertEqual(
                    sum(rescale(j, n, m) is not None for j in range(n)), gcd(n, m)
                )

    def test_product(self):
        a = encode((0, 1, 0, 1, 1, 1))
        b = encode((1, 0, 0, 1, 1, 1))
        t = tensor(a, b)
        self.assertEqual(t, 2233926189602)
        points, edges = graph(t)
        self.assertEqual((len(points), len(edges)), (6, 12))
        self.assertEqual(tensor(t, a), tensor(a, tensor(b, a)))
        with self.assertRaises(ValueError):
            tensor(t, t)

    def test_actions(self):
        for a in range(12):
            for b in range(12):
                u = encode((2, 1, 0, a, b, 1))
                v = encode((2, 1, 0, b, a, 1))
                c = decode(after(u, v))[0]
                for x in range(12):
                    self.assertEqual((c[3] * x + c[4]) % 12, (b * (a * x + b) + a) % 12)
                self.assertEqual(
                    sym(u)[0], sum((a * k - k) % 12 == 0 for k in range(12))
                )
