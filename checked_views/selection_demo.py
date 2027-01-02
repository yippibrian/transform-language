"""Two different ways to reach the same dial, with different permissions."""
from .selection import Cost, Edge, routes, select


def dial():
    views = dict(raw={x: (x,) for x in range(12)},
                 window={x: (x % 6,) for x in range(12)},
                 light={x: (x % 2,) for x in range(12)})
    edges = [Edge("fold", "raw", "window", frozenset({"calibration"})),
             Edge("read", "window", "light"), Edge("local", "raw", "light")]
    actions = {"tick": lambda x: (None, (x+1) % 12)}
    return list(routes(views, edges, "raw", "light", lambda x: x % 2, actions))


if __name__ == '__main__':
    pair, single = dial()
    k = pair.translate((7,))
    print(pair.steps, pair.answer(k), pair.step(k, 'tick'))
    options = dict(direct=single.option(Cost(0, 0, 0, 6, 2, 0, 1, 1)),
                   cached=pair.option(Cost(20, 5, 5, 1, 3, 10, 8, 1)))
    for n in (1, 6, 7):
        print(n, select(options, permissions=frozenset({'calibration'}),
                        queries=n, updates=0, repairs=0, memory=8, quality=1))
