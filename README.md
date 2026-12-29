# Transform Language

Can the spelling of a word help you solve a problem? In Transform Language, a letter can name a direction, a turn or a relation between points. The alphabet gives each letter a stable identity and a numerical meaning. How you arrange the letters determines what you can compute by reading, combining or changing them.

Try a walk around a hexagon. You come back to your starting corner, but a mark on a coupled gear has moved. Two letters explain why. The same design question appears in a network when a broken edge leaves today's answer unchanged but affects the next repair.

This is an experimental language and representation design project. The examples are independent programs with different alphabets and rules. They explore computation, composition, discovery, verification and correction without assuming a universal interpreter.

## Your first word

From the repository root, run the following with Python 3.10 or newer. The core examples use the standard library.

```sh
python3 -m contact.first_word
```

Enter **6** for one lap. The display goes from **Ap** to **Aq**. Repeat until you have made five laps. Press **0** to reset, or press Enter alone for one side.

| Place | Alphabet and assignment | Advance by one side |
|---|---|---|
| Heading | A–F mean 0–5 sixth-turns | Add one modulo six |
| Contact count | p–t mean 0–4 | Add one modulo five |

Six steps bring the first letter back to A and move the second one step past p. Thirty steps restore both. The word now looks exactly like a reset. To tell those histories apart you would need to keep something else, such as a lap counter.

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

## Try the connectivity machine

If you already initialized the database above, skip the first command. Otherwise use a fresh filename.

```sh
python3 machine.py network.sqlite init 8
python3 machine.py network.sqlite edit 0 '[[0,4],[4,2],[1,3]]'
python3 machine.py network.sqlite edit 0 '[[1,3]]'
python3 machine.py network.sqlite ask 0 2
python3 machine.py network.sqlite audit
```

The first replacement changes a path while preserving connectivity. Only one summary is recomputed. The second cuts a track, recomputing four summaries. The last query reports disconnected. Try replacing leaf 0 with `[[0,2],[1,3]]` to restore service.

## Where to go next

- [Design](DESIGN.md) explains how to invent a word, choose its operations and look for geometric structure.
- [Representation contracts](REPRESENTATION.md) gives the precise tests for preserving answers, actions and corrections. Start with [relational words](REPRESENTATION.md#experiment-001-relational-words) to rotate a three-letter spatial description.
- [Research](RESEARCH.md) connects the examples to published mathematics and identifies open questions.
- [Performance](PERFORMANCE.md) compares costs, including cases where conventional methods win.
- [Development](DEVELOPMENT.md) explains how to verify the implementations. The [source gallery](history/README.md) and [recorded comparisons](studies/README.md) are optional archives with separate requirements.
