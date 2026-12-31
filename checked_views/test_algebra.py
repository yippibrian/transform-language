from fractions import Fraction
from itertools import product
import unittest
from quadratic.kernel import Q
from .algebra import Tower


class Algebra(unittest.TestCase):
    def test_kernel(self):
        r,a = Tower().radical("a",2)
        r,b = r.radical("b",3)
        for i,j in product(range(4),repeat=2):
            x,y = r.basis(i),r.basis(j)
            self.assertEqual(r.mul(x,y).coefficients,(Q(x.coefficients)*Q(y.coefficients)).v)
        x = r.add(r.mul(a,b),Fraction(1,3))
        y = r.add(a,b)
        self.assertEqual(r.mul(x,y).coefficients,(Q(x.coefficients)*Q(y.coefficients)).v)
        same,s = r.radical("six",6)
        self.assertIs(same,r)
        self.assertEqual(s,r.mul(a,b))
        self.assertEqual(r.radical("twelve",12)[1],r.mul(2,b))
        self.assertEqual(r.radical("square",9)[1],r.lift(3))
        self.assertEqual(r.radical("five",5)[0].rank,8)

    def test_dependencies(self):
        r,a = Tower().radical("eight",8)
        self.assertEqual(r.radical("two",2)[1],r.mul(Fraction(1,2),a))
        r,i = Tower().extend("i",-1)
        with self.assertRaises(ValueError):
            r.mul(i,a)
        with self.assertRaises(ValueError):
            r.radical("other",2)
        with self.assertRaises(ValueError):
            r.extend("i",1)
        with self.assertRaises(ValueError):
            r.lift(0.5)
        with self.assertRaises(ValueError):
            r.power(i,-1)

    def test_tower(self):
        r,i = Tower().extend("i",-1)
        x = i
        for j in range(1,4):
            old = x
            r,x = r.extend("root"+str(j),old)
            self.assertEqual(r.mul(x,x),r.lift(old))
            self.assertEqual(r.power(x,2**j),r.lift(i))
            self.assertEqual(r.power(x,r.rank),r.lift(-1))
            self.assertEqual(r.power(x,2*r.rank),r.lift(1))

    def test_deformation(self):
        r,e = Tower().extend("eps",0)
        self.assertNotEqual(e,r.lift(0))
        self.assertEqual(r.mul(e,e),r.lift(0))
