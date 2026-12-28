"""Finite deterministic contracts: refinement, sufficiency and distinguishing words."""
from collections import deque
from dataclasses import dataclass
from itertools import product


def partition(states, actions, read):
    """Return a quotient, induced transitions and refinement history."""
    states = tuple(states)
    transitions = {a: {x: f(x) for x in states} for a, f in actions.items()}

    def group(signature):
        labels = {}
        out = {}
        for x in states:
            key = signature(x)
            out[x] = labels.setdefault(key, len(labels))
        return out

    labels = group(read)
    history = [len(set(labels.values()))]
    while True:
        refined = group(lambda x: (labels[x], tuple(labels[t[x]] for t in transitions.values())))
        if refined == labels:
            break
        labels = refined
        history.append(len(set(labels.values())))
    laws = {}
    for a, t in transitions.items():
        laws[a] = {}
        for x in states:
            dest = labels[t[x]]
            if laws[a].setdefault(labels[x], dest) != dest:
                raise ValueError("not a congruence")
    return labels, laws, history


def distinguish(x, y, actions, read):
    """Shortest distinguishing word. None means equivalent, () means visible now."""
    todo = deque([(x, y, ())])
    seen = {(x, y)}
    while todo:
        u, v, w = todo.popleft()
        if read(u) != read(v):
            return w
        for a, f in actions.items():
            pair = f(u), f(v)
            if pair not in seen:
                seen.add(pair)
                todo.append((*pair, w+(a,)))
    return None



class _Undefined:
    def __repr__(self):
        return "UNDEFINED"


UNDEFINED = _Undefined()


@dataclass(frozen=True)
class Counterexample:
    """Initial pair, continuation, differing outcomes and violated requirement."""
    left: object
    right: object
    word: tuple
    outcomes: tuple
    kind: str


class FiniteContract:
    """Explicit finite deterministic, single-sorted model.

    Operations return a member of states or UNDEFINED (not an exception).
    Observations and proposed projections must return hashable values.
    Binary operations generate all constant contexts in both argument positions.
    No inference about operations outside the supplied model is made.
    """
    def __init__(self, states, actions, read, *, binary=None):
        self.states = tuple(states)
        universe = set(self.states)
        if not universe or len(universe) != len(self.states) or UNDEFINED in universe:
            raise ValueError("expected nonempty distinct states without UNDEFINED")
        operations = dict(actions)
        for name, operation in (binary or {}).items():
            for constant in self.states:
                for side in ("left", "right"):
                    key = ("binary", name, side, constant)
                    if key in operations:
                        raise ValueError("duplicate generated action name")
                    if side == "left":
                        operations[key] = lambda x, f=operation, c=constant: f(x, c)
                    else:
                        operations[key] = lambda x, f=operation, c=constant: f(c, x)
        self._reads = {x: read(x) for x in self.states}
        for observation in self._reads.values():
            if observation is UNDEFINED:
                raise ValueError("UNDEFINED is reserved for operation failure")
            hash(observation)
        self.transitions = {}
        partial = False
        for name, operation in operations.items():
            table = {}
            for x in self.states:
                y = operation(x)
                if y is UNDEFINED:
                    partial = True
                elif y not in universe:
                    raise ValueError(f"operation {name!r} escapes state space at {x!r}")
                table[x] = y
            self.transitions[name] = table
        self._domain = self.states + ((UNDEFINED,) if partial else ())
        if partial:
            for table in self.transitions.values():
                table[UNDEFINED] = UNDEFINED
        self._actions = {name: table.__getitem__ for name, table in self.transitions.items()}

    def _observe(self, x):
        # Tag the failure observation so no supplied read can accidentally equal it.
        return (False,) if x is UNDEFINED else (True, self._reads[x])

    def quotient(self):
        """Coarsest observational congruence; failure is not counted as a state."""
        labels, laws, history = partition(self._domain, self._actions, self._observe)
        if UNDEFINED in labels:
            failed = labels.pop(UNDEFINED)
            history = [n - 1 for n in history]
            for law in laws.values():
                del law[failed]
                for key, dest in law.items():
                    if dest == failed:
                        law[key] = UNDEFINED
        return labels, laws, history

    def _outcomes(self, left, right, word):
        for action in word:
            table = self.transitions[action]
            left, right = table[left], table[right]
        return tuple(UNDEFINED if x is UNDEFINED else self._reads[x]
                     for x in (left, right))

    def distinguish(self, left, right):
        """Shortest unit-cost distinguishing word for this pair, or None."""
        if left not in self._reads or right not in self._reads:
            raise ValueError("initial state outside model")
        word = distinguish(left, right, self._actions, self._observe)
        if word is None:
            return None
        outcomes = self._outcomes(left, right, word)
        kind = "definedness" if any(y is UNDEFINED for y in outcomes) else "observation"
        return Counterexample(left, right, word, outcomes, kind)

    def _fibers(self, project):
        values = {x: project(x) for x in self.states}
        groups = {}
        for x, value in values.items():
            groups.setdefault(value, []).append(x)
        return values, groups

    def check_observations(self, project):
        """Does the projection determine all future observations?

        It need not itself support deterministic projected transitions.
        Return None on success; otherwise a shortest witness for an offending pair.
        """
        _, groups = self._fibers(project)
        labels, _, _ = self.quotient()
        for group in groups.values():
            first = group[0]
            for other in group[1:]:
                if labels[first] != labels[other]:
                    return self.distinguish(first, other)
        return None

    def check_projection(self, project):
        """Does the projection support exact operations and current observations?

        Unlike observation-only sufficiency, this requires a congruence on the
        proposed fibers themselves, including identical operation definedness.
        """
        values, groups = self._fibers(project)
        for group in groups.values():
            first = group[0]
            for other in group[1:]:
                if self._reads[first] != self._reads[other]:
                    return Counterexample(first, other, (),
                                          (self._reads[first], self._reads[other]),
                                          "observation")
                for name, table in self.transitions.items():
                    a, b = table[first], table[other]
                    if (a is UNDEFINED) != (b is UNDEFINED):
                        return Counterexample(first, other, (name,),
                                              self._outcomes(first, other, (name,)),
                                              "definedness")
                    if a is not UNDEFINED and values[a] != values[b]:
                        return Counterexample(first, other, (name,),
                                              (values[a], values[b]), "projection")
        return None


def role_probe(visible, size, restricted):
    """Choose a nonzero middle shift and its inverse from observable membership."""
    visible = tuple(visible)
    if (type(size) is not int or size < 3 or len(visible) != 3
            or any(type(i) is not int or not 0 <= i < size for i in visible)
            or len(set(visible)) != 3):
        raise ValueError("three distinct ring addresses required")
    a, b, c = sorted(visible)
    initial = [(a,b,c), (b,c,a), (c,a,b)]
    for h in range(1, size):
        outcomes = {}
        for x, y, z in initial:
            t = (y+h) % size
            if t in (x,z) or (restricted and (t-x)%size >= (z-x)%size):
                break
            key = frozenset((x,t,z))
            if key in outcomes:
                break
            outcomes[key] = (x,y,z)
        else:
            return h, (-h)%size, outcomes
    return None


def frames(threshold=False):
    from frame_selector import replay

    states = tuple(product(range(7), range(4), range(22), range(4)))
    actions = {c: (lambda x, c=c: replay([c], x)) for c in [(1,0),(2,1)]}
    def read(state):
        p,q,x,z = state
        return (p,q,z,x<10) if threshold else (p,q,z)
    return partition(states, actions, read)


if __name__ == '__main__':
    for threshold in (False, True):
        print(threshold, frames(threshold)[2])
