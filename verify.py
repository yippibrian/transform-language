"""Exhaustive finite check. No dependence on assertion compilation."""
from itertools import product
from panels import WORDS, MODES, CROSS, direct, combine
from reference import expand


def verify(op=combine):
    if len(WORDS) != 15 or len(set(WORDS)) != 15:
        raise RuntimeError("alphabet")
    graphs = [[(i, j) for i in range(4) for j in range(i) if w[i] == w[j]] for w in WORDS]
    counts = []
    cases = triples = 0
    for m in MODES:
        crossing = 0
        for i, j in product(range(15), repeat=2):
            out = op(i, j, m)
            if out != direct(i, j, m) or WORDS[out] != expand([graphs[i], graphs[j]], [m]):
                raise RuntimeError((m, i, j))
            crossing += CROSS not in (i, j) and out == CROSS
            cases += 1
        counts.append(crossing)
    for i, j, k in product(range(15), repeat=3):
        a = op(op(i, j, "join"), k, "join")
        b = op(i, op(j, k, "join"), "join")
        if a != b or WORDS[a] != expand([graphs[i], graphs[j], graphs[k]], ["join"]*2):
            raise RuntimeError((i, j, k))
        triples += 1
    if (cases, triples, counts) != (675, 3375, [0, 1, 2]):
        raise RuntimeError((cases, triples, counts))
    return cases, triples, counts


if __name__ == "__main__":
    print("pairs, triples, planar escapes", verify())
