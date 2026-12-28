"""Phase B matched comparisons; stdlib only, run python3 bench_planar.py."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
import platform
import random
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter

from panels import PlanarBoundary
from bitrows import PlanarBitRows


def timed(f):
    start = perf_counter()
    result = f()
    return result, perf_counter()-start


def workload(p, population):
    rng = random.Random(613)
    values = range(p.count) if population == "uniform" else p.grid_generators()
    leaves = [rng.choice(values) for _ in range(128)]
    edits = [(rng.randrange(128),rng.choice(values),rng.randrange(2*p.width),
              rng.randrange(2*p.width)) for _ in range(256)]
    return leaves,edits


def trace(p, join, workload, architecture):
    leaves,edits = workload
    n = len(leaves)
    tree = [p.identity]*n + list(leaves)
    def build():
        if architecture == "tree":
            for i in range(n-1,0,-1):
                tree[i] = join(tree[2*i],tree[2*i+1])
    _,build_s = timed(build)
    digest = []
    query_s = 0.0
    edit_s = 0.0
    for i,new,a,b in edits:
        start = perf_counter()
        tree[n+i] = new
        if architecture == "tree":
            node = (n+i)//2
            while node:
                tree[node] = join(tree[2*node],tree[2*node+1])
                node //= 2
            root = tree[1]
        else:
            root = tree[n]
            for leaf in tree[n+1:]:
                root = join(root,leaf)
        edit_s += perf_counter()-start
        start = perf_counter()
        answer = p.connected(root,a,b)
        query_s += perf_counter()-start
        digest.append((root,answer))
    return dict(build_s=build_s,edit_s=edit_s,query_s=query_s,
                joins=len(edits)*(n.bit_length()-1 if architecture=="tree" else n-1),
                digest=sha256(repr(digest).encode()).hexdigest())


def worker(width,mode):
    p,alphabet_s = timed(lambda: PlanarBoundary(width))
    table = None
    cache = None
    payload = None
    def prepare():
        nonlocal table,cache,payload
        if mode == "direct":
            return p.direct
        if mode == "bits":
            return PlanarBitRows(p).join
        if mode == "memo":
            cache = lru_cache(maxsize=4096)(p.direct)
            return cache
        table = p.table()
        payload = len(table)*table.itemsize
        return lambda a,b: p.lookup(table,a,b)
    join,prep_s = timed(prepare)
    # Reachability is a separate untimed mathematical check. Run it after timing.
    rng = random.Random(87)
    pairs = [(rng.randrange(p.count),rng.randrange(p.count)) for _ in range(4096)]
    results = {}
    for population in ("uniform","grid"):
        for architecture in ("tree","flat"):
            samples = []
            for _ in range(3):
                if cache:
                    cache.cache_clear()
                stats = trace(p,join,workload(p,population),architecture)
                if cache:
                    stats["cache"] = cache.cache_info()._asdict()
                samples.append(stats)
            if len({s["digest"] for s in samples}) != 1:
                raise RuntimeError("repeated trace differs")
            results[population+"-"+architecture] = {
                **samples[-1], **{key:median(s[key] for s in samples)
                                for key in ("build_s","edit_s","query_s")}}
    if cache:
        cache.cache_clear()
    def micro():
        return [join(a,b) for a,b in pairs]
    values,cold_s = timed(micro)
    _,warm_s = timed(micro)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    reachable = None
    if table is not None:
        generators = set(p.grid_generators())
        seen = set(generators)
        todo = list(seen)
        while todo:
            a = todo.pop()
            for b in generators:
                c = join(a,b)
                if c not in seen:
                    seen.add(c)
                    todo.append(c)
        reachable = dict(generators=len(generators),closure=len(seen))
    return dict(width=width,mode=mode,count=p.count,alphabet_s=alphabet_s,
                prepare_s=prep_s,payload_bytes=payload,peak_rss_raw=rss,
                micro_cold_s=cold_s,micro_warm_s=warm_s,
                micro_digest=sha256(repr(values).encode()).hexdigest(),
                workloads=results,reachability=reachable)


def main():
    result = dict(python=sys.version,platform=platform.platform(),
                  rss_unit="bytes" if sys.platform=="darwin" else "KiB",
                  widths={})
    for width in (3,4):
        modes = ["direct","bits","memo","table"]
        if width == 4:
            modes = modes[1:]+modes[:1]
        group = {}
        for mode in modes:
            print(f"width {width}: {mode}",file=sys.stderr,flush=True)
            out = subprocess.check_output([sys.executable,__file__,"--worker",
                                           str(width),mode],text=True)
            group[mode] = json.loads(out)
        for key in group["direct"]["workloads"]:
            if len({v["workloads"][key]["digest"] for v in group.values()}) != 1:
                raise RuntimeError((width,key,"trace mismatch"))
        if len({v["micro_digest"] for v in group.values()}) != 1:
            raise RuntimeError((width,"composition mismatch"))
        for mode in modes:
            for population in ("uniform","grid"):
                if (group[mode]["workloads"][population+"-tree"]["digest"] !=
                        group[mode]["workloads"][population+"-flat"]["digest"]):
                    raise RuntimeError((width,mode,population,"architecture mismatch"))
        result["widths"][width] = group
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker",nargs=2)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(int(args.worker[0]),args.worker[1])))
    else:
        main()
