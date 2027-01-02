"""Construct a modular stream summary from a finite observation contract."""
from dataclasses import dataclass
from .selection import _tag


@dataclass(frozen=True)
class Segment:
    """Summary of a nonempty ordered stream of symbol indices."""
    instrument: "Instrument"
    last: int
    delta: int
    changes: int

    def __post_init__(self):
        f = self.instrument
        f.label(self.last)
        if type(self.delta) is not int or not 0 <= self.delta < f.modulus:
            raise ValueError("invalid residue")
        if type(self.changes) is not int or self.changes < 0:
            raise ValueError("invalid count")
        if self.first_label not in f.labels:
            raise ValueError("unassigned initial label")

    @property
    def first_label(self):
        f = self.instrument
        return (f.label(self.last) - self.delta) % f.modulus

    def initial_answer(self):
        f = self.instrument
        return f.answers[f.labels.index(self.first_label)]

    def close(self):
        """Count changes including the closing edge, if identity is recoverable."""
        f = self.instrument
        if len(set(f.labels)) != len(f.labels):
            raise ValueError("initial answer need not determine symbol identity")
        return self.changes + (self.first_label != f.label(self.last))

    def then(self, other):
        """Concatenate disjoint consecutive chunks, inserting their seam once."""
        f = self.instrument
        if other.instrument is not f:
            raise ValueError("different contracts")
        # A coarsened label cannot always determine the seam change.
        candidates = [i for i, v in enumerate(f.labels) if v == other.first_label]
        if self.last in candidates and len(candidates) != 1:
            raise ValueError("ambiguous seam, retain initial identity")
        seam = other.first_label - f.label(self.last)
        return Segment(f, other.last, (self.delta + seam + other.delta) % f.modulus,
                       self.changes + other.changes + (self.last not in candidates))


@dataclass(frozen=True)
class Instrument:
    """One immutable encoding, with exact typed observations."""
    answers: tuple
    labels: tuple
    modulus: int

    def __post_init__(self):
        if (type(self.answers) is not tuple or type(self.labels) is not tuple
                or not self.answers or len(self.answers) != len(self.labels)
                or type(self.modulus) is not int or self.modulus < 1):
            raise ValueError("invalid contract")
        seen = {}
        for i, (a, v) in enumerate(zip(self.answers, self.labels)):
            if type(v) is not int or not 0 <= v < self.modulus:
                raise ValueError("invalid label")
            if _tag(self.answers[seen.setdefault(v, i)]) != _tag(a):
                raise ValueError("conflicting observations", seen[v], i)

    def label(self, x):
        if type(x) is not int or not 0 <= x < len(self.labels):
            raise ValueError("invalid symbol")
        return self.labels[x]

    def fold(self, symbols):
        it = iter(symbols)
        try:
            last = next(it)
        except StopIteration:
            raise ValueError("expected a nonempty stream") from None
        prev = self.label(last)
        delta = changes = 0
        for x in it:
            v = self.label(x)
            delta = (delta + v - prev) % self.modulus
            changes += x != last
            last, prev = x, v
        return Segment(self, last, delta, changes)


def construct(answers, *, identity=False):
    """Synthesize labels by separating incompatible required observations.

    Add the identity constraint when every seam and closure must be decidable.
    """
    if type(identity) is not bool:
        raise TypeError("expected a Boolean constraint")
    answers = tuple(answers)
    classes = {}
    labels = tuple(classes.setdefault(i if identity else _tag(a), len(classes))
                   for i, a in enumerate(answers))
    return Instrument(answers, labels, len(classes))


@dataclass(frozen=True)
class Discovery:
    status: str
    weights: tuple | None
    instrument: Instrument | None
    excluded: tuple


def discover(features, answers, *, modulus, limit, identity=False):
    """Search weighted modular encodings of fixed integer feature rows.

    Each failed proposal yields a necessary separation constraint for subsequent
    candidates. The limit counts weight vectors, including pruned vectors.
    """
    answers = tuple(answers)
    rows = tuple(tuple(row) for row in features)
    if (type(modulus) is not int or modulus < 1 or type(limit) is not int or limit < 0
            or len(rows) != len(answers) or not rows or not rows[0]
            or any(len(row) != len(rows[0]) or any(type(x) is not int for x in row)
                   for row in rows)):
        raise ValueError("expected aligned integer rows and valid bounds")
    target = construct(answers, identity=identity)
    constraints = []

    def dot(row, weights):
        return sum(x*w for x, w in zip(row, weights)) % modulus

    def candidates():
        # O(width) state even for a very large modulus and a short budget.
        digits = [0] * len(rows[0])
        while True:
            yield tuple(digits)
            for j in reversed(range(len(digits))):
                digits[j] += 1
                if digits[j] < modulus:
                    break
                digits[j] = 0
            else:
                return

    for n, weights in enumerate(candidates()):
        if n == limit:
            return Discovery("unknown", None, None, tuple(constraints))
        if any(dot(rows[i], weights) == dot(rows[j], weights) for i, j in constraints):
            continue
        labels = tuple(dot(row, weights) for row in rows)
        seen = {}
        for i, key in enumerate(labels):
            j = seen.setdefault(key, i)
            if target.labels[i] != target.labels[j]:
                constraints.append((j, i))
                break
        else:
            return Discovery("found", weights, Instrument(answers, labels, modulus),
                             tuple(constraints))
    return Discovery("exhausted", None, None, tuple(constraints))
