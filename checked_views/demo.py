"""Use the existing relational language as the source algebra."""
from itertools import product
from transform_language import ALPHABET, normalize, reverse
from .model import Axis, build


def example(refined=False):
    words = sorted({normalize("".join(p)) for p in product(ALPHABET, repeat=3)})
    actions = {"reverse": lambda w: (True, reverse(w))}
    if refined:
        axes = (Axis("X", "order relation"),)
        key = lambda w: (w[0],)
    else:
        axes = (Axis("X less", "predicate"),)
        key = lambda w: (w[0] == "l",)
    return build(words, axes, key, lambda w: w[0] == "l", actions)


if __name__ == "__main__":
    print(example())
    print(example(True).step(("l",), "reverse"))
