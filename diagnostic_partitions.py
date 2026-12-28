"""Finite deterministic Moore observations, complete action table, unit action costs."""
from collections import deque
from itertools import product
from frame_selector import replay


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


def role_probe(visible, size, restricted):
    """Choose a nonzero middle shift and its inverse from observable membership."""
    if len(set(visible)) != 3 or any(not 0 <= i < size for i in visible):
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
    states = tuple(product(range(7), range(4), range(22), range(4)))
    actions = {c: (lambda x, c=c: replay([c], x)) for c in [(1,0),(2,1)]}
    def read(state):
        p,q,x,z = state
        return (p,q,z,x<10) if threshold else (p,q,z)
    return partition(states, actions, read)


if __name__ == '__main__':
    for threshold in (False, True):
        print(threshold, frames(threshold)[2])
