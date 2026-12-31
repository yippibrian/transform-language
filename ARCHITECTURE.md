# Architecture and implementation scope

[Home](README.md) · [Concepts](CONCEPTS.md) · [Experiments](EXPERIMENTS.md)

The project implements several domain algebras and a small shared vocabulary for finite representation construction. The following map separates what exists today from the goal of integrating these facilities.

```mermaid
flowchart TD
   subgraph Domains["Independent mathematical implementations"]
      R["transform_language.py / typed_relations.py"]
      M["contact / contexts / cyclic"]
      S["machine.py / panels.py"]
      A["quadratic / followup / checked_views.algebra"]
   end
   U["Caller declares finite states, observations and actions"] --> V["checked_views: View and constructors"]
   V --> C["finite checker and refinement"]
   C -->|"sufficient"| T["Table: outcomes and successor keys"]
   C -->|"insufficient"| F["Failure / distinguishing trace"]
   F --> V
   L["lab: finite/1 data recipes"] --> V
   Domains -.->|"explicit adaptation by caller"| U
```

This is a responsibility map, not a claim that all the modules call the checker. Most domain examples run independently. A caller can supply their operations to the finite checker where the population and contract can be made explicit.

| Area | Source | Responsibility |
|---|---|---|
| Relation algebra | [transform_language.py](transform_language.py), [typed_relations.py](typed_relations.py) | Exact Cartesian sign relations and separate typed relational rules |
| Geometric and contextual models | [contact](contact/README.md), [contexts](contexts/README.md), [cyclic](cyclic/README.md) | Motion composition, bounded descriptor interpretation and path deletion |
| Persistent connectivity | [machine.py](machine.py), [panels.py](panels.py) | Composable four-port summaries, SQLite-backed tree and bounded repair |
| Exact algebra | [quadratic](quadratic/README.md), [followup](followup/README.md), [checked_views/algebra.py](checked_views/algebra.py) | Rational coefficient arithmetic, square-class fingerprints and formal towers |
| Representation construction | [checked_views/construct.py](checked_views/construct.py) | Named axes and keys, readdressing, projection, extension, refinement, translation |
| Checking and execution | [checked_views/model.py](checked_views/model.py), [checked_views/finite.py](checked_views/finite.py) | Compare observations and transitions; build tables, find distinguishing sequences and reusable actions |
| Diagnostic studies | [diagnostic_partitions.py](diagnostic_partitions.py) | Separate finite-state minimization experiments and diagnostic fixtures |
| Finite replay | [lab](lab/README.md) | Data-only recipes, checked replay, catalog and reproducible standalone exports |

## The finite design and execution boundary

`View` retains the source states and keys during design. An observation and action map are supplied to `View.check`. Each action must return a visible outcome and next source state in the model. The checker compares all source states sharing a key and either returns a `Failure` with disputed outcomes or a `Table` with observations and transitions on represented keys. That table does not need source states for execution. If the contract changes, recheck against the source states; the table alone may not permit refinement.

`lab` records selected finite source declarations and transformations in a bounded JSON format (`finite/1`). It verifies and replays recipes rather than deserializing arbitrary Python callbacks. It is a portable *finite construction format*, not a universal language grammar. See [lab instructions](lab/README.md) and [export.py](lab/export.py) for the actual distribution boundary. Python remains the host for domain implementations.

## Development direction

The next milestone is a reusable contract interface connecting mathematical constructors and views: construct a representation, attach observations and legal actions, compose and check, and carry the checked contract into another construction. Demonstrate that workflow across domains without rewriting the checking machinery.

The current system does not infer arbitrary symbolic formulas from finite partitions, prove general theorems, enforce external authority, or compile a general-purpose source language. Finite checks require a complete supplied population and deterministic trusted operations. Compare against ordinary representations and algorithms; measure setup and maintenance as well as execution. See [research](RESEARCH.md) and [performance](PERFORMANCE.md).
