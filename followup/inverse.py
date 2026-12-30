"""Tiny ambiguity controls, separate from field identification."""
def orbit(k, p):
    x = 1
    result = []
    while x not in result:
        result.append(x)
        x = (x*k) % p
    return tuple(result)


def candidates(actual, moduli):
    return [k for k in (2, 3)
            if all(len(orbit(k,p)) == len(orbit(actual,p)) for p in moduli)]


if __name__ == "__main__":
    for actual in (2, 3, 7):
        for primes in ((5,), (5, 11), (5, 11, 13), (5, 11, 13, 17)):
            print(actual, primes, candidates(actual, primes))
