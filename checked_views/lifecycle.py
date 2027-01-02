"""Finite design operations on mappings. Callbacks must be pure and total."""
from dataclasses import dataclass
from itertools import combinations
from types import MappingProxyType

from .finite import check, combine, distinguish, factor, residual, snapshot
from .model import Failure


@dataclass(frozen=True)
class Choice:
    columns: tuple
    keys: int
    minimal: bool
    minimum: bool
    cost: object
    table: object


def alternatives(codes, observe, actions, cost=None, *, limit=10):
    """Rank all sufficient nonempty projections, even useful redundant ones."""
    obs, rows = snapshot(codes, observe, actions)
    ops = {name: row.__getitem__ for name, row in rows.items()}
    width = len(next(iter(codes.values())))
    if not 1 <= width <= limit or any(len(k) != width for k in codes.values()):
        raise ValueError("inconsistent or excessive dimension")
    choices, minima = [], []
    for size in range(1, width + 1):
        for cols in combinations(range(width), size):
            keys = {x: tuple(k[i] for i in cols) for x, k in codes.items()}
            table = check(keys, obs.__getitem__, ops)
            if isinstance(table, Failure):
                continue
            minimal = not any(m.issubset(cols) for m in minima)
            if minimal:
                minima.append(set(cols))
            score = size if cost is None else cost(cols, table)
            choices.append(Choice(cols, len(table.observations), minimal,
                                  size == len(minima[0]), score, table))
    return sorted(choices, key=lambda c: c.cost)


@dataclass(frozen=True)
class Revision:
    failure: Failure | None
    witness: tuple | None
    codes: object
    table: object


def revise(codes, observe, actions, *, retain=True):
    """Preserve old keys and split, or minimize from a constant partition."""
    obs, rows = snapshot(codes, observe, actions)
    ops = {name: row.__getitem__ for name, row in rows.items()}
    old = check(codes, obs.__getitem__, ops)
    failure = old if isinstance(old, Failure) else None
    path = None
    if failure is not None:
        path = distinguish(codes, obs.__getitem__, ops, failure.left, failure.right)
    seed = codes if retain else dict.fromkeys(codes, ())
    extra = residual(seed, obs.__getitem__, ops)
    if not retain or extra:
        result = {x: k + (extra.get(x, 0),) for x, k in seed.items()}
    else:
        result = dict(seed)
    table = check(result, obs.__getitem__, ops)
    if isinstance(table, Failure):
        raise RuntimeError("unstable revision")
    return Revision(failure, path, MappingProxyType(result), table)


def reduce_table(table, observe, keep):
    """Minimize over old keys only. Observe is a function of the old answer."""
    names = tuple(keep)
    keys = table.observations
    if len(set(names)) != len(names) or any((k, n) not in table.transitions
                                            for k in keys for n in names):
        raise ValueError("expected distinct retained operations")
    ops = {n: lambda k, n=n: table.step(k, n) for n in names}
    return revise({k: k for k in keys}, lambda k: observe(keys[k]), ops, retain=False)


@dataclass(frozen=True)
class Migration:
    route: str
    translation: object
    collision: Failure | None
    target_determines_source: bool
    key_width: int
    supplement_width: int = 0
    typed: bool = False

    @property
    def reversible(self):
        """An executable direct translation with a unique inverse on observed keys."""
        return self.route == "direct" and self.target_determines_source

    def apply(self, key, supplement=()):
        if self.translation is None:
            raise ValueError("no verified route")
        if type(key) is not tuple or len(key) != self.key_width:
            raise ValueError("wrong migration key shape")
        if type(supplement) is not tuple or len(supplement) != self.supplement_width:
            raise ValueError("wrong supplement shape")
        row = key + supplement
        return self.translation[tuple(map(_typed, row)) if self.typed else row]


def migrate(source, target, *, supplement=None, authoritative=False):
    """Plan on aligned states. Only the translation is needed at run time."""
    for mapping in (source, target):
        if not mapping:
            raise ValueError("empty population")
        width = len(next(iter(mapping.values())))
        if not width or any(type(k) is not tuple or len(k) != width for k in mapping.values()):
            raise ValueError("expected fixed-width nonempty tuples")
        set(mapping.values())
    source_width = len(next(iter(source.values())))
    direct = factor(source, target)
    reverse = not isinstance(factor(target, source), Failure)
    if not isinstance(direct, Failure):
        return Migration("direct", direct, None, reverse, source_width)
    if supplement is not None:
        enriched = combine(source, supplement)
        via = factor(enriched, target)
        if not isinstance(via, Failure):
            return Migration("supplement", via, direct, reverse, source_width,
                             len(next(iter(supplement.values()))))
    if authoritative:
        return Migration("reload", MappingProxyType({(x,): v for x, v in target.items()}),
                         direct, reverse, 1)
    return Migration("unavailable", None, direct, reverse, source_width)


def _typed(value):
    if type(value) is tuple:
        return tuple, tuple(map(_typed, value))
    if type(value) not in (bool, int, str, bytes, type(None)):
        raise TypeError("expected a wire atom or tuple")
    return type(value), value


def communicate(table, key, operations, emit):
    """Emit only declared fields, tagged by input position. Empty tuple means silence."""
    result = []
    if key not in table.observations:
        raise KeyError(key)
    for index, name in enumerate(operations):
        status, key = table.step(key, name)
        if name in emit:
            fields = emit[name](status, table.observations[key])
            if type(fields) is not tuple:
                raise TypeError("emitter returns a tuple of fields")
            for value in fields:
                _typed(value)
                result.append((index, value))
    return tuple(result), key


def verify_stream(expected, actual):
    """Reject any difference in correlation, count, order, type or value."""
    for stream in (expected, actual):
        if type(stream) is not tuple or any(type(pair) is not tuple or len(pair) != 2
                                            or type(pair[0]) is not int for pair in stream):
            raise TypeError("expected tuple of (integer position, value) pairs")
    return _typed(expected) == _typed(actual)


def typed_migrate(source, target, *, supplement=None, authoritative=False):
    """Exact wire coordinates. Authoritative IDs retain source dictionary semantics."""
    from dataclasses import replace

    def tagged(rows):
        if any(type(row) is not tuple for row in rows.values()):
            raise ValueError("expected tuple keys")
        return {x: tuple(map(_typed, row)) for x, row in rows.items()}

    target = dict(target)
    dest = tagged(target)
    plan = migrate(tagged(source), dest,
                   supplement=None if supplement is None else tagged(supplement),
                   authoritative=authoritative)
    if plan.translation is None:
        return plan
    raw = {key: target[x] for x, key in dest.items()}
    lookup = MappingProxyType({k: raw[v] for k, v in plan.translation.items()})
    return replace(plan, translation=lookup, typed=plan.route != "reload")
