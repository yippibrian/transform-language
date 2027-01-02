"""Bounded structural checks and prospective selection over supplied alternatives."""
from dataclasses import dataclass
from itertools import product
from types import MappingProxyType

from .finite import check, factor, snapshot
from .model import Failure


@dataclass(frozen=True)
class Finding:
    status: str
    witness: object = None


def _decode(tag):
    kind, value = tag
    return tuple(map(_decode, value)) if kind is tuple else value


def _tag(x):
    if type(x) is tuple:
        return tuple, tuple(map(_tag, x))
    if type(x) not in (int, bool, str, type(None), bytes):
        raise TypeError("use wire atoms and tuples")
    return type(x), x


def laws(values, combine):
    """Exhaustive closed binary table. Values have Python key equality."""
    xs = tuple(values)
    if not xs or len(set(xs)) != len(xs):
        raise ValueError("need a nonempty distinct domain")
    index = {_tag(x): x for x in xs}
    table = {}
    for x, y in product(xs, repeat=2):
        z = combine(x, y)
        if _tag(z) not in index:
            return dict(closure=Finding('refuted', (x, y, z)),
                        associative=Finding('unknown'), commutative=Finding('unknown'))
        table[x, y] = z
    def test(cases):
        return next((Finding('refuted', case) for case in cases), Finding('verified'))
    return dict(closure=Finding('verified'),
                commutative=test((x, y) for x, y in product(xs, repeat=2)
                                 if table[x, y] != table[y, x]),
                associative=test((x, y, z) for x, y, z in product(xs, repeat=3)
                                 if table[table[x, y], z] != table[x, table[y, z]]))


def _names(items):
    if type(items) is not frozenset or any(type(s) is not str or not s for s in items):
        raise ValueError("expected a frozenset of nonempty strings")
    return items


@dataclass(frozen=True)
class Edge:
    name: str
    source: str
    target: str
    requires: frozenset = frozenset()


@dataclass(frozen=True)
class Route:
    nodes: tuple
    steps: tuple
    permissions: frozenset
    loss: tuple
    translations: tuple
    table: object
    failure: object

    def option(self, cost):
        evidence = Finding('verified') if self.failure is None else Finding('refuted', self.failure)
        return Option(evidence, self.permissions, cost)

    def answer(self, key):
        """Read an observation at a translated key."""
        if self.failure is not None:
            raise ValueError("invalid route")
        return _decode(self.table.observations[_tag(key)])

    def step(self, key, action):
        if self.failure is not None:
            raise ValueError("invalid route")
        status, dest = self.table.step(_tag(key), action)
        return _decode(status), _decode(dest)

    def translate(self, key):
        """On-domain keys only. Caller must establish authority before use."""
        if self.failure is not None:
            raise ValueError("invalid route")
        for mapping in self.translations:
            key = mapping[_tag(key)]
        if _tag(key) not in self.table.observations:
            raise KeyError(key)
        return key


def routes(views, edges, start, end, observe, actions, *, depth=2):
    """Enumerate simple paths of supplied edges on a common finite population.

    An edge must determine the next view exactly. The end alone is used
    operationally. A failed prefix is reported once and is never extended.
    """
    if type(depth) is not int or depth < 0 or start not in views or end not in views:
        raise ValueError("invalid search boundary")
    edges = tuple(edges)
    if len({e.name for e in edges}) != len(edges):
        raise ValueError("duplicate edge")
    for e in edges:
        _names(e.requires)
        if e.source not in views or e.target not in views:
            raise ValueError("unknown view")
    # Both tagged validation and raw translations use this same snapshot.
    views = {name: dict(rows) for name, rows in views.items()}
    pop = views[start]
    data = {}
    for name, codes in views.items():
        if not codes or codes.keys() != pop.keys():
            raise ValueError("unaligned population")
        if any(type(v) is not tuple or not v for v in codes.values()) or len(set(map(len, codes.values()))) != 1:
            raise ValueError("expected nonempty fixed-width rows")
        data[name] = {x: _tag(v) for x, v in codes.items()}
    obs, rows = snapshot(pop, observe, actions)
    tagged = {x: _tag(o) for x, o in obs.items()}
    ops = {a: {x: (_tag(v), y) for x, (v, y) in row.items()}.__getitem__
           for a, row in rows.items()}
    table = check(data[end], tagged.__getitem__, ops)

    def walk(nodes, steps, required, losses, maps):
        here = nodes[-1]
        if here == end:
            bad = isinstance(table, Failure)
            yield Route(nodes, steps, required, losses, maps,
                        None if bad else table, table if bad else None)
            return
        if len(steps) >= depth:
            return
        for e in edges:
            if e.source != here or e.target in nodes:
                continue
            dest = e.target
            prefix = nodes + (dest,), steps + (e.name,), required | e.requires
            a, b = data[here], data[dest]
            result = factor(a, b)
            if isinstance(result, Failure):
                yield Route(*prefix, losses, maps, None, result)
                continue
            reverse = factor(b, a)
            loss = reverse if isinstance(reverse, Failure) else None
            lookup = MappingProxyType({a[x]: views[dest][x] for x in a})
            yield from walk(*prefix, losses + (loss,), maps + (lookup,))
    yield from walk((start,), (), frozenset(), (), ())


@dataclass(frozen=True)
class Cost:
    """Nonnegative integer units. Peak is a separate capacity constraint."""
    build: int
    migrate: int
    verify: int
    query: int
    update: int
    repair: int
    peak: int
    quality: int

    def __post_init__(self):
        _counts(*vars(self).values())


def _counts(*xs):
    if any(type(v) is not int or v < 0 for v in xs):
        raise ValueError("expected nonnegative integers")


@dataclass(frozen=True)
class Option:
    evidence: Finding
    requires: frozenset
    cost: Cost | None


@dataclass(frozen=True)
class Decision:
    choice: str | None
    ranking: tuple
    excluded: dict


def select(options, *, permissions, queries, updates, repairs, memory, quality):
    """Rank complete eligible profiles for this horizon. Prefer direct on ties."""
    _counts(queries, updates, repairs, memory, quality)
    _names(permissions)
    excluded, ranking = {}, []
    for name, opt in options.items():
        c = opt.cost
        if not _names(opt.requires) <= permissions:
            excluded[name] = 'unauthorized'
        elif opt.evidence.status != 'verified':
            excluded[name] = 'unverified'
        elif c is None:
            excluded[name] = 'missing cost'
        elif c.peak > memory or c.quality < quality:
            excluded[name] = 'capacity or quality'
        else:
            total = (c.build + c.migrate + c.verify + queries*c.query
                     + updates*c.update + repairs*c.repair)
            ranking.append((total, name))
    ranking.sort(key=lambda x: (x[0], x[1] != 'direct', x[1]))
    choice = ranking[0][1] if any(k == 'direct' for _, k in ranking) else None
    return Decision(choice, tuple(ranking), excluded)
