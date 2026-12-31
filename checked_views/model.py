"""Opt-in, finite example. Use trusted, pure callbacks and hashable values."""
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class Axis:
    name: str
    role: str


@dataclass(frozen=True)
class Failure:
    operation: str
    left: object
    right: object
    outputs: tuple


@dataclass(frozen=True)
class Table:
    axes: tuple
    observations: object
    transitions: object

    def step(self, key, name):
        return self.transitions[key, name]


def build(states, axes, key, observe, actions):
    """Check the entire supplied population, then expose only listed operations.

    Each action returns (visible outcome including rejection, next source state).
    Add reconstruction targets to observe. No geometry is inferred from an axis.
    """
    axes = tuple(axes)
    states = tuple(states)
    if not states or not axes or len({a.name for a in axes}) != len(axes):
        raise ValueError("empty population or missing/duplicate axes")
    if any(not a.name or not a.role for a in axes) or "observe" in actions:
        raise ValueError("invalid declaration")
    codes = {x: key(x) for x in states}
    if any(type(k) is not tuple or len(k) != len(axes) for k in codes.values()):
        raise ValueError("one coordinate per axis required")
    reps, answers, steps = {}, {}, {}
    for x, k in codes.items():
        r = reps.setdefault(k, x)
        answer = observe(x)
        old = answers.setdefault(k, answer)
        if old != answer:
            return Failure("observe", r, x, (old, answer))
        for name, action in actions.items():
            status, y = action(x)
            if y not in codes:
                raise ValueError("population is not closed")
            value = (status, codes[y])
            old = steps.setdefault((k, name), value)
            if old != value:
                return Failure(name, r, x, (old, value))
    return Table(axes, MappingProxyType(answers), MappingProxyType(steps))
