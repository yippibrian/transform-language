"""Two inherited selector clocks and finite composition summaries."""
from dataclasses import dataclass
from itertools import product
import json

from clocked_composition import SIZE, compose_affine

PHASES = tuple(product(range(7), range(4)))
ALPHABET_SIZE = SIZE


@dataclass(frozen=True)
class Run:
    ticks: int
    pace: int = 1
    cadence: int = 1

    def __post_init__(self):
        if self.ticks < 0 or self.pace not in (-1, 0, 1) or self.cadence not in (1, 2):
            raise ValueError("expected nonnegative ticks, pace −1/0/1 and cadence 1/2")


def phase_index(planet, local):
    return 4*planet+local


def direct(program, state):
    """A conventional loop carrying the two phases across all run boundaries."""
    planet, local, value = state
    for run in program:
        for _ in range(run.ticks):
            if local != 3:
                value = (7*value+6-planet) % ALPHABET_SIZE
            if local >= 2:
                planet = (planet-run.pace) % 7
            else:
                planet = (planet+run.pace) % 7
            local = (local+run.cadence) % 4
    return planet, local, value


def identity():
    return tuple((i, 1, 0) for i in range(len(PHASES)))


def phase_transition(run):
    """One tick as a phase-indexed affine family."""
    rows = []
    for p, q in PHASES:
        next_phase = phase_index((p+run.pace*(1 if q < 2 else -1)) % 7,
                                 (q+run.cadence) % 4)
        coefficients = (1, 0) if q == 3 else (7, 6-p)
        rows.append((next_phase, *coefficients))
    return tuple(rows)


def compose(first, second):
    """Route the intermediate phase before combining the value maps."""
    out = []
    for phase, a, b in first:
        end, c, d = second[phase]
        out.append((end, *compose_affine((a, b), (c, d))))
    return tuple(out)


def compile_run(run):
    block = phase_transition(run)
    count = run.ticks
    out = identity()
    while count:
        if count & 1:
            out = compose(out, block)
        count //= 2
        if count:
            block = compose(block, block)
    return out


def execute(summary, state):
    p, q, x = state
    next_phase, a, b = summary[phase_index(p, q)]
    return (*PHASES[next_phase], (a*x+b) % ALPHABET_SIZE)


def fold(summaries):
    iterator = iter(summaries)
    out = next(iterator, identity())
    for summary in iterator:
        out = compose(out, summary)
    return out


def dense(summary):
    """Expand the same function as a conventional full state lookup."""
    return tuple(execute(summary, (p, q, x))
                 for (p, q), x in product(PHASES, range(ALPHABET_SIZE)))


def dense_compose(first, second):
    return tuple(second[ALPHABET_SIZE*phase_index(p, q)+x] for p, q, x in first)


def static_control():
    """Test all 616 states for each of 24 mixed-mode schedules."""
    states = tuple((*phase, x) for phase, x in product(PHASES, range(ALPHABET_SIZE)))
    cases = 0
    for left, right, p, d in product((0, 1, 8), (7, 29), (-1, 1), (1, 2)):
        program = (Run(left, p, d), Run(right, -p, 1), Run(3, 0, 2))
        summaries = tuple(map(compile_run, program))
        packed = dense(fold(summaries))
        conventional = dense_compose(dense_compose(dense(summaries[0]), dense(summaries[1])),
                                     dense(summaries[2]))
        expected = tuple(direct(program, state) for state in states)
        if packed != conventional or packed != expected:
            raise AssertionError(program)
        cases += len(states)
    return cases


def repair_control():
    """Match point repair to flat recomposition with identical cached leaves."""
    size, edits = 128, 256
    program = [Run(4+i%13, (-1, 0, 1)[i%3], 1+i%2) for i in range(size)]
    tree = [identity()] * size + list(map(compile_run, program))
    for parent in range(size-1, 0, -1):
        tree[parent] = compose(tree[2*parent], tree[2*parent+1])

    tree_joins = 0
    direct_checks = 0
    context_changes = 0
    for edit in range(edits):
        index = (17*edit+edit//size) % size
        old = program[index]
        changed = Run(old.ticks+1, -old.pace, 3-old.cadence)
        old_out = execute(tree[1], (0, 0, 0))
        program[index] = changed
        node = size+index
        tree[node] = compile_run(changed)
        while node > 1:
            node //= 2
            tree[node] = compose(tree[2*node], tree[2*node+1])
            tree_joins += 1
        if tree[1] != fold(tree[size:]):
            raise AssertionError(edit)
        if old_out[:2] != execute(tree[1], (0, 0, 0))[:2]:
            context_changes += 1
        if edit % 32 == 0:
            for phase, x in product(PHASES, (0, 1, 21)):
                state = (*phase, x)
                if execute(tree[1], state) != direct(program, state):
                    raise AssertionError((edit, state))
                direct_checks += 1
    return {"edits": edits, "segments": size, "tree_initial_joins": size-1,
            "tree_joins": tree_joins, "flat_joins": edits*(size-1),
            "cached_internal_summaries": size-1, "direct_checkpoint_queries": direct_checks,
            "edits_changing_terminal_selector_at_anchor": context_changes}


def report():
    return {"phase_rows_per_summary": len(PHASES),
            "dense_states_per_summary": len(PHASES)*ALPHABET_SIZE,
            "static_state_queries": static_control(), "point_repair": repair_control()}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
