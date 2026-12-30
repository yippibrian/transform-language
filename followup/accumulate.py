"""Bounded rational experiments in at most three independent directions."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import json
from quadratic.experiment import discover, apply
from quadratic.kernel import Q

# Immutable identity -> defining square. No user-provided substitutions.
SQUARE = {"a": 2, "b": 3, "h": 5, "j": -1}
DEFAULT = ("a", "b")


def rational_product(coeffs):
    s, u, v, w = coeffs
    return s * v == 2 * u * w


def check(axes, flip, x):
    if not (1 <= len(axes) <= 3 and len(set(axes)) == len(axes)
            and set(axes) <= SQUARE.keys() and flip in axes
            and len(x) == 1 << len(axes)
            and all(type(v) in (int, Fraction) for v in x)):
        raise ValueError("bad axes, flip or coefficients")


def relative(axes, flip, x):
    """U²-dV² in the remaining axes, zero coordinates retained."""
    check(axes, flip, x)
    bit = 1 << axes.index(flip)
    out = [0]*len(x)
    for i, u in enumerate(x):
        for j, v in enumerate(x):
            if (i ^ j) & bit or not u or not v:
                continue
            scale = prod(SQUARE[name] for k, name in enumerate(axes)
                         if (i & j) & (1 << k))
            out[i ^ j] += (-1 if i & bit else 1)*scale*u*v
    return tuple(out)


def direct(axes, flip, x):
    """Independent exponent-vector expansion of x times its conjugate."""
    check(axes, flip, x)
    basis = [e[::-1] for e in product((0, 1), repeat=len(axes))]
    out = dict.fromkeys(basis, 0)
    for i, s in zip(basis, x):
        for j, t in zip(basis, x):
            coeff = -s*t if j[axes.index(flip)] else s*t
            powers = [a+b for a, b in zip(i, j)]
            for k, name in enumerate(axes):
                if powers[k] == 2:
                    powers[k] = 0
                    coeff *= SQUARE[name]
            out[tuple(powers)] += coeff
    return tuple(out.values())


def classify(axes, flip, x):
    check(axes, flip, x)
    if axes == DEFAULT and flip == "a":
        if apply(OLD, x):
            return "support", True
        return "weighted", rational_product(x)
    return "compose", not any(relative(axes, flip, x)[1:])


OLD = json.loads((Path(__file__).parents[1]/"quadratic"/"rule.json").read_text())
EXAMPLES = {
    "balanced": (DEFAULT, "a", (4, 1, 1, 2)),
    "axis-b": (DEFAULT, "b", (1, 1, 1, 1)),
    "square-five": (("h", "b"), "h", (4, 1, 1, 2)),
    "decoded": (DEFAULT, "a", Q.from_ac((4, 1, 2, Fraction(1, 2))).v),
    "sparse": (DEFAULT, "a", (0, 1, 2, 0)),
}


def audit():
    if OLD != discover("conventional"):
        raise ValueError("parent mismatch")
    counts = [0, 0, 0]
    for x in product(range(-2, 3), repeat=4):
        before = apply(OLD, x)
        result = direct(DEFAULT, "a", x)
        valid = not any(result[1:])
        if (valid != rational_product(x) or (before and not valid)
                or result != relative(DEFAULT, "a", x)):
            raise ArithmeticError(x)
        counts[0] += before
        counts[1] += valid
        counts[2] += valid and not before
    return counts


if __name__ == "__main__":
    print("old, refined, added", audit())
    for label, case in EXAMPLES.items():
        print(label, *classify(*case), *relative(*case))
