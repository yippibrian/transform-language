import csv
import unittest
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path

from . import atlas as t
from . import accumulate as a


class Accumulation(unittest.TestCase):
    def test_box(self):
        self.assertEqual(a.audit(), [81, 113, 32])
        self.assertEqual(a.relative(a.DEFAULT, "a", (2, 1, 1, 1)), (-1, 0, 0, 0))

    def test_axes(self):
        for axes in [("j",), ("b", "a"), ("a", "b", "h"), ("j", "h", "a")]:
            # All Boolean supports plus signed and fractional samples.
            n = 2**len(axes)
            for flip in axes:
                for x in [*product((0, 1), repeat=n),
                          tuple(Fraction((-1)**k, k+1) for k in range(n))]:
                    y = a.direct(axes, flip, x)
                    self.assertEqual(a.relative(axes, flip, x), y)
                    self.assertEqual(a.classify(axes, flip, x)[1], not any(y[1:]))
        # U=b+h, V=0. The bh coefficient survives even with no b or h term.
        self.assertEqual(a.relative(("a","b","h"), "a", (0,0,1,0,1,0,0,0)),
                         (8,0,0,0,0,0,2,0))

    def test_cases(self):
        gold = {"balanced": (-7,0,0,0), "axis-b": (-6,-4,0,0),
                "square-five": (-46,0,-12,0), "decoded": (-7,0,0,0),
                "sparse": (10,0,0,0)}
        self.assertEqual(set(a.EXAMPLES), set(gold))
        for name, result in gold.items():
            case = a.EXAMPLES[name]
            self.assertEqual(a.direct(*case), result)
            self.assertEqual(a.relative(*case), result)
            self.assertEqual(a.classify(*case)[1], not any(result[1:]))
        for bad in [(("a","a"),"a",(1,2,3,4)), (("a",),"b",(0,1)),
                    (("a",),"a",(1.0,2)), (("z",),"z",(1,0))]:
            with self.assertRaises(ValueError):
                a.classify(*bad)


class Atlas(unittest.TestCase):
    def test_replay(self):
        rows, groups, more, errors = t.audit()
        self.assertEqual((len(rows), len(groups), len(more)), (1224,64,128))
        self.assertEqual(errors, [(p,4096,1024) for p in (3,5,7,11)]+[(13,16384,4096)])
        with Path(__file__).with_name("primes.csv").open() as f:
            header, *rest = csv.reader(f)
            self.assertEqual(header, ["prime", *map(str,t.AXES)])
            self.assertEqual(rows, [tuple(map(int,r)) for r in rest])
        u, v = [r[1:] for r in rows if r[0] in (113,137)]
        self.assertEqual(u[:-1], v[:-1])
        self.assertEqual((u[-1],v[-1]), (1,-1))

    def test_scaling(self):
        for i,j in product(range(128), repeat=2):
            s,k = t.scaled_product(i,j)
            x,y = t.representative(i), t.representative(j)
            self.assertEqual(s, gcd(x,y))
            self.assertEqual(s*s*t.representative(k), x*y)
        self.assertEqual(t.scaled_product(6, 12), (3,10))
        self.assertEqual(t.representative(0), 1)
        with self.assertRaises(ValueError):
            t.compose((1,)*6, 64)

    def test_exception(self):
        self.assertEqual(t.discriminant(5), 5)
        self.assertEqual(t.character(5,2), -1)
        self.assertEqual(t.character(-1,2)*t.character(3,2), 0)
        self.assertEqual(t.character(-3,2), -1)
        for p in (3,5,7,11):
            self.assertEqual(t.character(p,p), 0)
            self.assertEqual(t.character(1,p), 1)
        with self.assertRaises(ValueError):
            t.character(1, 9)

    def test_projection(self):
        for p in (3,5,7,11):
            # Identical observed pair (0,0) requires two distinct output signs.
            k = next(i for i in range(64) if t.character(t.representative(i),p)==-1)
            i = 1 << t.AXES.index(p)
            self.assertEqual(t.character(t.representative(i ^ k),p), 0)
            self.assertEqual(t.character(t.representative(i ^ i),p), 1)
            self.assertEqual(t.character(t.representative(i ^ (i ^ k)),p), -1)
        for p in (13,113,137):
            fp = tuple(t.character(d,p) for d in t.AXES)
            for m in range(64):
                self.assertEqual(t.compose(fp[:6],m),t.compose(fp,m))

    def test_inverse_controls(self):
        from .inverse import candidates
        self.assertEqual(candidates(2, (5,)), [2, 3])
        self.assertEqual(candidates(7, (5,11,13)), [2])
        self.assertEqual(candidates(7, (5,11,13,17)), [])

    def test_domain(self):
        with self.assertRaises(ValueError):
            t.character(12, 5)
        with self.assertRaises(ValueError):
            t.from_signature(2, 5)
        self.assertEqual(t.from_signature(13, 64), 0)
