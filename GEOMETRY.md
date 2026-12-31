# Geometry

[Home](README.md) · [Getting started](GETTING_STARTED.md) · [Concepts](CONCEPTS.md)

Geometry in Transform Language is a way to choose meaningful representations and lawful transformations. Drawing a word as a shape does not by itself give it new mathematical operations. Specify the address map, relationships, boundary behavior and interpretation.

## Relative position

The order-word implementation uses three places for X, Y and Z. Each holds a set of possible signs for the difference of the two points. `lee` means that A is to the smaller-X side of B with equal Y and Z. Exchanging A with B gives `gee`; rotating about Z can change which axis carries the order. Many distinct point pairs have the same word, so exact lengths are not recoverable.

The [relational algebra](REPRESENTATION.md#experiment-001-relational-words) gives all eight letters, their normalization, signed axis permutations and composition rules.

## Contact motion and cyclic coordinates

The [contact demonstration](contact/README.md) represents a lifted walk by displacement, heading and contact count. On joining segments, rotate the second displacement into the first segment's frame. The smaller two-clock word in [the worked example](GETTING_STARTED.md#1-walk-around-a-hexagon) carries just the heading and count residues needed for the ideal dial. It cannot reconstruct the full walk.

A cyclic direction is not a Cartesian position. A closed path wraps at its end; an open path refuses that step. A coordinate transported into a new shape may retain the original traversal, but this does not license all adjacencies of the new shape. The [cyclic instrument](checked_views/README.md#build-a-cyclic-instrument-from-algebra) constructs an eight-phase orbit from an algebraic root, readdresses it on a grid and transports its payload. The cube example in that guide compares the transported cycle with extra cube edges.

## Coordinate choice

Two variables can appear correlated in one basis and independently bounded in another. The [coordinate experiment](COORDINATE-EXPERIMENT.md) uses the example of shared drift: replacing (x,y) by (x,y−x) isolates the relative component. A different operation may be cheaper in the original coordinates.

Not every Cartesian product of projected coordinate values denotes a valid point. The same-parity constraint in the integer diamond example survives as an additional lattice rule. Independent axes are a proposal to check, not an assumption.

## Geometric and algebraic dimensions

The word “axis” can describe a spatial coordinate, a cyclic phase, or a coefficient index for an algebraic generator. In the [quadratic representation](quadratic/README.md), four cells describe coefficients on 1, a, b and ab, where a²=2 and b²=3. Their multiplication law comes from those relations. Displaying the coefficients in a square does not impose planar rotation or a Clifford product. The mathematical laws, not the drawing alone, make the representation useful.
