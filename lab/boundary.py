"""Check whether a key still works after changing only the last edge."""
from checked_views.finite import (
    Failure, check, combine, factor, distinguish, residual, traverse,
)
from .replay import require


def run():
    sites = range(6)
    phase = {x: (x % 3,) for x in sites}
    flag = {x: (x % 3 == 0,) for x in sites}
    lap = {x: (x // 3,) for x in sites}
    observe = lambda x: x % 3
    require(factor(phase, flag)[(0,)] == (True,))
    split = factor(phase, lap)
    require(isinstance(split, Failure))
    print("same phase, different lap", split.left, split.right)
    for wrap in (True, False):
        moves = {"advance": traverse(sites, cyclic=wrap)}
        trace = distinguish(phase, observe, moves, 0, 3)
        print("cyclic" if wrap else "open", trace)
        table = check(phase, observe, moves)
        require(isinstance(table, Failure) == (not wrap))
        if wrap:
            require(trace is None)
            require(table.step((2,), "advance") == (True, (0,)))
        else:
            require(trace == ("advance",) * 3)
            require(isinstance(check(combine(phase, flag), observe, moves), Failure))
            repair = residual(phase, observe, moves)
            keys = combine(phase, {x: (repair[x],) for x in sites})
            fixed = check(keys, observe, moves)
            require(fixed.step(keys[5], "advance") == (False, keys[5]))


if __name__ == "__main__":
    run()
