"""Compare identical deletions and four distances. Times exclude trace generation."""

from random import Random
from timeit import repeat
from statistics import median
from .panel import Chain, EDGES, word, distances, join
from functools import reduce

rng = Random(41)
inputs = [4095] * 128
edits = [(rng.randrange(128), rng.randrange(12)) for _ in range(512)]


def incremental():
    c = Chain(inputs)
    out = []
    for i, j in edits:
        c.delete(i, EDGES[j])
        out.append(c.answer)
    return out


def scan():
    masks = inputs.copy()
    out = []
    cache = {}
    for i, j in edits:
        masks[i] &= ~(1 << j)
        if masks[i] not in cache:
            cache[masks[i]] = distances(word(masks[i]))
        if 4095 not in cache:
            cache[4095] = distances(word(4095))
        out.append(reduce(join, (cache[m] for m in masks)))
    return out


if __name__ == "__main__":
    if scan() != incremental():
        raise RuntimeError("different answers")
    for f in (scan, incremental):
        print(
            f.__name__,
            round(1000 * median(repeat(f, number=1, repeat=5)), 3),
            "ms including setup",
        )
