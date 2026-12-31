# Experiments and mathematical demonstrations

[Home](README.md) · [Getting started](GETTING_STARTED.md) · [Architecture](ARCHITECTURE.md)

These are complementary research demonstrations, not interchangeable implementations of one universal algebra. Use the stated domain contracts. Different representations may preserve different operations, and negative comparisons are results too.

## Start with motion

Try any row independently. The first three links also have an interactive page you can open locally.

| Explore | Run from this directory | What to look for |
|---|---|---|
| [Contact](contact/README.md) · [diagram](contact/index.html) | `python3 -m contact` | Compare a triangle rolling inside and outside a hexagon. Which turns disappear from its final pose? |
| [Contexts](contexts/README.md) · [diagram](contexts/index.html) | `python3 -m contexts` | Reuse atom 5 as a step, a multiplier and an instruction to build a finer wheel. |
| [Cyclic paths](cyclic/README.md) · [diagram](cyclic/index.html) | `python3 -m cyclic` | Delete an edge and watch two initially equal distance readings separate. |
| [Connectivity](MACHINE.md) | `python3 machine.py network.sqlite init 8` | Create a new SQLite file. Change a route while its endpoints stay connected. |
| [Finite checker](DIAGNOSTIC-PARTITIONS.md) | `python3 -m unittest -v test_diagnostic_partitions.FiniteContracts` | Find a later operation that exposes what a summary forgot. |

The [connectivity walkthrough](MACHINE.md) changes a route without disconnecting its endpoints. How far up the tree of summaries should the correction travel?

## Beyond motion

- [Relational words](REPRESENTATION.md#experiment-001-relational-words) describe where one point lies relative to another. Exchange the points by changing three letters.
- [Generative contexts](contexts/README.md) let a letter change the size of the space in which the next operation takes place.
- [Synchronized selectors](SYNCHRONIZED-SELECTORS.md) summarize a run for every starting phase so that an earlier edit can change which row you use.
- [Changing coordinates](COORDINATE-EXPERIMENT.md) asks when a better choice of axes can make two quantities vary independently.

- [Typed relations](EXPERIMENT-002.md) distinguishes exact Boolean transformations from incomplete path and authority rules.
- [Clocked composition](CLOCKED-COMPOSITION.md) compares direct execution with compact and dense composed maps.
- [Quadratic arithmetic](quadratic/README.md) constructs exact coefficient representations and checks conjugation and norms.
- [Prime splitting](followup/README.md) builds field fingerprints and shows what evaluating or dropping axes forgets.
- [Checked views](checked_views/README.md) constructs and refines finite representations and connects an algebraic rotation to a cyclic instrument.
- [Finite replay](lab/README.md) records reusable construction recipes; try `python3 -m lab.walk`.

## Compare the results

| Domain | What is preserved | What may not survive |
|---|---|---|
| Relational words | Cartesian order relations under declared transformations | Exact distances and joint correlations |
| Contact | Composed full motion or ideal phase, according to the word | Path history; full pose in a phase-only summary |
| Connectivity | Boundary connections in the specified fresh disjoint interiors | Internal graph detail and unsupported named edits |
| Cyclic paths | Stipulated deletions via surviving path words | Arbitrary insertions and weight changes without the authoritative graph |
| Quadratic arithmetic | Exact coefficient calculations under defining laws | Arbitrary algebraic dependence detection |
| Diagnostic partitions | Agreement over the declared finite observations and operations | Operations outside that contract |

Use [Performance](PERFORMANCE.md) for conventional comparisons, including cases where ordinary methods win. See [Research](RESEARCH.md) for open questions and the mathematical background. The [source gallery](history/README.md) and [recorded comparisons](studies/README.md) are optional archives with separate requirements. See [Development](DEVELOPMENT.md) for verification instructions.
