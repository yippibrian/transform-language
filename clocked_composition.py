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


def compile_program(program, kind):
    """Build a summary in a specified finite monoid and count compositions."""
    if kind == "affine":
        identity = (1, 0)
        generators = tuple((7, 6-p) for p in range(PERIOD))

        def compose(first, second):
            a, b = first
            c, d = second
            return c*a % SIZE, (c*b+d) % SIZE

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


if __name__ == "__main__":
    print(json.dumps(workload(), indent=2, sort_keys=True))
