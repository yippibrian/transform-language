"""Finite square-class atlas. Input primes are restricted to primes below 10,000."""
from math import prod, isqrt
from itertools import product
from collections import Counter

AXES = (-1, 2, 3, 5, 7, 11, 13)
PRIMES = tuple(p for p in range(2, 10000)
               if all(p % j for j in range(2, isqrt(p)+1)))


def representative(mask):
    if type(mask) is not int or not 0 <= mask < 128:
        raise ValueError("outside atlas")
    return prod(d for i, d in enumerate(AXES) if mask & (1 << i))


CLASSES = frozenset(map(representative, range(128)))


def scaled_product(x, y):
    # sqrt(x) sqrt(y) up to sign. Return positive scale and square class.
    representative(x)
    representative(y)
    return abs(representative(x & y)), x ^ y


def discriminant(d):
    if type(d) is not int or d not in CLASSES:
        raise ValueError("expected atlas representative")
    return d if d % 4 == 1 else 4*d


def character(d, p):
    if type(p) is not int or p not in PRIMES:
        raise ValueError("prime outside study")
    D = discriminant(d)
    if p == 2:
        return 0 if D % 2 == 0 else (1 if D % 8 == 1 else -1)
    r = pow(D, (p-1)//2, p)
    return -1 if r == p-1 else r


def compose(fingerprint, mask):
    if not 0 <= mask < 1 << len(fingerprint):
        raise ValueError("missing axis")
    return prod(v for j, v in enumerate(fingerprint) if mask & 1 << j)


def from_signature(p, mask):
    if p == 2:
        raise ValueError("evaluate the field discriminant directly at 2")
    return compose(tuple(character(d, p) for d in AXES), mask)


def audit():
    # Independent class enumeration by tuples, with first generator varying fastest.
    classes = [prod(t) for t in product(*[(1, d) for d in reversed(AXES)])]
    if len(set(classes)) != 128 or classes != list(map(representative, range(128))):
        raise ArithmeticError("class enumeration")
    groups = Counter()
    extended = Counter()
    rows = []
    errors = []
    for p in PRIMES:
        fp = tuple(character(d, p) for d in AXES)
        if p == 2:
            # Direct root counts of integral basis polynomials, including at 2.
            def direct(d):
                if d == 1:
                    return 1
                return sum((x*x-x+(1-d)//4 if d % 4 == 1 else x*x-d) % 2 == 0
                           for x in range(2))-1
            if any(character(d, p) != direct(d) for d in classes):
                raise ArithmeticError("dyadic mismatch")
            continue
        squares = {j*j % p for j in range(1, (p+1)//2)}
        actual = [0 if d % p == 0 else (1 if d % p in squares else -1)
                  for d in classes]
        if any(compose(fp, i) != r for i, r in enumerate(actual)):
            raise ArithmeticError(("odd residue mismatch", p))
        if p > 11:
            if any(compose(fp[:6], m) != actual[m] for m in range(64)):
                raise ArithmeticError(("old atlas", p))
            groups[fp[:6]] += 1
            rows.append((p, *fp))
        if p > 13:
            extended[fp] += 1
        if p in AXES[2:]:
            n = 128 if p == 13 else 64
            misses = sum(actual[i]*actual[j] != actual[i ^ j]
                         for i in range(n) for j in range(n))
            errors.append((p, n*n, misses))
    return rows, groups, extended, errors


if __name__ == "__main__":
    import csv
    import sys
    rows, groups, extended, errors = audit()
    print("six", len(rows), len(groups), min(groups.values()), max(groups.values()))
    print("seven above 13", sum(extended.values()), len(extended))
    print("ordered pair failures", errors)
    print("witness", [r for r in rows if r[0] in (113, 137)])
    if len(sys.argv) == 2:
        with open(sys.argv[1], "x", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(("prime", *AXES))
            writer.writerows(rows)
