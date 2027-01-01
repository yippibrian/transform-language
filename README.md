# Transform Language

[Representation lifecycle](LIFECYCLE.md) connects alternative selection, contract changes, refinement, coarsening, verified migration and typed communication. Run `python3 -m lab.evolution` from the repository root for two worked systems.

**An experimental programming model for making representation design a first-class computational activity.**

Can software reason about its own mathematical representations, determine which information a transformation loses, and automatically establish whether subsequent operations remain valid?

Transform Language investigates this question through **representation contracts**: describe the information and relationships that matter, declare the permitted operations and observations, then construct and check a representation against those requirements. The goal is not simply to express mathematics in another notation, but to help software discover, verify and reuse useful ways of representing information.

The current implementation is a set of Python-hosted mathematical models, finite representation constructors and executable checkers. It demonstrates parts of this programming model; it is not yet a general-purpose language or a system that can automatically discover arbitrary mathematical representations.

## What are you actually looking at?

Many Transform Language examples represent information using structured words. A word is an ordered collection of symbols whose meanings and legal operations are defined by their mathematical context. Different positions can use different alphabets: one letter could identify one of six directions, while the next identifies one of five counter states.

Transforming a word means applying a rule to its represented relationships, coordinates or state, not merely editing its characters. A suitable word can carry enough information to compose movements, calculate a result or update a summary without reconstructing the original objects.

A suitable representation can make computational information available without replaying the operations that produced it. For instance, two letters can encode the phase of a gear during a walk around a hexagon. Three sides give `Ds`; another three sides give `Ds` again. Combining them gives `Aq`, the word for one complete lap.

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

Each heading unit contributes five ticks and each count unit contributes six, wrapping at 30. For heading residue `h` and count residue `k`, the gear phase is `(5*h + 6*k) mod 30`. Thus `Aq` retains the gear phase even though the heading has returned home.

Try it from a local checkout (Python 3.10 or newer; standard library only):

```python
from contact.first_word import encode, combine, phase
from contact.rolling import word

half = encode(word([1] * 3))   # walk three sides
lap = combine(half, half)      # combine the two summaries
print(half, lap, phase(lap))   # Ds Aq 6
```

The combination uses just two wrapped additions, regardless of the original walk lengths once the summaries are available. The word preserves heading residue, contact-count residue and the gear phase; it does **not** preserve exact displacement, lifted turns or the full path. Zero sides and 30 sides have the same word. This loss is deliberate for the gear-phase contract, but would be unacceptable if a later operation needed the exact contact count. The two residues and one packed gear tick also contain equivalent information; the two-letter notation is not inherently more compact or faster. The ideal gear model is separate from the contact geometry.

Follow the [complete worked example](GETTING_STARTED.md#1-walk-around-a-hexagon) or try `python3 -m contact.first_word`. Open the [interactive diagram](contact/index.html) locally to see the geometric contact motion and ideal gear dial.

## Three connected ideas

| Idea | What it means in practice |
|---|---|
| **Computation through representation** | Choose a mathematical structure that already carries the information an operation needs, as in the gear example. |
| **Compositional computation** | Summarize parts of a computation so their summaries can be combined without replaying every constituent operation. |
| **Representation contracts** | Check whether a proposed summary preserves the answers, acceptance and rejection behavior, and successor states required by the intended operations. |

If `A` and `B` are compatible sequences, a compositional summary `S` should satisfy `S(A followed by B) = combine(S(A), S(B))`. When there is an associative combination, a tree of summaries can help maintain the result after an edit. The [synchronized-selector example](SYNCHRONIZED-SELECTORS.md) retains a row for each possible starting phase pair, so an earlier edit can change which row a later run uses without requiring the unchanged run to be recompiled. These are established compositional techniques; the representation contract identifies when they are valid and what the summary must retain.

All three ideas address the same question: what information does a computation need now and in its permitted future? A correct answer to today's query is not necessarily enough to support tomorrow's update.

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

The project currently includes a relational-word algebra, specialized mathematical interpreters, exact coefficient arithmetic, and a Python vocabulary for constructing and checking finite views. A data-only replay format records selected finite constructions. These are working implementations of parts of the theory, not one general-purpose language, a universal symbolic algebra, or automatic proof of arbitrary mathematical laws.

For a complete supplied finite population and trusted deterministic operations, the checker can already return a counterexample when a representation loses a distinction needed by its contract. It can construct a sufficient finite refinement when the original states are available. Discovering efficient general formulas, deriving contracts from arbitrary programs, and knowing which representations to propose without a supplied finite model remain research questions. [Four capabilities](ARCHITECTURE.md#four-capabilities-in-the-design-workflow) distinguish verification, diagnosis, refinement and discovery. [Guarantees and evidence](REPRESENTATION.md#what-is-guaranteed-and-how) separate what a representation preserves from how that claim is established.

## A small language in action

The [checked-view example](GETTING_STARTED.md#2-check-and-refine-a-representation) constructs a grid, projects it to a single coordinate, specifies a step and a composed step, checks whether the projection works, then exposes and repairs a failure when wraparound is removed. This is the reusable design cycle: **declare, compose, check, diagnose, refine, reuse**.

A representation may also be joined with another view of the same population, or extended with a coordinate derived from its existing keys. A derived coordinate cannot restore a distinction already lost; a join with retained source information may. See [add or recover a distinction](checked_views/README.md#add-or-recover-a-distinction) for an executable example. Software can reason about the representation in this bounded setting, rather than merely trusting that the data structure chosen by its programmer is adequate.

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

The next milestone is to demonstrate a reusable contract interface connecting mathematical constructors and checked views across domains, rather than a new parser for its own sake. The goal is for programmers to declare what must remain observable, what transformations are permitted, and which edits or reconstructions are required; the system should help construct and verify a suitable representation and diagnose changes that invalidate it.

Evaluate the approach on [three practical research directions](RESEARCH.md#practical-evaluation): dynamic graph updates, incremental computation and geometric transformations. The experiments should show whether the same representation-design workflow makes new problems easier to implement, validate or maintain compared with strong conventional alternatives. General usefulness and performance remain unproven.

See [architecture and scope](ARCHITECTURE.md#development-direction). Security enforcement, historical interpretation and general mathematical explanation remain separate questions.
