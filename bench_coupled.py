"""Bounded implementation check. Timings are local observations, not scores."""
import json
import platform
import sys
from statistics import median
from time import perf_counter_ns
from coupled_tree import Run, Tree, Prefix, compile_run, dense_join, direct, expand


def workload():
    runs = [Run(4+i%13, i%3-1, i%2+1) for i in range(128)]
    edits = [(17*i % 128, Run(i%19, (i//5)%3-1, (i//3)%2+1)) for i in range(256)]
    return runs, edits


def run(mode, queries):
    runs, edits = workload()
    starts = [(i%7, i%4, i%3, i%22) for i in range(queries)]
    t = perf_counter_ns()
    if mode == 'prefix':
        cache = [Prefix(runs, state) for state in starts]
    elif mode in ('affine', 'dense'):
        dense = mode == 'dense'
        def leaf(r):
            row = compile_run(r)
            return expand(row) if dense else row
        leaves = list(map(leaf, runs))
        cache = Tree(leaves, dense_join) if dense else Tree(leaves)
    build = perf_counter_ns()-t
    trace, touched = [], 0
    t = perf_counter_ns()
    for i, r in edits:
        if mode == 'direct':
            runs[i] = r
            trace.extend(direct(runs, s) for s in starts)
            touched += len(runs)*queries
        elif mode == 'prefix':
            for obj in cache:
                touched += obj.replace(i, r)
                trace.append(obj.states[-1])
        else:
            touched += cache.replace(i, leaf(r))
            trace.extend(cache.read(s) for s in starts)
    return trace, build, perf_counter_ns()-t, touched


def main():
    result = {}
    for queries in (1, 16):
        modes = ['direct', 'prefix', 'affine', 'dense']
        samples = {m: [] for m in modes}
        expected = None
        for iteration in range(5):
            for m in modes[iteration%4:]+modes[:iteration%4]:
                trace, build, repair, touched = run(m, queries)
                if expected is None:
                    expected = trace
                if trace != expected:
                    raise ValueError((m, queries))
                samples[m].append((build, repair, touched))
        result[queries] = {m: dict(build_ms=median(x[0] for x in a)/1e6,
                                   edits_and_reads_ms=median(x[1] for x in a)/1e6,
                                   joins_or_runs=a[0][2]) for m, a in samples.items()}
    print(json.dumps(dict(python=sys.version.split()[0], machine=platform.machine(),
                          samples=5, edits=256, verified=True, results=result), indent=2))


if __name__ == '__main__':
    main()
