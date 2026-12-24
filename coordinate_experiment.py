"""Finite controls for Cartesian representations after an integer basis change."""

from itertools import product
from json import dumps

IDENTITY = (1, 0, 0, 1)
DRIFT_RESIDUAL = (1, 0, -1, 1)
SUM_DIFFERENCE = (1, 1, 1, -1)


def determinant(matrix):
    a, b, c, d = matrix
    return a * d - b * c


def encode(matrix, point):
    a, b, c, d = matrix
    x, y = point
    return a * x + b * y, c * x + d * y


def decode(matrix, point):
    """Return the original integer point, or None outside the image lattice."""
    a, b, c, d = matrix
    u, v = point
    det = determinant(matrix)
    x, y = d * u - b * v, a * v - c * u
    if x % det or y % det:
        return None
    return x // det, y // det


def inspect(points, matrix):
    image = {encode(matrix, point) for point in points}
    axes = [sorted({point[i] for point in image}) for i in range(2)]
    candidates = set(product(*axes))
    decoded = {point for address in candidates if (point := decode(matrix, address)) is not None}
    if {decode(matrix, point) for point in image} != points:
        raise ValueError("coordinate round trip failed")
    if not points <= decoded:
        raise ValueError("candidate set lost input points")
    return {
        "basis": matrix,
        "marginal_sizes": list(map(len, axes)),
        "cartesian_candidates": len(candidates),
        "off_lattice": len(candidates) - len(decoded),
        "false_positives_after_lattice_check": len(decoded - points),
    }


def finite_cases(radius=2, coefficient_bound=2):
    span = range(-radius, radius + 1)
    points = set(product(span, repeat=2))
    cases = {
        "independent": points,
        "shared_drift_with_residual": {(x, x + delta) for x in span for delta in (-1, 0, 1)},
        "diamond": {(x, y) for x, y in points if abs(x) + abs(y) <= radius},
        "crossed_diagonals": {(x, y) for x, y in points if x == y or x == -y},
    }
    coefficients = range(-coefficient_bound, coefficient_bound + 1)
    unimodular = [m for m in product(coefficients, repeat=4) if abs(determinant(m)) == 1]
    results = {}
    for label, support in cases.items():
        scored = [inspect(support, matrix) for matrix in unimodular]
        candidate = min(scored, key=lambda row: row["false_positives_after_lattice_check"])
        results[label] = {
            "support": len(support),
            "original": inspect(support, IDENTITY),
            "drift_residual": inspect(support, DRIFT_RESIDUAL),
            "sum_difference": inspect(support, SUM_DIFFERENCE),
            "minimum_unimodular_false_positives": candidate["false_positives_after_lattice_check"],
        }

    # Common drift commutes with encoding and updates only one new coordinate.
    for point in cases["shared_drift_with_residual"]:
        u, v = encode(DRIFT_RESIDUAL, point)
        if encode(DRIFT_RESIDUAL, (point[0] + 1, point[1] + 1)) != (u + 1, v):
            raise ValueError("drift failed to commute")
    return {"radius": radius, "coefficient_bound": coefficient_bound,
            "unimodular_bases": len(unimodular), "cases": results}


def mixed_radix_crossed_diagonals(radius):
    span = range(-radius, radius + 1)
    points = {(x, y) for x in span for y in (x, -x)}
    radix = 2 * radius + 1
    return inspect(points, (radix, 1, 0, 1))


if __name__ == "__main__":
    print(dumps({**finite_cases(), "mixed_radix_crossed_diagonals": {
        radius: mixed_radix_crossed_diagonals(radius) for radius in range(1, 9)
    }}, indent=2))
