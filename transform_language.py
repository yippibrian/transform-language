"""Executable relational language: three letters encode Cartesian order relations.

No general natural-language parser or historical reconstruction is implied.
"""
from itertools import permutations, product
import argparse

ALPHABET = "nlepgdqa"  # bit masks: less, equal, greater
SIGNS = (-1, 0, 1)
AXES = "XYZ"


def mask(letter):
    if len(letter) != 1 or letter not in ALPHABET:
        raise ValueError(f"invalid relation letter: {letter!r}")
    return ALPHABET.index(letter)


def signs(letter):
    return frozenset(s for i, s in enumerate(SIGNS) if mask(letter) & (1 << i))


def encode(values):
    return ALPHABET[sum(1 << (s + 1) for s in set(values))]


def normalize(word):
    if len(word) != 3:
        raise ValueError("a word must contain exactly three relation letters")
    for letter in word:
        mask(letter)
    return "nnn" if "n" in word else word


def negate(letter):
    return encode(-s for s in signs(letter))


def reverse(word):
    """Exchange the two entities: A:word:B -> B:reverse(word):A."""
    return normalize("".join(negate(c) for c in normalize(word)))


def atom_compose(a, b):
    if a == 0:
        return {b}
    if b == 0 or a == b:
        return {a}
    return set(SIGNS)  # opposite signs have unknown relative magnitudes


def letter_compose(a, b):
    return encode(c for x in signs(a) for y in signs(b)
                  for c in atom_compose(x, y))


def compose(left, right):
    """Exact existential A-to-C relation given A-to-B and B-to-C."""
    return normalize("".join(letter_compose(a, b)
                             for a, b in zip(normalize(left), normalize(right))))


def meet(left, right):
    """Conjunction of two constraints about the same ordered entity pair."""
    return normalize("".join(ALPHABET[mask(a) & mask(b)]
                             for a, b in zip(normalize(left), normalize(right))))


def determinant(frame):
    if len(frame) != 3 or sorted(frame.upper()) != list(AXES):
        raise ValueError("frame must use X, Y, Z exactly once, in either case")
    indices = [AXES.index(c.upper()) for c in frame]
    inversions = sum(a > b for i, a in enumerate(indices) for b in indices[i+1:])
    return (-1) ** (inversions + sum(c.islower() for c in frame))


def rotate(word, frame):
    """A signed permutation: each output axis names its source axis.

    Upper case preserves polarity; lower case reverses it. Only det +1
    frames are proper rotations. For example yXZ is +90 degrees about Z.
    """
    word = normalize(word)
    if determinant(frame) != 1:
        raise ValueError("frame is a reflection, not a proper rotation")
    return normalize("".join(
        negate(word[AXES.index(c.upper())]) if c.islower()
        else word[AXES.index(c)]
        for c in frame))


def frames():
    """Enumerate all 24 proper signed permutations."""
    return tuple("".join(c.lower() if neg else c for c, neg in zip(p, flags))
                 for p in permutations(AXES) for flags in product((0, 1), repeat=3)
                 if determinant("".join(c.lower() if neg else c
                                         for c, neg in zip(p, flags))) == 1)


def compose_frames(first, second):
    """Apply first, then second."""
    if determinant(first) != 1 or determinant(second) != 1:
        raise ValueError("both frames must be proper rotations")
    return "".join(first[AXES.index(c.upper())].swapcase() if c.islower()
                   else first[AXES.index(c)] for c in second)


def explain(word):
    return "; ".join(f"{axis}: {sorted(signs(c))}" for axis, c in zip(AXES, normalize(word)))


def demo():
    print("A:lgg:B  and  B:leg:C")
    print("  compose -> A:" + compose("lgg", "leg") + ":C")
    print("  reverse -> B:" + reverse("lgg") + ":A")
    print("  +90 degrees about Z -> A:" + rotate("lgg", "yXZ") + ":B")
    print("Conflicting chain: A:lee:B and B:gee:C")
    print("  compose -> A:" + compose("lee", "gee") + ":C")
    print("Conjunction of A:lee:B and A:gee:B -> " + meet("lee", "gee"))
    print("Proper orientation frames:", len(frames()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=["demo", "compose", "meet", "reverse", "rotate", "explain", "frames"])
    p.add_argument("args", nargs="*")
    a = p.parse_args()
    operations = {"demo": demo, "compose": compose, "meet": meet, "reverse": reverse,
                  "rotate": rotate, "explain": explain, "frames": frames}
    try:
        result = operations[a.operation](*a.args)
    except (TypeError, ValueError) as exc:
        p.error(str(exc))
    if result is not None:
        print(result)


if __name__ == "__main__":
    main()
