"""A two-color ribbon with a stop. Only the last position refuses advance."""
from .admission import assess, reach
from .construct import View
from .model import Axis


def ribbon(source):
    view = View(range(6), (Axis("ink", "visible color"),), lambda x: (x % 2,))
    return assess(view, lambda x: x % 2,
                  {"advance": lambda x: (x < 5, min(x + 1, 5))}, source=source)


def main():
    result = ribbon("available")
    print(result.disposition, result.witness.left, result.witness.right)
    for x, key in result.repair.codes.items():
        flag, dest = result.checked_repair.step(key, "advance")
        if flag is not (x < 5) or dest != result.repair.codes[min(x + 1, 5)]:
            raise RuntimeError("incorrect repair")
    print("checked all six positions")
    print("ink alone", ribbon("forbidden").disposition)
    graph = {i: {"advance": min(i + 1, 5)} for i in range(6)}
    for limit in (1, 6):
        print(reach(graph, 3, 0, limit=limit))


if __name__ == "__main__":
    main()
