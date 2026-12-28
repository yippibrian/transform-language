"""Three inherited phases. Modern control, unrelated to historical mappings."""
from itertools import product
from synchronized_selectors import Run, ALPHABET_SIZE as N

PHASES = tuple(product(range(7), range(4), range(3)))


def index(p, q, r):
    return (4*p+q)*3+r


def direct(runs, state):
    p, q, r, value = state
    for run in runs:
        for _ in range(run.ticks):
            if q != 3:
                value = (7*value + 6-p+r) % N
            direction = 1 if (q < 2) != (r == 2) else -1
            p, q, r = ((p+direction*run.pace) % 7,
                       (q+run.cadence+(r == 1)) % 4, (r+1+(p == 0)) % 3)
    return p, q, r, value


def join(left, right):
    rows = []
    for mid, a, b in left:
        end, c, d = right[mid]
        rows.append((end, c*a % N, (c*b+d) % N))
    return tuple(rows)


def dense_join(left, right):
    return tuple(map(right.__getitem__, left))


def compile_run(run):
    """Binary powering retains every input phase, including a zero-length run."""
    out = tuple((i, 1, 0) for i in range(len(PHASES)))
    tick = []
    for p, q, r in PHASES:
        delta = run.pace if q in (0, 1) else -run.pace
        if r == 2:
            delta = -delta
        dest = index((p+delta) % 7, (q+run.cadence+int(r == 1)) % 4,
                     (r+(2 if p == 0 else 1)) % 3)
        tick.append((dest, 1, 0) if q == 3 else (dest, 7, 6-p+r))
    n = run.ticks
    while n:
        if n & 1:
            out = join(out, tick)
        n >>= 1
        if n:
            tick = join(tick, tick)
    return out


def expand(rows):
    return tuple(end*N+(a*x+b) % N for end, a, b in rows for x in range(N))


def execute(rows, state):
    p, q, r, x = state
    end, a, b = rows[index(p, q, r)]
    return *PHASES[end], (a*x+b) % N


class Tree:
    """Balanced ordered product. Equality stops propagation after writing the child."""
    def __init__(self, leaves, combine=join):
        self.combine = combine
        self.size = len(leaves)
        if not self.size or self.size & (self.size-1):
            raise ValueError("supply a power of two leaves, padding with identity if needed")
        self.nodes = [None]*self.size + list(leaves)
        for i in range(self.size-1, 0, -1):
            self.nodes[i] = combine(self.nodes[2*i], self.nodes[2*i+1])

    def replace(self, pos, leaf):
        if not 0 <= pos < self.size:
            raise IndexError(pos)
        i = self.size+pos
        joins = 0
        while leaf != self.nodes[i]:
            self.nodes[i] = leaf
            i //= 2
            if not i:
                break
            leaf = self.combine(self.nodes[2*i], self.nodes[2*i+1])
            joins += 1
        return joins

    def read(self, state):
        root = self.nodes[1]
        if isinstance(root[0], int):
            p, q, r, x = state
            end, v = divmod(root[index(p, q, r)*N+x], N)
            return *PHASES[end], v
        return execute(root, state)


class Prefix:
    """Conventional checkpointing for a single fixed input, with exact early stop."""
    def __init__(self, runs, start):
        self.runs = list(runs)
        self.states = [start]
        for run in runs:
            self.states.append(direct([run], self.states[-1]))

    def replace(self, pos, run):
        if not 0 <= pos < len(self.runs):
            raise IndexError(pos)
        self.runs[pos] = run
        for i in range(pos, len(self.runs)):
            out = direct([self.runs[i]], self.states[i])
            if out == self.states[i+1]:
                break
            self.states[i+1] = out
        return i-pos+1
