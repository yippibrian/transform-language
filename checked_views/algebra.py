"""Small exact commuting towers. Each new axis satisfies t² = c + b t."""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
from .model import Axis


@dataclass(frozen=True)
class Element:
    rules: tuple
    coefficients: tuple


def _add(x,y):
    return tuple(a+b for a,b in zip(x,y,strict=True))


def _mul(rules,x,y):
    if not rules:
        return (x[0]*y[0],)
    if not any(x) or not any(y):
        return (0,)*len(x)
    _,c,b = rules[-1]
    base = rules[:-1]
    h = len(x)//2
    u,v = x[:h],x[h:]
    s,t = y[:h],y[h:]
    high = _mul(base,v,t)
    low = _add(_mul(base,u,s),_mul(base,high,c))
    cross = _add(_mul(base,v,s),_mul(base,u,t))
    return low + _add(cross,_mul(base,high,b))


@dataclass(frozen=True)
class Tower:
    rules: tuple = ()

    @property
    def rank(self):
        return 1 << len(self.rules)

    def lift(self,value):
        if type(value) in (int,Fraction):
            value = Element((),(value,))
        if (not isinstance(value,Element) or self.rules[:len(value.rules)]!=value.rules
                or len(value.coefficients)!=1<<len(value.rules)
                or any(type(a) not in (int,Fraction) for a in value.coefficients)):
            raise ValueError("expected an exact scalar or an element of this tower or a prefix")
        return Element(self.rules,value.coefficients+(0,)*(self.rank-len(value.coefficients)))

    def extend(self,name,c,b=0):
        if not isinstance(name,str) or not name or any(a.name==name for a,_,_ in self.rules):
            raise ValueError("new generator identity required")
        rule = (Axis(name,"quadratic generator"),self.lift(c).coefficients,
                self.lift(b).coefficients)
        larger = Tower(self.rules+(rule,))
        return larger,larger.basis(self.rank)

    def basis(self,i):
        if type(i)!=int or not 0<=i<self.rank:
            raise ValueError("basis index out of bounds")
        return Element(self.rules,(0,)*i+(1,)+(0,)*(self.rank-i-1))

    def add(self,x,y):
        return Element(self.rules,_add(self.lift(x).coefficients,self.lift(y).coefficients))

    def mul(self,x,y):
        return Element(self.rules,_mul(self.rules,self.lift(x).coefficients,
                                       self.lift(y).coefficients))

    def power(self,x,n):
        if type(n)!=int or n<0:
            raise ValueError("nonnegative exponent required")
        out,x = self.lift(1),self.lift(x)
        while n:
            if n&1:
                out = self.mul(out,x)
            n //= 2
            if n:
                x = self.mul(x,x)
        return out

    def root(self,name,d,*,witness=None):
        """Reuse an explicitly witnessed square root or adjoin a formal one."""
        if witness is None:
            return self.extend(name,d)
        value = self.lift(witness)
        if self.mul(value,value) != self.lift(d):
            raise ValueError("invalid square-root witness")
        return self,value

    def radical(self,name,d):
        """Positive integer square roots only. Return existing product when dependent."""
        if type(d)!=int or d<=0:
            raise ValueError("positive integer required")
        if not name or not isinstance(name,str) or any(a.name==name for a,_,_ in self.rules):
            raise ValueError("fresh label required")
        weights = [1]
        for _,c,b in self.rules:
            if any(b) or any(c[1:]) or type(c[0])!=int or c[0]<=0:
                raise ValueError("requires a tower of positive integer radicals")
            weights += [w*c[0] for w in weights]
        for i,w in enumerate(weights):
            root = isqrt(d*w)
            if root*root==d*w:
                return self,self.mul(Fraction(root,w),self.basis(i))
        return self.extend(name,d)


def remod(tower, value, modulus):
    """Reduce coefficients and defining rules together in the quotient ring."""
    if type(modulus) is not int or modulus < 2:
        raise ValueError("expected modulus >= 2")

    def reduce(row):
        return tuple((x.numerator * pow(x.denominator, -1, modulus)) % modulus
                     for x in row)

    rules = tuple((axis, reduce(c), reduce(b)) for axis,c,b in tower.rules)
    return Modular(modulus, rules, reduce(tower.lift(value).coefficients))


@dataclass(frozen=True)
class Modular:
    modulus: int
    rules: tuple
    coefficients: tuple

    def combine(self, other, multiply):
        if not isinstance(other, Modular) or (self.modulus, self.rules) != (
                other.modulus, other.rules):
            raise ValueError("incompatible quotient")
        x, y = self.coefficients, other.coefficients
        row = _mul(self.rules, x, y) if multiply else _add(x, y)
        return Modular(self.modulus, self.rules, tuple(a % self.modulus for a in row))

    def __add__(self, other):
        return self.combine(other, False)

    def __mul__(self, other):
        return self.combine(other, True)
