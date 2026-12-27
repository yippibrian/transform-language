"""Finite clocked transformations, with direct, affine and dense representations."""
import json
from collections import Counter
from dataclasses import dataclass
from itertools import product

SIZE = 22
PERIOD = 7


@dataclass(frozen=True)
class Segment:
    """An explicit context reset followed by a run of clocked operations."""
    phase: int
    direction: int
    length: int

    def __post_init__(self):
        if self.direction not in (-1, 1) or not 0 <= self.phase < PERIOD or self.length < 0:
            raise ValueError("expected phase 0–6, direction ±1, length >= 0")

    def operator(self, index):
        return (self.phase + self.direction * index) % PERIOD


def direct(value, program):
    for segment in program:
        for index in range(segment.length):
            value = (7 * value + 6 - segment.operator(index)) % SIZE
    return value


def compose_affine(first, second):
    """Return second-after-first in zero-based coordinates."""
    a, b = first
    c, d = second
    return c*a % SIZE, (c*b+d) % SIZE


def compile_program(program, kind):
    """Build a summary in a specified finite monoid and count compositions."""
    if kind == "affine":
        identity = (1, 0)
        generators = tuple((7, 6-p) for p in range(PERIOD))

        compose = compose_affine

    elif kind == "dense":
        identity = tuple(range(SIZE))
        generators = tuple(tuple((7*x+6-p) % SIZE for x in range(SIZE))
                           for p in range(PERIOD))

        def compose(first, second):
            return tuple(second[x] for x in first)

    else:
        raise ValueError(f"unknown representation: {kind}")

    calls = 0

    def join(first, second):
        nonlocal calls
        calls += 1
        return compose(first, second)

    def fold(tokens):
        summary = identity
        for token in tokens:
            summary = join(summary, token)
        return summary

    def repeat(block, count):
        summary = identity
        while count:
            if count & 1:
                summary = join(summary, block)
            count //= 2
            if count:
                block = join(block, block)
        return summary

    def encode(segment):
        cycles, tail = divmod(segment.length, PERIOD)
        if not cycles:
            return fold(generators[segment.operator(i)] for i in range(tail))
        cycle = fold(generators[segment.operator(i)] for i in range(PERIOD))
        suffix = fold(generators[segment.operator(i)] for i in range(tail))
        return join(repeat(cycle, cycles), suffix)

    result = fold(encode(segment) for segment in program)
    return result, calls


def apply_summary(summary, value, kind):
    if kind == "affine":
        a, b = summary
        return (a*value+b) % SIZE
    if kind == "dense":
        return summary[value]
    raise ValueError(f"unknown representation: {kind}")


def workload():
    """112 fixed programs with short visits, long cycles, and context resets."""
    counts = Counter()
    for phase, direction, length, new_phase in product(
            range(7), (-1, 1), (3, 7, 28, 112), (0, 6)):
        program = (Segment(phase, direction, length),
                   Segment(new_phase, -direction, length+1))
        affine, a_calls = compile_program(program, "affine")
        dense, d_calls = compile_program(program, "dense")
        counts.update(programs=1, affine_compositions=a_calls,
                      dense_compositions=d_calls)
        for value in range(SIZE):
            expected = direct(value, program)
            if not expected == apply_summary(affine, value, "affine") == apply_summary(dense, value, "dense"):
                raise AssertionError((program, value, expected))
            counts.update(queries=1, direct_steps=sum(s.length for s in program))
    return dict(counts, dense_entries_per_composition=SIZE,
                dense_slots_per_summary=SIZE, affine_residues_per_summary=2)


def incremental_workload():
    """Compare a segment tree with a flat fold over the same cached leaves."""
    size = 128
    edits = 256
    segments = [Segment(i % 7, (-1 if i % 2 else 1), 7 + i % 11)
                for i in range(size)]
    tree = [(1, 0)] * size + [compile_program((s,), "affine")[0] for s in segments]
    for node in range(size-1, 0, -1):
        tree[node] = compose_affine(tree[2*node], tree[2*node+1])

    tree_joins = 0
    flat_joins = 0
    direct_checks = 0
    for edit in range(edits):
        position = (17*edit + edit//size) % size
        previous = segments[position]
        changed = Segment((previous.phase+1) % 7, -previous.direction, previous.length)
        segments[position] = changed
        node = size + position
        tree[node] = compile_program((changed,), "affine")[0]
        while node > 1:
            node //= 2
            tree[node] = compose_affine(tree[2*node], tree[2*node+1])
            tree_joins += 1
        expected = tree[size]
        for leaf in tree[size+1:]:
            expected = compose_affine(expected, leaf)
            flat_joins += 1
        if expected != tree[1]:
            raise AssertionError((edit, expected, tree[1]))
        if edit % 16 == 0:
            for value in range(SIZE):
                if direct(value, segments) != apply_summary(tree[1], value, "affine"):
                    raise AssertionError((edit, value))
                direct_checks += 1

    return dict(segments=size, edits=edits, balanced_initial_joins=size-1,
                balanced_joins=tree_joins, flat_joins=flat_joins,
                balanced_additional_cached_summaries=size-1, direct_checks=direct_checks)


if __name__ == "__main__":
    print(json.dumps({"fixed": workload(), "incremental": incremental_workload()},
                     indent=2, sort_keys=True))
