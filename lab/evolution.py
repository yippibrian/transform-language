"""Two evolving services. Run python -m lab.evolution [--bench]."""
import sys
from time import perf_counter
from checked_views.lifecycle import communicate, migrate, reduce_table, revise, verify_stream


def services(width=8):
    # A bitmap index loses individual membership when summarized by count.
    # A rolling window loses the order in which readings will expire.
    mask = (1 << width) - 1
    yield "index", {f"remove{i}": lambda x, bit=1 << i: (bool(x & bit), x & ~bit)
                    for i in range(width)}
    yield "window", {f"push{i}": lambda x, bit=i: (None, ((x << 1) | bit) & mask)
                     for i in range(2)}


def exercise(name, updates, width=8, bench=False):
    states = range(1 << width)
    count = int.bit_count
    old = {x: (count(x),) for x in states}
    ops = dict(updates, read=lambda x: (None, x))
    start = perf_counter()
    change = revise(old, count, ops)
    compiled = perf_counter()
    plan = migrate(old, change.codes, authoritative=True)
    side = {x: (x >> 1,) for x in states}
    assisted = migrate(old, change.codes, supplement=side)
    reduced = reduce_table(change.table, bool, ["read"])
    planned = perf_counter()
    if change.failure is None or plan.route != "reload" or assisted.route != "supplement":
        raise RuntimeError("missing information was overlooked")
    emit = {"read": lambda status, value: (value,)}
    # Direct packed integer reference, one step from every state for every operation.
    for x in states:
        key = plan.apply((x,))
        if assisted.apply(old[x], side[x]) != key:
            raise RuntimeError("wrong migration")
        small = reduced.codes[key]
        if reduced.table.observations[small] != bool(x):
            raise RuntimeError("wrong reduced answer")
        for op, direct in ops.items():
            status, y = direct(x)
            if change.table.step(key, op) != (status, change.codes[y]):
                raise RuntimeError("wrong outcome or transition")
            answers, end = communicate(change.table, key, (op, "read"), emit)
            expected = ((0, count(x)), (1, count(y))) if op == "read" else ((1, count(y)),)
            if end != change.codes[y] or not verify_stream(expected, answers):
                raise RuntimeError("wrong stream")
    verified = perf_counter()
    print(name, "count / updated / presence", len(set(old.values())),
          len(change.table.observations), len(reduced.table.observations),
          "witness", change.witness, "routes", plan.route, assisted.route)
    if bench:
        trace = tuple(ops) * 10000
        x = 255
        key = change.codes[x]
        start_run = perf_counter()
        for op in trace:
            _, x = ops[op](x)
            count(x)
        middle = perf_counter()
        for op in trace:
            _, key = change.table.step(key, op)
            change.table.observations[key]
        end_run = perf_counter()
        if key != change.codes[x]:
            raise RuntimeError("trace mismatch")
        print("seconds build, migration planning + reduction, verification, packed, table",
              compiled-start, planned-compiled, verified-planned, middle-start_run, end_run-middle,
              "transition entries", len(change.table.transitions))


if __name__ == "__main__":
    for label, operations in services():
        exercise(label, operations, bench="--bench" in sys.argv)
