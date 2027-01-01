"""Check a transport under a change of state names, including falsey names."""
from checked_views.finite import check
from .replay import require


def compare(names, *, faulty=False):
    """Return the first mismatch for a three-site path, or None on agreement."""
    names = tuple(names)
    if len(names) != 3 or len(set(names)) != 3:
        raise ValueError("need three distinct hashable names")
    position = {name: i for i, name in enumerate(names)}

    def advance(name):
        i = position[name]
        if i == 2 or (faulty and name is None):
            return False, name
        return True, names[i + 1]

    codes = {name: (name,) for name in names}
    table = check(codes, lambda x: position[x] == 2, {"advance": advance})
    for i, name in enumerate(names):
        ok, (target,) = table.step((name,), "advance")
        actual = table.observations[(name,)], ok, position[target]
        expected = i == 2, i < 2, min(i + 1, 2)
        if actual != expected:
            return i, expected, actual
    return None


def run():
    for names in [("a", "b", "c"), ("a", None, "c"), (None, 0, "")]:
        require(compare(names) is None)
    witness = compare(("a", None, "c"), faulty=True)
    require(witness == (1, (False, True, 2), (False, False, 1)))
    print("first mismatch (position, expected, actual)", witness)


if __name__ == "__main__":
    run()
