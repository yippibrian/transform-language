"""Matched information displays and an explicit coefficient-aware benchmark."""
import json
from pathlib import Path

from . import reference as ref
from .experiment import apply, discover
from .kernel import A, Q


def formula(raw):
    s, u, v, w = raw
    return s*s + 3*v*v - 2*u*u - 6*w*w, 2*s*v - 4*u*w


def compare():
    # Each line starts with an expression and its a-conjugate.
    for label, raw in (("source", (0, 1, 1, 0)), ("transfer", (0, 4, -3, 0)),
                       ("exception", (2, 1, 1, 1))):
        p = ref.poly(raw)
        other = ref.conjugate(p, 0)
        x = Q(raw)
        print(label, ref.symbolic(p), "and", ref.symbolic(other))
        for polynomial, obj in ((p, x), (other, x.flip(A))):
            print("  table", [(ref.NAMES[k], str(v)) for k, v in polynomial.items()])
            print("  grid ", obj.grid())
            print("  1,a,c,ac", list(map(str, obj.in_ac())))
        print("  sum", ref.symbolic({k: p[k]+other[k] for k in p}))
        print("  product", ref.symbolic(ref.relative(p)))
    print("case | support shortcut | coefficient shortcut | relative (1,b)")
    rule = discover("conventional")
    for name, raw in json.loads(Path(__file__).with_name("targets.json").read_text()).items():
        s, t = formula(raw)
        print(name, apply(rule, raw), t == 0, (s, t), sep=" | ")


if __name__ == "__main__":
    compare()
