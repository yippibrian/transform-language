"""One fixed rational algebra. Coordinate i has a parity i&1 and b parity i>>1."""
from dataclasses import dataclass
from fractions import Fraction as F

A, B = "quad.v1/a", "quad.v1/b"
IDS = (A, B)
LABELS = ("1", "a", "b", "ab")


def product(i, j):
    """Commuting product only. The view does not call this function."""
    shared = i & j
    return i ^ j, (2 if shared & 1 else 1) * (3 if shared & 2 else 1)


@dataclass(frozen=True)
class Q:
    v: tuple

    def __post_init__(self):
        data = tuple(self.v)
        if len(data) != 4 or any(type(x) not in (int, F) for x in data):
            raise ValueError("four exact rational coefficients required")
        object.__setattr__(self, "v", tuple(map(F, data)))

    def __add__(self, other):
        return Q(x+y for x, y in zip(self.v, other.v))

    def __mul__(self, other):
        out = [0]*4
        for i, x in enumerate(self.v):
            for j, y in enumerate(other.v):
                k, scale = product(i, j)
                out[k] += x*y*scale
        return Q(out)

    def flip(self, axis):
        bit = 1 << IDS.index(axis)
        return Q(-x if i & bit else x for i, x in enumerate(self.v))

    def relative(self, axis):
        return self * self.flip(axis)

    def norm(self):
        result = self.relative(A).relative(B)
        if any(result.v[1:]):
            raise ArithmeticError("non-scalar full norm")
        return result.v[0]

    def grid(self, rows=B):
        """Rows and columns run from even to odd. Return labelled cells."""
        indices = ((0, 1), (2, 3)) if IDS.index(rows) else ((0, 2), (1, 3))
        return [[(LABELS[i], str(self.v[i])) for i in row] for row in indices]

    def in_ac(self):
        # c=ab, ac=2b. These are coordinates, not a Q in the old basis.
        s, x, y, z = self.v
        return s, x, z, y/2

    @classmethod
    def from_ac(cls, coords):
        s, x, z, w = cls(coords).v
        return cls((s, x, 2*w, z))
