# Transform Language

**How much of a computation can the mathematical structure of its representation carry?**

Walk around a hexagon. You return to the same corner, but a mark on a coupled gear has moved. Can you work out where it is without replaying the walk? In Transform Language, two letters carry enough information to calculate the gear phase. Adding the letters place by place combines the gear-phase summaries of two walks. Their full geometric motions also depend on displacement and the frame in which each walk starts.

Transform Language is an experimental language design project. We design alphabets and operations together so that the spelling of a word can expose a pattern, combine many steps into one calculation or tell us what needs updating after an edit. The examples are independent programs. The longer-term aim is to make designing such representations part of programming.

To design your own representation, start with [checked views](checked_views/README.md).
Build a coordinate map, test a proposed shortcut and find a sequence of operations
that shows exactly when the shortcut fails. Try `python3 -m lab.walk` for a small
runnable example using the standard library.

## Your first word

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

- [Design](DESIGN.md) explains how to invent a word, choose its operations and look for geometric structure.
- [Representation contracts](REPRESENTATION.md) gives the precise tests for preserving answers, actions and corrections.
- [Research](RESEARCH.md) connects the examples to published mathematics and identifies open questions.
- [Performance](PERFORMANCE.md) compares costs, including cases where conventional methods win.
- [Development](DEVELOPMENT.md) explains how to verify the implementations. The [source gallery](history/README.md) and [recorded comparisons](studies/README.md) are optional archives with separate requirements.
- [Quadratic arithmetic](quadratic/README.md) compares exact coefficient grids with polynomial expansion and tests when a conjugate product is rational.
- [Prime splitting](followup/README.md) builds field fingerprints and shows what is lost by evaluating before composition.
