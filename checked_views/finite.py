"""Finite deterministic experiments over ordinary Python mappings."""
from collections import deque
from .model import Axis, Failure, build


def snapshot(codes, observe, actions):
    if not codes or "observe" in actions:
        raise ValueError("empty universe or reserved action")
    answers = {x: observe(x) for x in codes}
    steps = {}
    for name, action in actions.items():
        row = {}
        for x in codes:
            status, y = action(x)
            if y not in codes:
                raise ValueError("population is not closed")
            row[x] = status, y
        steps[name] = row
    return answers, steps


def distinguish(codes, observe, actions, left, right):
    """Shortest difference in keys, observations or outcomes. None means equivalent."""
    obs, rows = snapshot(codes, observe, actions)

    def different(a, b):
        return codes[a] != codes[b] or obs[a] != obs[b]

    if different(left, right):
        return ()
    start = left, right
    queue = deque([start])
    parent = {start: None}
    while queue:
        pair = queue.popleft()
        for name, row in rows.items():
            u, a = row[pair[0]]
            v, b = row[pair[1]]
            if u != v or different(a, b):
                path = [name]
                while parent[pair] is not None:
                    pair, prev = parent[pair]
                    path.append(prev)
                return tuple(reversed(path))
            if (a, b) not in parent:
                parent[a, b] = pair, name
                queue.append((a, b))
    return None


def symmetry(codes, observe, actions, perm):
    """Fixed action names and observable values. Permit bijective key relabeling."""
    if set(perm) != set(codes) or set(perm.values()) != set(codes):
        raise ValueError("need a permutation")
    obs, rows = snapshot(codes, observe, actions)
    induced = {}
    for x, k in codes.items():
        y = perm[x]
        if induced.setdefault(k, codes[y]) != codes[y] or obs[x] != obs[y]:
            return False
        for row in rows.values():
            status, z = row[x]
            if row[y] != (status, perm[z]):
                return False
    return True


def check(codes, observe, actions):
    if not codes:
        raise ValueError("empty universe")
    axes = tuple(Axis(str(i), "coordinate") for i in range(len(next(iter(codes.values())))))
    return build(codes, axes, codes.__getitem__, observe, actions)


def factor(codes, target):
    if codes.keys() != target.keys():
        raise ValueError("different populations")
    result = check(codes, target.__getitem__, {})
    return result if isinstance(result, Failure) else result.observations


def labels(values):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in values)


def residual(codes, observe, actions):
    if not codes or "observe" in actions:
        raise ValueError("empty universe or reserved operation")
    states = tuple(codes)
    initial = labels(codes.values())
    classes = labels((codes[x],observe(x)) for x in states)
    rows = [tuple(f(x) for f in actions.values()) for x in states]
    while True:
        index = dict(zip(states,classes))
        if any(y not in index for row in rows for _,y in row):
            raise ValueError("population is not closed")
        nxt = labels((c, tuple((status,index[y]) for status,y in row))
                     for c,row in zip(classes,rows))
        if nxt == classes:
            break
        classes = nxt
    if initial == classes:
        return {}
    # Number residual distinctions locally, not as a second full state ID.
    local, residual = {}, {}
    for x,k,c in zip(states,initial,classes):
        ids = local.setdefault(k,{})
        residual[x] = ids.setdefault(c,len(ids))
    return residual


def traverse(sequence, *, cyclic):
    """Total action with explicit rejection at an open end."""
    path = tuple(sequence)
    if not path or len(set(path))!=len(path) or type(cyclic) is not bool:
        raise ValueError("distinct sites and explicit boundary required")
    steps = {x:(True,y) for x,y in zip(path,path[1:])}
    steps[path[-1]] = (cyclic, path[0] if cyclic else path[-1])
    return steps.__getitem__


def use(table, operation):
    """Re-expose a checked transition over its key population."""
    if any((k,operation) not in table.transitions for k in table.observations):
        raise KeyError(operation)
    return lambda k: table.step(k,operation)


def orbit(seed, advance, size):
    """Build a bounded source by succession. A repeated state needs an explicit lap."""
    if type(size) is not int or size<1:
        raise ValueError("positive orbit size required")
    values = [seed]
    for _ in range(size-1):
        values.append(advance(values[-1]))
    if len(set(values)) != size:
        raise ValueError("repeated state in requested prefix")
    return tuple(values)


def sequence(*steps):
    """Compose total actions in order. Preserve every outcome, including rejection."""
    def run(x):
        results = []
        for step in steps:
            status,x = step(x)
            results.append(status)
        return tuple(results),x
    return run




def subsets(codes, observe, actions, *, limit=10):
    """Enumerate inclusion-minimal sufficient nonempty coordinate sets."""
    from itertools import combinations
    obs, rows = snapshot(codes, observe, actions)
    width = len(next(iter(codes.values())))
    if not 1 <= width <= limit or any(len(k)!=width for k in codes.values()):
        raise ValueError("inconsistent or excessive dimension")
    ops = {k:v.__getitem__ for k,v in rows.items()}
    good = []
    for size in range(1,width+1):
        for keep in combinations(range(width),size):
            if any(set(s)<=set(keep) for s in good):
                continue
            candidate = {x:tuple(v[j] for j in keep) for x,v in codes.items()}
            if not isinstance(check(candidate,obs.__getitem__,ops),Failure):
                good.append(keep)
                yield keep


def combine(base, extra):
    """Append coordinates by source identity, without dropping unmatched states."""
    if not base or base.keys() != extra.keys():
        raise ValueError("need identical nonempty populations")
    for codes in (base, extra):
        first = next(iter(codes.values()))
        if type(first) is not tuple or not first or any(
            type(k) is not tuple or len(k) != len(first) for k in codes.values()
        ):
            raise ValueError("each mapping needs nonempty tuples of fixed width")
    joined = {x: key + extra[x] for x, key in base.items()}
    set(joined.values())  # As for View, require hashable keys.
    return joined
