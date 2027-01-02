"""Construct finite presentations without losing the source used for checking."""
from dataclasses import dataclass, replace
from itertools import product
from math import prod
from types import MappingProxyType
from .model import Axis, Failure, build
from .finite import combine, labels, orbit, residual, sequence, traverse, use


@dataclass(frozen=True, init=False)
class View:
    axes: tuple
    codes: object

    def __init__(self, states, axes, encode):
        axes = tuple(axes)
        if not axes or len({a.name for a in axes}) != len(axes) or any(
                not a.name or not a.role for a in axes):
            raise ValueError("distinct named axes with roles required")
        codes = {x: encode(x) for x in states}
        if not codes or any(type(k) is not tuple or len(k) != len(axes)
                            for k in codes.values()):
            raise ValueError("need states and one coordinate per axis")
        set(codes.values())  # require hashable coordinates
        object.__setattr__(self, 'axes', axes)
        object.__setattr__(self, 'codes', MappingProxyType(codes))

    def compose(self, axes, transform):
        return View(self.codes, axes, lambda x: transform(self.codes[x]))

    def project(self, *names):
        idx = {a.name: i for i,a in enumerate(self.axes)}
        return self.compose(tuple(self.axes[idx[n]] for n in names),
                            lambda k: tuple(k[idx[n]] for n in names))

    def extend(self, axis, feature):
        """Join another source observation, possibly splitting a class."""
        return View(self.codes, self.axes+(axis,),
                    lambda x: self.codes[x]+(feature(x),))

    def derive(self, axis, transform):
        """Add a value computed once per distinct old key, without splitting it."""
        values = {k: transform(k) for k in dict.fromkeys(self.codes.values())}
        return self.extend(axis, lambda x: values[self.codes[x]])

    def join(self, other):
        """Combine axes on the same states. Check the new contract before use."""
        codes = combine(self.codes, other.codes)
        return View(self.codes, self.axes + other.axes, codes.__getitem__)

    def reshape(self, *dimensions, route=None):
        """Readdress distinct keys. A route lists new addresses in old key order."""
        if not dimensions or any(type(n) is not int or n<1 for _,n in dimensions):
            raise ValueError("positive extents required")
        keys = tuple(dict.fromkeys(self.codes.values()))
        if prod(n for _,n in dimensions) != len(keys):
            raise ValueError("reshape cannot create or discard classes")
        sites = tuple(product(*(range(n) for _,n in dimensions)))
        path = sites if route is None else tuple(route)
        if len(path)!=len(keys) or set(path)!=set(sites):
            raise ValueError("route must be a permutation of sites")
        return self.compose(tuple(a for a,_ in dimensions), dict(zip(keys,path)).__getitem__)

    def factor(self, target):
        """Compile key-to-key translation or return the first lost distinction."""
        if self.codes.keys() != target.codes.keys():
            raise ValueError("different populations")
        result = self.check(target.codes.__getitem__, {})
        if isinstance(result, Failure):
            return result
        return result.observations

    def inverse(self):
        back = {k:x for x,k in self.codes.items()}
        if len(back)!=len(self.codes):
            raise ValueError("lossy view has no unique source inverse")
        return MappingProxyType(back)

    def check(self, observe, actions):
        return build(self.codes, self.axes, self.codes.__getitem__, observe, actions)

    def alternatives(self, observe, actions, cost=None, *, limit=10):
        from .lifecycle import alternatives
        return alternatives(self.codes, observe, actions, cost, limit=limit)

    def evolve(self, axis, observe, actions, *, retain=True):
        """Return a newly checked view together with the evidence for the change."""
        from .lifecycle import revise
        report = revise(self.codes, observe, actions, retain=retain)
        axes = self.axes if retain else ()
        if len(axes) < len(next(iter(report.codes.values()))):
            axes += (axis,)
        updated = View(self.codes, axes, report.codes.__getitem__)
        return updated, replace(report, table=replace(report.table, axes=updated.axes))

    def migration_to(self, target, *, supplement=None, authoritative=False):
        from .lifecycle import migrate, typed_migrate
        if any(isinstance(v, TypedView) for v in (self, target, supplement)):
            migrate = typed_migrate
        side = None if supplement is None else supplement.codes
        return migrate(self.codes, target.codes, supplement=side, authoritative=authoritative)

    def refine(self, axis, observe, actions):
        """Least splitting of this key stable for the supplied finite grammar."""
        extra = residual(self.codes, observe, actions)
        return self.extend(axis, extra.__getitem__) if extra else self

    def distinguish(self, left, right, observe, actions):
        from .finite import distinguish
        return distinguish(self.codes, observe, actions, left, right)


def transport(data, source, target):
    """Move one payload per source object without allowing aliasing."""
    if source.codes.keys()!=target.codes.keys():
        raise ValueError("different populations")
    back = source.inverse()
    target.inverse()
    if data.keys()!=back.keys():
        raise ValueError("incomplete or extra payload")
    return {target.codes[x]:data[k] for k,x in back.items()}


def projections(view, observe, actions, *, limit=10):
    """Construct every inclusion-minimal sufficient nonempty projection."""
    from .finite import subsets
    for keep in subsets(view.codes, observe, actions, limit=limit):
        yield view.project(*(view.axes[j].name for j in keep))


class TypedView(View):
    """Mark an endpoint for exact migration. Other View operations remain ordinary."""
