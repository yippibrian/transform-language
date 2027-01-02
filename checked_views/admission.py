"""Typed finite contracts. Assessments describe a snapshot, never live authority."""
from collections import deque
from dataclasses import dataclass
from .construct import View, TypedView
from .finite import snapshot
from .lifecycle import revise
from .model import Axis, Failure
from .selection import Edge, Route, _names, _tag, routes


@dataclass(frozen=True)
class Assessment:
    disposition: str
    representation: View
    original: Route
    repair: View | None
    checked_repair: Route | None
    missing_permissions: frozenset

    @property
    def witness(self) -> Failure | None:
        return self.original.failure


def assess(view, observe, actions, *, source="ask", requires=frozenset(),
           permissions=frozenset(), axis="residual"):
    """Check a proposal and, if needed, synthesize a source-indexed refinement.

    source describes migration access at use time: available, ask or forbidden.
    Callers must already be entitled to inspect the finite model itself.
    """
    if source not in ("available", "ask", "forbidden"):
        raise ValueError("unknown source policy")
    missing = _names(requires) - _names(permissions)
    codes = view.codes
    if any(type(x) is not str or not x for x in actions):
        raise ValueError("expected named operations")
    # Dense IDs keep arbitrary source labels out of the typed wire format.
    ids = {x: (i,) for i, x in enumerate(codes)}
    obs, rows = snapshot(codes, observe, actions)
    ops = {a: row.__getitem__ for a, row in rows.items()}

    def compile_route(target):
        route, = routes({"source": ids, "key": target.codes},
                        [Edge("encode", "source", "key", requires)],
                        "source", "key", obs.__getitem__, ops)
        return route

    original = compile_route(view)
    if original.failure is None:
        return Assessment("conditional" if missing else "admissible",
                          view, original, None, None, missing)
    if source == "forbidden":
        return Assessment("inadmissible", view, original, None, None, missing)

    typed = {x: tuple(map(_tag, k)) for x, k in codes.items()}
    steps = {a: {x: (_tag(s), y) for x, (s, y) in row.items()}.__getitem__
             for a, row in rows.items()}
    revision = revise(typed, lambda x: _tag(obs[x]), steps)
    repair = TypedView(codes, view.axes + (Axis(axis, "local distinction"),),
                       lambda x: codes[x] + (revision.codes[x][-1],))
    verified = compile_route(repair)
    if verified.failure is not None:
        raise RuntimeError("refinement disagrees with checked execution")
    return Assessment("repairable" if source == "available" else "supplement",
                      view, original, repair, verified, missing)


@dataclass(frozen=True)
class Search:
    status: str
    path: tuple | None
    reached: frozenset
    expanded: int


def reach(graph, start, goal, *, limit):
    """A path proves reachability. A closed set excluding goal proves its absence."""
    if type(limit) is not int or limit < 0:
        raise ValueError("expected nonnegative expansion limit")
    edges = {x: dict(row) for x, row in graph.items()}
    if start not in edges or goal not in edges or any(
            y not in edges for row in edges.values() for y in row.values()):
        raise ValueError("expected a closed graph and declared endpoints")
    queue = deque([start])
    parent = {start: None}
    count = 0
    while queue and goal not in parent and count < limit:
        x = queue.popleft()
        count += 1
        for name, y in edges[x].items():
            if y not in parent:
                parent[y] = (x, name)
                queue.append(y)
    if goal not in parent:
        return Search("unknown" if queue else "unreachable", None,
                      frozenset(parent), count)
    path = []
    x = goal
    while parent[x] is not None:
        x, name = parent[x]
        path.append(name)
    return Search("reachable", tuple(reversed(path)), frozenset(parent), count)
