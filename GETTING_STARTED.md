# Getting started

[Home](README.md) · [Concepts](CONCEPTS.md) · [Transformations](TRANSFORMATIONS.md)

Use Python 3.10 or newer. The examples below run from the full repository checkout and need only the standard library. No language installation or abstract algebra prerequisite is required. The standalone finite lab distribution has its own [instructions](lab/README.md); it does not include every domain demonstration.

## 1. Walk around a hexagon

### Define the alphabets and read the word

A walker begins at a vertex facing east. A heading changes by 60 degrees after each side. The contact counter advances once per side. These are two separate clocks, not a single decimal number.

```text
Heading:  A → B → C → D → E → F → A     (six directions)
          0   1   2   3   4   5
Contacts: p → q → r → s → t → p         (five counter states)
          0   1   2   3   4
```

A word has one position from each alphabet. `Ap` is the initial state, `Bq` is one side later. The code does not attach a meaning to the glyph B by itself: it is the second symbol of the heading alphabet in this example.

### Apply motion and read the result

Open [the contact diagram](contact/index.html) from a local checkout. The moving triangle uses a geometric contact model; the gear inset is a separate ideal coupling. The two-letter word records the latter's phase and the two residues, not the complete pose.

```sh
python3 -m contact.first_word
```

Enter **3** twice. The first three contacts produce `Ds` (heading value 3, contact-count value 3). To combine two copies, add values in the corresponding positions, wrapping each clock:

- Heading: 3 + 3 = 6, which wraps to 0, or A.
- Count: 3 + 3 = 6, which wraps to 1, or q.
- Result: `Aq` (one complete lap).

The dial has 30 ticks. Each unit of heading contributes five ticks, each unit of count contributes six. Divide by 30 and keep the remainder (written “mod 30”). The half-lap gear value is 33 mod 30 = 3; the full-lap gear value is 6. After five laps both letters are back at `Ap`. Press **0** to reset and **q** to quit.

### Compose, verify and understand the limits

```python
from contact.first_word import encode, combine, phase
from contact.rolling import word, join, read

source = word([1] * 3)
half = encode(source)
full = combine(half, half)
direct = join(source, source)
assert half == "Ds" and full == "Aq"
assert full == encode(direct)
assert phase(full) == read(direct)[-1] == 6
assert encode(word([1] * 30)) == encode(word([])) == "Ap"
print(half, full, phase(full))
```

Expected output: `Ds Aq 6`.

The full motion word retains displacement, lifted heading and number of contacts. Joining full motions rotates the second displacement into the first motion's frame. Combining gear summaries adds their two residues instead. You don't need to replay all contacts when both summaries already exist. You cannot reconstruct the path or the count before wrapping, however. The complete phase calculation can also be represented by a single 30-tick dial, so two letters are not inherently smaller or faster. The usefulness is in exposing two separate periods and making their composition explicit.

For details see [geometry](GEOMETRY.md), [representation contracts](REPRESENTATION.md) and the [contact implementation](contact/README.md).

## 2. Check and refine a representation

Here we ask whether a smaller representation remains adequate if a future operation changes. Run the following as one Python example. It is a bounded model of eight sites arranged in two rows of four, first treated as a cycle.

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

This demonstration retains the source population so that a missing distinction can be constructed; it does not recover lost history from a compiled summary alone. The [checked views guide](checked_views/README.md) explains further constructors and how to translate between independently constructed views.

## 3. Save and reuse a construction

Run `python3 -m lab.walk` for the finite replay walkthrough. Then see the [lab guide](lab/README.md#store-inspect-and-reuse) for storing, replaying and rebuilding finite contracts as data. The packet format does not load arbitrary Python as executable code.

For other runnable examples, choose a problem from [Experiments](EXPERIMENTS.md). For the full regression suite, see [Development](DEVELOPMENT.md).
