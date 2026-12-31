# Finite recipes in a source checkout

Use Python 3.10+ at the repository root. Start with [checked views](../checked_views/README.md)
for the mathematical interface or [the reference](README.md) for the JSON format.
The checkout uses [named views](views.md) by default.

| Layer | Responsibility |
|---|---|
| checked_views.model | Axis, outcome and successor contracts, a finite table or failure |
| checked_views.finite | Traversal, refinement, symmetry and search over mappings |
| checked_views.construct | Named keys and transformations using those algorithms |
| checked_views.algebra | Exact quadratic relations, witnesses and modular quotients |
| lab.replay | Check dependencies, replay a bounded recipe and expose a valid table |
| lab.catalog | Inspect supported operations and recorded results |

A recipe is data. A failed projection is useful evidence and can be refined.
Only a successful check produces a usable capability. Each derived item records
one parent. A digest detects content changes when checked against a trusted copy.
It does not establish a mathematical claim or authorize execution.

## Build the standalone examples

From a clean checkout, choose a fresh output directory outside the repository.

    python3 -m lab.export ../finite-examples
    python3 -m unittest lab.test_export

This creates two directories and matching ZIPs. The views build uses lab/walk.py
and lab/surface.py. The [mapping build](python.md) installs lab/dicts.py and
lab/plain.py under those same names. Both include the same arithmetic, search,
public checks, finite recipe format and examples. In either extracted directory
follow README.md. The full checkout also includes additional worked examples
in checked_views.instrument.

The exporter lists files explicitly and fixes ZIP metadata and order. Compare
member hashes across platforms. Exact compressed bytes can depend on the Python
and zlib builds. Use LF source checkouts. When updating the API, review both
walkthroughs, the catalog, format version and export list together.
