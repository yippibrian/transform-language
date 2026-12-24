"""Exploratory paired replay. Times in microseconds. No performance thresholds."""
import json
import platform
import sqlite3
import sys
from collections import Counter
from functools import cache
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from bitrows import closure
from machine import create, query, edit, audit
from panels import direct, combine, MODES
from reference import expand


def timed(fn, *args, **kwargs):
    start = perf_counter_ns()
    value = fn(*args, **kwargs)
    return value, (perf_counter_ns()-start)/1000


def table_build():
    return [bytes(direct(a, b, m) if max(a, b) < 15 else 255
                  for a in range(16) for b in range(16)) for m in MODES]


def run(n=256, cycles=25):
    if n < 2 or n & (n-1) or cycles < 1:
        raise ValueError("power of two >= 2, positive cycles")
    straight = [(0, 2), (1, 3)]
    bent = [(0, 4), (4, 2), (1, 3)]
    changes = [(c*37 % n, e) for c in range(cycles)
               for e in (bent, [(1, 3)], [], straight)]
    leaves, seams = [straight]*n, ["join"]*(n-1)
    answers, times = [], []
    for i, e in changes:
        leaves[i] = e
        word, cost = timed(expand, leaves, seams)
        answers.append(word)
        times.append(cost)
    print(platform.machine(), platform.python_version(), sqlite3.sqlite_version, n, len(changes))
    print("expanded median", median(times), "raw leaves", n*len(changes))
    print("table generation", timed(table_build)[1],
          "JSON encode median", median(timed(json.dumps, e)[1] for _, e in changes))
    memo = cache(direct)
    for label, op, cutoff in [("hierarchy", direct, False), ("direct", direct, True),
                              ("bits", closure, True), ("memo", memo, True), ("table", combine, True)]:
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"bench.sqlite"
            db = sqlite3.connect(path)
            try:
                _, build = timed(create, db, [straight]*n, seams)
                updates, reads, stats = [], [], Counter()
                for rev, ((i, edges), answer) in enumerate(zip(changes, answers), 1):
                    row, cost = timed(edit, db, i, edges, cutoff=cutoff, op=op)
                    updates.append(cost)
                    row.pop("revision")
                    stats.update(row)
                    got, elapsed = timed(query, db)
                    if got != (rev, answer):
                        raise RuntimeError((label, rev, got, answer))
                    reads.append(elapsed)
                _, scan = timed(audit, db)
                with db:
                    db.execute("UPDATE panel SET code=(code+1)%15 WHERE id=1")
                repaired, recovery = timed(audit, db, True)
                if repaired != [1] or query(db)[1] != answers[-1]:
                    raise RuntimeError("repair failed")
                print(label, "init/update/query/audit/repair",
                      *(round(v, 2) for v in [build, median(updates), median(reads), scan, recovery]),
                      path.stat().st_size, dict(stats))
            finally:
                db.close()
    print(memo.cache_info())
    pairs = [(i, j, "join") for i in range(15) for j in range(15)]*40
    for fn in (direct, closure, memo, combine):
        print("kernel us/call", round(timed(lambda: sum(fn(*p) for p in pairs))[1]/len(pairs), 4))


if __name__ == "__main__":
    run(*(int(x) for x in sys.argv[1:]))
