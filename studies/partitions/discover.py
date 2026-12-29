"""Finite, four-terminal reproduction only. Python 3.10+."""
import json
from itertools import product
from pathlib import Path


def close(rows):
    rows = list(rows)
    for k in range(len(rows)):
        for i in range(len(rows)):
            if rows[i] >> k & 1:
                rows[i] |= rows[k]
    return tuple(rows)


def states(undirected):
    return [r for r in product(range(16), repeat=4)
            if all(r[i] >> i & 1 for i in range(4))
            and close(r) == r
            and (not undirected or all((r[i] >> j ^ r[j] >> i) & 1 == 0
                                        for i in range(4) for j in range(i)))]


def join(a, b):
    r = close([a[0], a[1], a[2] | b[0] << 2, a[3] | b[1] << 2, b[2] << 2, b[3] << 2])
    return tuple((r[i] & 3) | ((r[i] >> 2) & 12) for i in (0, 1, 4, 5))


def reverse(a):
    return tuple(((n & 3) << 2) | n >> 2 for n in a[2:] + a[:2])


def rank(values):
    ids = {}
    return [ids.setdefault(x, len(ids)) for x in values]


def study(undirected):
    s = states(undirected)
    idx = {r: i for i, r in enumerate(s)}
    tables = {'J': [[idx[join(a, b)] for b in s] for a in s],
              'O': [[idx[close(x | y for x, y in zip(a, b))] for b in s] for a in s],
              'R': [idx[reverse(a)] for a in s]}
    results = {}
    for ops in ('J', 'O', 'JR', 'JO', 'JOR'):
        # A column is one elementary translation applied to every possible hole.
        columns = []
        for op in ops:
            t = tables[op]
            if op == 'R':
                columns.append((['R'], t))
            else:
                columns.extend(([op, 'left', i], row) for i, row in enumerate(t))
                columns.extend(([op, 'right', i], col) for i, col in enumerate(zip(*t)))
        probes = [([], [bool(r[0] & 4 and r[1] & 8) for r in s])]
        labels = rank(probes[0][1])
        start = 0
        while start < len(probes):
            path, outcome = probes[start]
            start += 1
            for step, col in columns:
                bits = [outcome[i] for i in col]
                refined = rank(zip(labels, bits))
                if refined != labels:
                    probes.append(([step]+path, bits))
                    labels = refined
        reps = [labels.index(i) for i in range(max(labels)+1)]
        laws = {op: ([labels[tables[op][a]] for a in reps] if op == 'R' else
                     [[labels[tables[op][a][b]] for b in reps] for a in reps]) for op in ops}
        results[ops] = dict(classes=labels, tests=[p for p, _ in probes], laws=laws)
        print(len(s), ops, len(reps), len(probes), max(len(p) for p, _ in probes))
    return dict(states=s, results=results)


if __name__ == '__main__':
    out = {k: study(k == 'U') for k in 'UD'}
    Path('certificate.json').write_text(json.dumps(out, separators=(',', ':'))+'\n')
