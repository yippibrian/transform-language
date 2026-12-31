# Transform Language

**An experimental symbolic language and representation-design project.**

## What are you actually looking at?

Transform Language represents information using structured words. A word is an ordered collection of symbols whose meanings and legal operations are defined by their mathematical context. Different positions can use different alphabets: one letter could identify one of six directions, while the next identifies one of five counter states.

Transforming a word means applying a rule to its represented relationships, coordinates or state, not merely editing its characters. A suitable word can carry enough information to compose movements, calculate a result or update a summary without reconstructing the original objects.

For instance, two letters can encode the phase of a gear during a walk around a hexagon. Three sides give `Ds`; another three sides give `Ds` again. Combining them gives `Aq`, the word for one complete lap.

## Your first word

Imagine a walker turning one sixth of a rotation at each corner and a mark on a coupled 30-tick dial. The word has two independent positions:

| Position | Alphabet (in order) | Meaning |
|---|---|---|
| First | `A B C D E F` | Heading, in sixth-turns |
| Second | `p q r s t` | Contact count, wrapping after five |

The first symbol in each alphabet has value zero. To advance one side, move each letter to the next symbol in its own alphabet, wrapping to its beginning when necessary.

| Sides walked | Word | Heading | Gear tick |
|---:|---|---|---:|
| 0 | Ap | A (home) | 0 |
| 1 | Bq | B | 11 |
| 3 | Ds | D | 3 |
| 6 | Aq | A (home) | 6 |
| 30 | Ap | A (home) | 0 |

Each heading unit contributes five ticks and each count unit contributes six, wrapping at 30. Thus `Aq` retains the gear phase even though the heading has returned home.

Try it from a local checkout (Python 3.10 or newer; standard library only):

```python
from contact.first_word import encode, combine, phase
from contact.rolling import word

half = encode(word([1] * 3))   # walk three sides
lap = combine(half, half)      # combine the two summaries
print(half, lap, phase(lap))   # Ds Aq 6
```

The combination uses just two wrapped additions, regardless of the original walk lengths once the summaries are available. The word preserves heading residue, contact-count residue and the gear phase; it does **not** preserve exact displacement, lifted turns or the full path. Zero sides and 30 sides have the same word. The ideal gear model is separate from the contact geometry.

Follow the [complete worked example](GETTING_STARTED.md#1-walk-around-a-hexagon) or try `python3 -m contact.first_word`. Open the [interactive diagram](contact/index.html) locally to see the geometric contact motion and ideal gear dial.

## How the pieces fit together

```mermaid
flowchart TD
    A["Alphabets: symbols and meanings"] --> W["Words: ordered symbolic coordinates"]
    W --> R["Representation: interpretation and valid states"]
    C["Context: domains, rules and observations"] --> R
    R --> T["Transformations: permitted operations and composition"]
    T --> O["Results: new words, observations or rejection"]
    R --> V["Check sufficiency against source states"]
    T --> V
    V -->|"valid"| O
    V -->|"counterexample"| F["Refine representation or change the contract"]
    F --> R
```

This is the conceptual design cycle, not a single parser or module pipeline. The current domain examples choose different mathematical structures and implement their own rules. The finite checker provides a shared method to examine their representations. Read [the architecture](ARCHITECTURE.md) for the actual module boundaries.

## Theory and implementation

> A programming language should be able to design representations whose mathematical structure preserves the information required by their permitted transformations, observations, and corrections.

This is the unifying research thesis. A representation is sufficient for a contract if equivalent represented states produce the same declared observations, action outcomes (including rejection) and successor representations. On a closed deterministic model this gives agreement for every finite permitted composition. See [representation contracts](REPRESENTATION.md) for the typed conditions.

The project currently includes a three-letter relational algebra, specialized mathematical interpreters, exact coefficient arithmetic, and a Python vocabulary for constructing and checking finite views. A data-only replay format records selected finite constructions. These are working implementations of parts of the theory, not one general-purpose language, a universal symbolic algebra, or automatic proof of arbitrary mathematical laws.

## A small language in action

The [checked-view example](GETTING_STARTED.md#2-check-and-refine-a-representation) constructs a grid, projects it to a single coordinate, specifies a step and a composed step, checks whether the projection works, then exposes and repairs a failure when wraparound is removed. This is the reusable design cycle: **declare, compose, check, diagnose, refine, reuse**.

## What makes this approach different?

These are differences in design emphasis, not restrictions of conventional programming languages, which can implement the same mathematics.

| Conventional starting point | Transform Language research direction |
|---|---|
| A string or tuple stores symbols or values | Give each position a domain, interpretation and legal operations |
| A numeral uses a chosen radix | Combine coordinates with different alphabet sizes, not necessarily positional digits of one number |
| Geometry is expressed with numerical coordinates | Also express relative order, orientation and motion as structured symbols |
| Functions manipulate stored values | Construct representations that support the required operations directly |
| Updates recompute a result or maintain a cache | Identify what a compositional summary must retain to remain correct under stipulated edits |

Neither mathematical sufficiency nor fewer represented states guarantees lower cost. Compare construction, conversion, execution, validation and maintenance with direct alternatives.

## Where to go next

| Read | Purpose |
|---|---|
| [Getting started](GETTING_STARTED.md) | Run a complete geometric example, then build and check a representation |
| [Concepts](CONCEPTS.md) | Alphabets, words, axes, contexts, interpretations and contracts |
| [Transformations](TRANSFORMATIONS.md) | Composition, readdressing, projection, refinement and algebraic laws |
| [Geometry](GEOMETRY.md) | Relational words, contact motion and coordinate geometry |
| [Architecture](ARCHITECTURE.md) | Actual implementation layers and module responsibilities |
| [Experiments](EXPERIMENTS.md) | Runnable investigations, results and conventional comparisons |
| [Research](RESEARCH.md) | Open questions, mathematics and references |
| [Development](DEVELOPMENT.md) | Verify and contribute to the implementation |

## Start with motion

The [experiment guide](EXPERIMENTS.md#start-with-motion) lists the contact, context, cyclic path and connectivity demonstrations with commands and what to observe.

## Beyond motion

The [other experiments](EXPERIMENTS.md#beyond-motion) include relational inference, compositional summaries, quadratic arithmetic and prime splitting. The [design guide](DESIGN.md) and [representation contracts](REPRESENTATION.md) develop the underlying theory.

## Development direction

The next milestone is a reusable contract interface connecting mathematical constructors and checked views across domains, rather than a new parser for its own sake. The existing finite vocabulary and replay format implement the core design workflow within bounded models. See [architecture and scope](ARCHITECTURE.md#development-direction). Performance, security enforcement, historical interpretation and general mathematical explanation remain separate questions.
