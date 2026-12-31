# Transform Language

**A language design project for constructing mathematically sufficient representations.**

> A programming language should be able to design representations whose mathematical structure preserves the information required by their permitted transformations, observations, and corrections.

Instead of treating a representation as a fixed input to programming, Transform Language investigates designing representations and operations together: choose the distinctions that matter, express them as mathematical coordinates, and check that the required operations can act on those coordinates without recovering information that has been discarded.

The aim is not simply to express calculations in a different notation. It is to make **representation design itself a programmable operation**. A useful representation can turn a calculation into a local transformation, support composition without replaying the original history, or make an invalid operation visible before it is used.

## One principle, several mathematical settings

Each example asks which distinctions have to survive for a particular operational contract. The mathematics differs; the design question does not.

| Example | Representation and supported operations | Why the contract matters |
|---|---|---|
| [Relational words](REPRESENTATION.md#experiment-001-relational-words) | Sets of signs in named coordinate axes; converse, rotation, composition and meet | Sign information supports these relation operations but cannot recover exact distances. |
| [Contact transformations](contact/README.md) | Displacement, heading and contact count; composition and phase calculation | Phase alone cannot recover full motion or the original path. |
| [Connectivity summaries](MACHINE.md) | Boundary connectivity; composition of summaries | Equal current connectivity need not support the same later edits or repairs. |
| [Quadratic arithmetic](quadratic/README.md) | Exact coefficient coordinates with defining algebraic laws; multiplication, conjugation and norms | The arithmetic depends on the defining relations, not merely the shape of the coefficient array. |
| [Diagnostic partitions](DIAGNOSTIC-PARTITIONS.md) | Classes of states under specified observations and actions; refinement | A later permitted operation can expose a distinction missing from a current summary. |

These are complementary experiments in representation design, not five interchangeable implementations of one universal algebra.

## Theory and implementation

**The theory** concerns transformationally sufficient representations. Two source states may share a represented state only if the required observations agree and every permitted action has the same observable outcome (including rejection) and leads to equivalent represented states. For a closed deterministic model, this condition also guarantees agreement under every finite sequence of those actions. Corrections have to be included in the contract when required. A newly required operation may invalidate a previously valid representation; already discarded information is not automatically recoverable. See [representation contracts](REPRESENTATION.md) for the typed formulation and its assumptions.

**The implementation** is an experimental language vocabulary embedded in Python, together with domain-specific interpreters and a finite construction and checking system. [Checked views](checked_views/README.md) implements the shared design cycle of declaring a representation, specifying its observations and transformations, composing operations, checking sufficiency, and refining failed representations. The [replayable finite construction format](lab/README.md#store-inspect-and-reuse) also records and rebuilds selected declarations and operations as data.

It is not yet a general-purpose programming language, a common runtime for all the domain examples, or an automatic theorem prover. The finite checker establishes sufficiency over the supplied population and declared deterministic operations, not over an arbitrary mathematical domain. The specialized algebras and interpreters remain independent; the checked-view vocabulary is the first shared implementation of the design methodology.

## A small language in action

From a local checkout, run this example with Python 3.10 or newer. It demonstrates the complete design cycle with the standard library.

```python
from checked_views import Axis, Failure, View, sequence, traverse

# Declare the representation and its observable property.
states = range(8)
grid = View(states, (Axis("row", "space"), Axis("column", "space")),
            lambda i: divmod(i, 4))
column = grid.project("column")
observe = lambda i: i % 4

# Declare permitted transformations and compose them.
step = traverse(states, cyclic=True)
moves = {"step": step, "twice": sequence(step, step)}

# Check whether the smaller representation is sufficient.
checked = column.check(observe, moves)
if isinstance(checked, Failure):
    raise ValueError(checked)
print(checked.step((3,), "twice"))  # ((True, True), (1,))

# Change the contract: no wraparound at the end.
step = traverse(states, cyclic=False)
moves = {"step": step, "twice": sequence(step, step)}
failure = column.check(observe, moves)
if not isinstance(failure, Failure):
    raise ValueError("Expected a counterexample")
print(failure.left, failure.right)  # 2 6
print(column.distinguish(0, 4, observe, moves))  # ('twice', 'twice')

# Construct the missing context from the retained source states.
fixed = column.refine(Axis("end", "context"), observe, moves)
checked = fixed.check(observe, moves)
if isinstance(checked, Failure):
    raise ValueError(checked)
print(checked.step(fixed.codes[7], "step"))  # (False, (3, 1))
```

With wraparound, the column alone carries enough information. Without wraparound, states 2 and 6 share a column but disagree on what happens when stepping twice. States 0 and 4 can also be distinguished by the displayed two-operation trace: one reaches the end and refuses, the other does not. The missing operational dimension is discovered by refinement. This works because the source population remains available; a column number alone could not recreate the row.

This is the common programming pattern: **declare → compose → check → diagnose → refine → reuse**. The checker compiles a sufficient view into a table of represented transitions, without needing the original source states when executing that table.

## Development direction

The existing Python vocabulary and finite replay format demonstrate the core workflow on bounded models. The next implementation milestone is a reusable contract interface that connects the mathematical constructors and the checked views: construct a representation, attach its observations and legal operations, compose and check them, and carry that checked contract into another construction. Demonstrate the same workflow in at least two different mathematical domains without rewriting the checking machinery. Investigate how finite distinctions can be explained by general mathematical rules rather than only by class labels. A new parser or a universal runtime is not a prerequisite.

Measure the cost of construction, conversion, validation and execution against conventional alternatives. Mathematical sufficiency alone does not imply a speed advantage, minimal storage, security authorization or historical interpretation.

## Your first word

Walk around a hexagon. You return to the same corner, but a mark on a coupled gear has moved. Can you work out where it is without replaying the walk? In Transform Language, two letters carry enough information to calculate the gear phase. Adding the letters place by place combines the gear-phase summaries of two walks. Their full geometric motions also depend on displacement and the frame in which each walk starts.

From the repository root, run the following with Python 3.10 or newer. The core examples use the standard library.

```sh
python3 -m contact.first_word
```

Enter **6** for one lap. The display goes from **Ap** to **Aq**. Repeat until you have made five laps. Press **0** to reset, or press Enter alone for one side.

| Place | Alphabet and assignment | Advance by one side |
|---|---|---|
| Carrier heading | A–F mean 0–5 sixth-turns | Add one modulo six |
| Contact count | p–t mean 0–4 | Add one modulo five |

In this ideal coupling, picture the gear face divided into 30 ticks. Each sixth-turn of the carrier heading contributes 5 ticks, and each contact contributes 6. Read the two letter values as `h` and `k`. The [gear calculation](contact/first_word.py) is **(5h + 6k) mod 30**. “Mod 30” wraps the answer around the dial.

- After one side, **Bq** means (1, 1). The mark is at 5 + 6 = **11 ticks**.
- After one lap, **Aq** means (0, 1). The heading has reset, yet the mark is **6 ticks** from home.
- After five laps, **Ap** means (0, 0). The mark is home. The word alone cannot tell five laps from no walk at all.

Open the [contact diagram](contact/index.html) from a local checkout. Compare the gear mark at 0, 6 and 30 contacts. [Why two letters?](REPRESENTATION.md) explains how a single dial can hold the same information and still make different patterns easier to see.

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

## Where to go next

- [Checked views](checked_views/README.md) develops the construction vocabulary with runnable examples; try `python3 -m lab.walk` for a short standalone walkthrough.
- [Design](DESIGN.md) explains how to invent a word, choose its operations and look for geometric structure.
- [Representation contracts](REPRESENTATION.md) gives the precise tests for preserving answers, actions and corrections.
- [Research](RESEARCH.md) connects the examples to published mathematics and identifies open questions.
- [Performance](PERFORMANCE.md) compares costs, including cases where conventional methods win.
- [Development](DEVELOPMENT.md) explains how to verify the implementations. The [source gallery](history/README.md) and [recorded comparisons](studies/README.md) are optional archives with separate requirements.
- [Quadratic arithmetic](quadratic/README.md) compares exact coefficient grids with polynomial expansion and tests when a conjugate product is rational.
- [Prime splitting](followup/README.md) builds field fingerprints and shows what is lost by evaluating before composition.
