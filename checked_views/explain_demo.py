"""Run python3 -m checked_views.explain_demo from the checkout."""
from .explain import behavior


def run():
    # Four consecutive stages with two interchangeable physical carriers.
    states = [(stage, carrier) for stage in range(4) for carrier in "AB"]

    def advance(x):
        stage, carrier = x
        return stage < 3, (min(stage + 1, 3), carrier)

    model = behavior(states, lambda x: x[0] == 3, {"advance": advance})
    features = {"remaining": lambda x: 3-x[0], "high": lambda x: x[0]//2,
                "low": lambda x: x[0]%2, "carrier": lambda x: x[1]}
    bases = list(model.bases(features))
    report = model.compare({x: (features["low"](x), x[1]) for x in states})
    return bases, model.separate((0, "A"), (1, "B")), report


if __name__ == "__main__":
    print(run())
