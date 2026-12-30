import hashlib
import json
import tempfile
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from unittest.mock import patch

from . import kernel, reference as ref
from .kernel import A, B, Q
from .experiment import discover, apply, encode, load, run

HERE = Path(__file__).parent
UNIT = [tuple(int(i == j) for i in range(4)) for j in range(4)]
one, a, b, ab = map(Q, UNIT)
zero = Q((0,)*4)


class Arithmetic(unittest.TestCase):
    def pairs(self):
        for x, y in product(UNIT, repeat=2):
            expected = ref.expand(ref.poly(x), ref.poly(y))
            self.assertEqual((Q(x)*Q(y)).v, tuple(expected.values()))

    def test_pairs(self):
        self.pairs()
        self.assertEqual(b*a, ab)
        self.assertEqual(ab*ab, Q((6, 0, 0, 0)))

    def test_mutations(self):
        original = kernel.product
        for bad in (lambda i, j: (i ^ j, 1),
                    lambda i, j: (1+2, -1) if (i, j) == (2, 1) else original(i, j)):
            with patch.object(kernel, "product", bad):
                with self.assertRaises(AssertionError):
                    self.pairs()

    def test_box(self):
        rule = discover("transform")
        for raw in product((-1, 0, 1), repeat=4):
            x, p = Q(raw), ref.poly(raw)
            self.assertEqual(Q.from_ac(x.in_ac()), x)
            self.assertEqual(x.norm(), ref.staged_norm(p))
            self.assertEqual((x.norm(), 0, 0, 0), tuple(ref.norm(p).values()))
            for index, axis in enumerate((A, B)):
                y = x.flip(axis)
                self.assertEqual(y.v, tuple(ref.conjugate(p, index).values()))
                self.assertEqual(y.flip(axis), x)
                self.assertEqual(y.norm(), x.norm())
                self.assertEqual(x.relative(axis).flip(axis), x.relative(axis))
                self.assertEqual((x*(a+b)).flip(axis), y*(a+b).flip(axis))
            if apply(rule, raw):
                self.assertFalse(any(x.relative(A).v[1:]))

    def test_fractional(self):
        v = (F(2, 5), -1, F(1, 3), -2)
        x = Q(v)
        self.assertEqual(x.in_ac(), (F(2, 5), -1, -2, F(1, 6)))
        self.assertEqual((x*(a+b)*x).v, tuple(ref.expand(
            ref.poly(v), ref.poly((0, 1, 1, 0)), ref.poly(v)).values()))

    def test_views(self):
        x = a+b
        self.assertEqual(x*x, Q((5, 0, 0, 2)))
        self.assertEqual(x+x.flip(A), b+b)
        self.assertEqual(x.relative(A), one)
        self.assertEqual(x.grid(A), [list(row) for row in zip(*x.grid(B))])
        self.assertEqual(x.grid(B)[1][0], ("b", "1"))
        self.assertEqual((a*ab).v, (b+b).v)
        self.assertEqual(a.v[0], zero.v[0])
        self.assertNotEqual((a*a).v[0], (zero*a).v[0])

    def test_invalid(self):
        for raw in [(1, 2), (0.1, 0, 0, 0), (True, 0, 0, 0)]:
            with self.assertRaises(ValueError):
                Q(raw)
        with self.assertRaises(ValueError):
            one.flip("a")
        with self.assertRaises(ValueError):
            one.grid("unknown")


class Reuse(unittest.TestCase):
    def test_pin_and_scope(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"artifact"
            data = encode(dict(discover("transform"), axis=B))
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "changed"):
                load(path, "-")
            with self.assertRaisesRegex(ValueError, "incompatible"):
                load(path, hashlib.sha256(data).hexdigest())

    def test_transfer(self):
        results = run()
        targets = json.loads((HERE/"targets.json").read_text())
        self.assertEqual(results["transform"], results["conventional"])
        for arm, rows in results.items():
            self.assertEqual([r[0] for r in rows], list(targets))
            for name, route, answer in rows:
                p = ref.poly(targets[name])
                self.assertEqual(tuple(ref.norm(p).values()), (F(answer), 0, 0, 0))
                scalar = not any(list(ref.relative(p).values())[1:])
                expected = scalar and name != "hidden-cancellation" and arm != "fresh"
                self.assertEqual(route == "reuse", expected)
        self.assertEqual(ref.relative(ref.poly(targets["hidden-cancellation"])),
                         ref.poly((-1, 0, 0, 0)))

    def test_comparison(self):
        from .views import formula
        targets = json.loads((HERE/"targets.json").read_text())
        for raw in list(targets.values()) + list(product((-1, 0, 1), repeat=4)):
            s, t = formula(raw)
            x, p = Q(raw), ref.poly(raw)
            self.assertEqual(x.relative(A).v, (s, 0, t, 0))
            self.assertEqual(tuple(ref.relative(p).values()), (s, 0, t, 0))
            y = ref.conjugate(p, 0)
            self.assertEqual((x+x.flip(A)).v, tuple(p[k]+y[k] for k in p))
            self.assertEqual(x.norm(), s*s-3*t*t)
