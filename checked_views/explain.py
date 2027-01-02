"""Explain a finite behavioral partition in terms of user-supplied features."""
from dataclasses import dataclass
from itertools import combinations
from types import MappingProxyType

from .finite import distinguish, factor, snapshot
from .lifecycle import revise
from .model import Failure


@dataclass(frozen=True)
class Comparison:
    missing: Failure | None
    redundant: Failure | None
    witness: tuple | None

    @property
    def exact(self):
        return self.missing is None and self.redundant is None


@dataclass(frozen=True)
class Behavior:
    partition: object
    table: object
    _answers: object
    _moves: object

    def separate(self, left, right):
        """Shortest observable separator. Class identifiers are never observations."""
        return distinguish(dict.fromkeys(self.partition, (0,)), self._answers.__getitem__,
                           self._moves, left, right)

    def compare(self, keys):
        """Check both directions. A descriptor can both merge and split wrongly."""
        if not keys or any(type(k) is not tuple or not k for k in keys.values()):
            raise ValueError("expected nonempty coordinate tuples")
        set(keys.values())
        forward = factor(keys, self.partition)
        backward = factor(self.partition, keys)
        missing = forward if isinstance(forward, Failure) else None
        redundant = backward if isinstance(backward, Failure) else None
        trace = None if missing is None else self.separate(missing.left, missing.right)
        return Comparison(missing, redundant, trace)

    def bases(self, features, *, limit=10):
        """Yield all inclusion-minimal sets of feature names explaining the classes."""
        names = tuple(features)
        if len(names) > limit:
            raise ValueError("too many features")
        if len(self.table.observations) == 1:
            yield ()
            return
        # Exact features must each be constant on a behavioral class.
        on_classes = {}
        for name in names:
            values = {x: (features[name](x),) for x in self.partition}
            column = factor(self.partition, values)
            if not isinstance(column, Failure):
                on_classes[name] = column
        minima = []
        for size in range(1, len(on_classes) + 1):
            for subset in combinations(on_classes, size):
                if any(prior.issubset(subset) for prior in minima):
                    continue
                signatures = {tuple(on_classes[n][c] for n in subset)
                              for c in self.table.observations}
                if len(signatures) == len(self.table.observations):
                    minima.append(set(subset))
                    yield subset


def behavior(states, observe, actions):
    """Construct the coarsest stable classes of a closed deterministic population."""
    constant = dict.fromkeys(states, (0,))
    answers, rows = snapshot(constant, observe, actions)
    ops = {name: row.__getitem__ for name, row in rows.items()}
    result = revise(constant, answers.__getitem__, ops, retain=False)
    return Behavior(result.codes, result.table, MappingProxyType(answers), MappingProxyType(ops))
