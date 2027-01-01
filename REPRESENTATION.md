# What can you still do with the word?

[Representation lifecycle](LIFECYCLE.md) connects alternative selection, contract changes, refinement, coarsening, verified migration and typed communication. Run `python3 -m lab.evolution` from the repository root for two worked systems.

Try the [hexagon walk](README.md#your-first-word). The two places are h modulo 6 and k modulo 5. In the ideal coupling the tick is t = 5h + 6k modulo 30. Reduce t modulo 6 to get −h and modulo 5 to get k. These inverse formulas prove that every pair corresponds to exactly one tick. Concatenation adds both residues because the engine adds lifted heading and count, even though it must rotate the second displacement. The phase map therefore respects concatenation. This is an elementary Chinese remainder calculation.

One side advances 11 ticks. Looking only at 0,11,22,3,… obscures the two clocks. Looking only at the letters obscures which marks are neighbors on the follower. In one view a lap visibly leaves the first place fixed. In the other, coprimality of 11 and 30 immediately proves a full orbit. Neither view recovers the path.

## Six different tests

Fix a common population, queries and permitted actions, including failure. Compare which pairs of inputs each view identifies (its kernel). On reachable values equal kernels give mutual decoding by choosing any representative. This says nothing about the cost of finding one.

1. **Answer now.** The requested result must be constant within each class. For the question “home?” ticks 1 and 19 both answer no.
2. **Future actions.** After one side those ticks become 12 and 0. To execute on classes, equal inputs must have equal legality and equivalent outputs for every generator, in every argument position. Induction gives the property for every word. Equality of all future observations is observational equivalence. A representation may retain strictly more. For home queries with arbitrary forward walks, each distinct tick has a distinguishing suffix since 11 is invertible.
3. **Reconstruction.** Name the target. Tick and pair recover each other. Neither recovers lifted spin even on this regular walk. The [coordinate study](COORDINATE-EXPERIMENT.md) separately examines when independent projections admit impossible combinations.
4. **Correction.** Replacing a named entry requires a well-defined repaired result. Two lists (1,2) and (2,1) have sum 3. Set the first to zero and the sums differ. Supplying the old entry changes the contract. [Cyclic repair](cyclic/README.md) also distinguishes restored answers from restored internal state.
5. **Verification.** Name the trusted evidence, fault class and acceptance relation. Decoding a fabricated tick and re-encoding it accepts every substitution. Compare against an independently recorded walk or measured mark. The tests check implementation agreement, not independent physical evidence. [Typed relations](EXPERIMENT-002.md) similarly separates supplied premises from authentication.
6. **Discovery.** Compare search under a fixed vocabulary and budget. A learner allowed single-coordinate equality can express “same heading” with one place test. On a lone tick, equality to one constant cannot select its five possible values. Adding a modular predicate removes that barrier. Conversely a one-tick cyclic successor needs both places to change. This is a language-relative separation, not evidence about people or models.

## What is guaranteed, and how?

State both the property being preserved and the evidence for it. They are separate design decisions, not one scale of completeness.

| Guarantee | Required property |
|---|---|
| Lossless | The representation determines the specified original information. |
| Observational | Every declared observation, including those after permitted operation sequences and relevant definedness or rejection, is determined by the representation. |
| Operational | Each permitted operation has a well-defined represented outcome and successor key, independent of the source representative. |
| Compositional | The declared composition law on representations agrees with source composition in all required argument positions and contexts. |
| Update or correction | A stipulated edit yields its required revised result using retained information and any explicitly permitted supplementary evidence. |
| Verification | A stated fault model, trusted evidence and acceptance relation establish what can actually be checked. |

An observation-only representation can determine all future observations without supporting transitions between its own keys. For example, take a three-state cycle with constant observable output and always-defined steps. A key that records only whether the state is 2 suffices for every observation, but states 0 and 1 share a key and their successors do not. See [the two finite checks](DIAGNOSTIC-PARTITIONS.md#reusable-finite-contracts). A checked operational table is a stronger execution obligation for that contract; it does not imply reconstruction of source states or authorization of external effects.

| Evidence or enforcement | What it establishes |
|---|---|
| Example checked | Selected cases agree; other cases remain untested. |
| Finite exhaustive | All relevant distinctions or transitions in a complete declared finite model have been checked. With the appropriate closure and congruence conditions this can establish agreement for arbitrary finite operation sequences in that model. |
| Algebraically established | A law has a mathematical proof under stated assumptions, which may include unbounded families beyond a finite test population. |
| Runtime enforced | Actual executions are constrained by a specified implementation mechanism; the mechanism and its assumptions need their own evidence. |

These are not a single ascending hierarchy. Runtime enforcement of an incomplete contract does not make its specification correct; a proved law does not guarantee that a particular implementation conforms to it. A bounded exhaustive check is a proof of the checked finite statement, not automatically a general theorem. For each capability document its domain, assumptions, required property, evidence, checks, and what happens when its contract changes.

## Transformational completeness

Use **representational capability** as the broader design question and **transformational completeness** as a contract-relative description, not a new algebra. For a typed object space X, let Φ_X map its objects to represented states. Each declared observation must factor through Φ_X. For a permitted partial transformation T: X → Y, require that Φ_X(x) = Φ_X(x′) implies equal definedness of T, and, when defined,

    Φ_Y(T(x)) = Φ_Y(T(x′)).

Equivalently, the induced operation on represented states is well-defined and commutes with the concrete operation. This may use a different output representation Φ_Y when the space changes. For operations with several inputs, require independence from the representative in every argument position, with any required shared context included in the contract. Distinguish mathematical definedness from external authorization.

A correct answer to a single query need not leave enough information for a later query or action. If the conditions above hold at every reachable typed interface and all declared observations factor there, induction gives operational correctness and persistence for every finite permitted composition. This is the existing congruence argument, not a separate closure assumption. If the contract changes, reassess sufficiency. Inverse, reconstruction, diagnostic and repair operations are covered only when their targets, applicability, references and any permitted supplementary evidence are specified.

The three maintained demonstrations make different parts of that contract visible:

- [Contact](contact/README.md) uses the full displacement, lifted heading and count for motion composition; its smaller phase view has a narrower contract. Exact composition and prefix cancellation do not identify the original contact order.
- [Contexts](contexts/README.md) exposes input and output types: the permanent atom may select an expansion, while exact point transfer depends on both descriptors and may fail. The supplied interpreter fixes the vocabulary.
- [Cyclic](cyclic/README.md) has equal current distances for masks 1127 and 1126, but deletion of 0→1 separates them. Distance answers alone are not an operational congruence for those deletions. The surviving-path word supports the stipulated deletions; the authoritative graph is needed for stronger operations.

For a finite example, the [width-three checks](RESEARCH.md#reading-the-width-three-checks) compare connectivity partitions under serial composition. The 179 observable classes and all 203 partitions both need eight bits as fixed-length ranks. Fewer classes need not save even one bit.

## Exact answers and acceptable choices

For a deterministic observation, compare the entire answers. If the contract includes future operations, compare their applicability and the observations after every allowed sequence. Equality of these behaviors is an equivalence relation. The [finite checker](DIAGNOSTIC-PARTITIONS.md) implements this test on explicit models.

A different question is whether the receiver can choose **any** allowed response. In the [one-shot coordination problem of Abroshan, Gohari and Jaggi, §5.1](https://arxiv.org/pdf/1505.01110#page=6), an input can allow several outputs. A shared message works when its decoded choice is allowed for every input that could have sent it. This is a standard covering problem.

For example, take the relation letters below as sets of possible signs. If asked to report the whole set, `l` and `p` give different answers. If asked to name one sign consistent with the letter, “less” works for both. It would be wrong to infer that the actual sign is known. The task changed. The deterministic checker does not choose among acceptable responses.

## Costs and design implications

Representational economy counts meaningful primitives or expression length under declared conventions. Storage counts actual bits, tags, dictionaries and provenance. The pair takes 3+3 bits in separate fixed fields versus 5 packed, before overhead. Computation counts construction, conversion, composition, lookup and interpretation. Incremental cost includes invalidation, rebuilding and maintaining indexes. A small summary may cost more to build than a direct answer. The [benchmarks](PERFORMANCE.md) retain the slower modular cube and table comparisons. No speed claim follows from this demo.

The [machine](MACHINE.md) seeks composable boundary summaries for connectivity. Spatial words preserve sets of order possibilities. Contact words carry motion. Each has a different proof obligation. A common design question is which differences become visible to the next consumer.

Distinguish **occurrence, value and role**. With lengths (1,2,3,2), exchanging the two 2s preserves the displayed word. Replacing the original second piece by 5 afterwards yields either (1,5,3,2) or (1,2,3,5). Permanent alphabet identity alone cannot address a moving occurrence. Keep a position-to-origin permutation only when the interface needs it. In contrast, the sum over all unordered pair sums equals three times the total, since each slot occurs three times. That query needs no labels. Try the two orders in [the occurrence tests](contact/test_first_word.py).

## Prior work and limits

- [Burris and Sankappanavar, II §§5–6](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf) give the congruence and homomorphism background. Partial actions here explicitly expose definedness.
- [Reynolds on abstraction](https://www.cs.cmu.edu/~crary/819-f09/Reynolds83.pdf) motivates relating implementations through permitted clients. Timing or access to raw storage changes the clients.
- [Blackwell on comparison of experiments](https://celebratio.org/Blackwell_DH/article/26/) gives the broader decision context. Our sufficiency test is deterministic factorization of a specified answer, without a statistical model.
- [Larkin and Simon (1987)](https://mechanism.ucsd.edu/bill/teaching/F12/cs200/Readings/larkin.whyadiagramissometimesworth.1987.pdf) distinguish available information from the search and inference it affords. A later review could ask whether unfamiliar relations are found and transferred with fewer false conjectures under matched time, training, tools and conversion costs. Separate people from models and counterbalance notation. No such comparison has run here.

## Which identity must travel?

Take two uses of the same permanent letter. The letter key identifies a symbol in a versioned alphabet. Its numerical assignment may be shared by another symbol. The alphabet fixes the operations available. An occurrence identifies this particular use, a role identifies the slot currently occupied, and an interpretation specifies what a reader does with it. A history records how the present arrangement arose. A slot can persist while its occupant changes.

| Later request | Sufficient state under this contract | What can be omitted |
|---|---|---|
| Add the values | Running total, with agreed units | Order and names |
| Edit the current east arm | Oriented slot values and frame | Previous occupants |
| Edit the piece originally east | Also carry its current slot or an equivalent locator | Full sequence of moves |
| Reinterpret marks in another alphabet | Permanent keys, versioned definitions and context mapping | Occurrence IDs if the mapping acts uniformly |
| Verify an authorized sequence | Independently trusted events or an adequate proof for that policy | A final permutation alone cannot distinguish two swaps from none |

A minimal repair aid is sometimes much smaller than a log. Suppose the four original pieces and values are known, any permutation is allowed and the complete value display is kept. At a fixed display the two equal pieces have two assignments. One extra bit suffices to locate the original east piece (earlier or later 2 in a fixed scan order). Zero bits fail by the swap example. Update that bit by following its slot through each permutation and comparing again. After an edit changes the multiplicities, reconsider the encoding. This bound covers the stated orbit, not arbitrary streams or authentication.

For a general fixed multiset, a display hides a product of factorials of multiplicities in fully labeled assignments. If only one original piece of multiplicity m can be targeted, exactly m locations matter. Thus retain a locator among m alternatives instead of an entire labeling. The lower bound assumes an edit to a fresh value with the ordered result observable. A total-only readout collapses those alternatives. Maintaining the locator still costs comparisons and updates.

The same issue appears in geometry. An alpha classifier may accept a touching and a crossing drawing. A later instruction to mark intersections requires incidence information. Conversely a rotation-invariant classifier can safely forget absolute direction until a query mentions the external frame. This suggests choosing additional observations from the next required operation. Whether the extra structure helps discovery is an open human and AI question.


## Experiment 001: relational words

Represent the relationship between two points A and B in a three-axis coordinate frame as `A:word:B`. Each letter is a set of possible signs of the corresponding coordinate difference A minus B, ordered X, Y, Z. The names A and B are external identifiers; the executable prototype takes just the words, and composition requires the caller to connect the same intermediate entity in the same frame.

The eight relation letters encode three bits (less, equal, greater), hence all subsets of the three atomic relations:

| Letter | Meaning |
|---|---|
| n | impossible (empty set) |
| l | less than |
| e | equal |
| p | less than or equal |
| g | greater than |
| d | unequal |
| q | greater than or equal |
| a | any / unresolved |

For example, `A:lgg:B` says A is below B on X, above B on Y, and above B on Z. Words with any empty coordinate are canonicalized to `nnn`. There are 27 atomic direction words and 344 distinct Cartesian relation meanings (7^3 + 1), including the empty relation.

### Operations

| Operation | Example | Meaning |
|---|---|---|
| Converse | `lgg -> gll` | Exchange A and B |
| Rotate | `lgg -> llg` under `yXZ` | Change coordinates by a proper quarter-turn about Z |
| Compose | `lgg + leg -> lgg` | Eliminate the common intermediate point B |
| Compose | `lee + gee -> aee` | Opposing signs leave magnitude-dependent X unresolved |
| Meet | `lee & gee -> nnn` | Detect mutually incompatible assertions about the same pair |

Rotation is a signed permutation of letter positions. A frame word specifies the source axis of each output coordinate; lower case reverses its polarity. Only determinant +1 frames are allowed. The 24 proper rotations are the cube/octahedron symmetry group. Composition and meet operate letterwise; they are not mere rearrangements.

The 27 atomic words separate under this group into orbits of size 1, 6, 8, and 12: the zero displacement, axial directions, body-diagonal directions, and face-diagonal directions, respectively. The direction sets have the same incidence directions as the center, cube face centers, cube vertices, and cube edge centers. This is a concrete geometrical invariant, not a numerical correspondence inferred from historical materials.

### Run

Requires Python 3.10+ and no third-party packages.

```sh
python3 transform_language.py demo
python3 transform_language.py compose lgg leg
python3 transform_language.py compose lee gee
python3 transform_language.py rotate lgg yXZ
python3 transform_language.py frames
python3 typed_relations.py
python3 -m unittest -v
```

### Verification and limitations

The full suite includes nine spatial tests, seven [typed relation tests](test_typed_relations.py) and four [coordinate tests](test_coordinate_experiment.py). These finite checks establish no general reasoning or performance advantage.

The nine spatial test methods cover, among other things:

- all 64 single-letter composition pairs against an arithmetic reference over independently enumerated triples of scalar values;
- all 64 single-letter conjunction pairs, 512 raw words for converse and empty propagation, and 512 alphabet composition associativity triples (8^3 letter choices);
- 648 comparisons of rotated atomic words against numerical vectors (27 words × 24 frames);
- closure and action checks on all 576 pairs of proper rotation frames;
- 17,496 composition/rotation covariance checks (27 × 27 × 24);
- the four atomic-word orbits and explicit rejection of reflections.

Three ordered values suffice to witness all weak orders of three scalar points. The single-coordinate composition is exact over real-valued points; independent coordinates give exact Cartesian product relations. The tests do not establish general theorem proving, full satisfiability of multi-entity constraint networks, preservation of cross-coordinate correlations, or a more efficient implementation than standard encodings. The underlying point relation algebra and cube rotation group are established mathematics; no novelty or historical derivation is claimed. The experiment asks whether combining them into a compact executable *word representation* is a useful design approach.

The model uses letters that denote immediate order possibilities, not the full natural-language semantics of a proposition. Projection, mixed-radix carry, a historically meaningful 72-state model, and richer relational grammar are not yet implemented.

### Check the contract after renaming

A bijective change of state names should transport each operation and preserve
the specified observations and visible outcomes. Compare decoded successors
with the reference operation, including refusals. An internally consistent
transition table can implement a different rule if a legal label doubles as a
control marker. See the [executable relabeling check](lab/relabel.py) and
[usage notes](lab/README.md#test-a-change-of-names).
