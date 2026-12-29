# What can you still do with the word?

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

## Transformational completeness

Use **representational capability** as the broader design question and **transformational completeness** as a contract-relative description, not a new algebra. For a typed object space X, let Φ_X map its objects to represented states. Each declared observation must factor through Φ_X. For a permitted partial transformation T: X → Y, require that Φ_X(x) = Φ_X(x′) implies equal definedness of T, and, when defined,

    Φ_Y(T(x)) = Φ_Y(T(x′)).

Equivalently, the induced operation on represented states is well-defined and commutes with the concrete operation. This may use a different output representation Φ_Y when the space changes. For operations with several inputs, require independence from the representative in every argument position, with any required shared context included in the contract. Distinguish mathematical definedness from external authorization.

A correct answer to a single query need not leave enough information for a later query or action. If the conditions above hold at every reachable typed interface and all declared observations factor there, induction gives operational correctness and persistence for every finite permitted composition. This is the existing congruence argument, not a separate closure assumption. If the contract changes, reassess sufficiency. Inverse, reconstruction, diagnostic and repair operations are covered only when their targets, applicability, references and any permitted supplementary evidence are specified.

The three maintained demonstrations make different parts of that contract visible:

- [Contact](contact/README.md) uses the full displacement, lifted heading and count for motion composition; its smaller phase view has a narrower contract. Exact composition and prefix cancellation do not identify the original contact order.
- [Contexts](contexts/README.md) exposes input and output types: the permanent atom may select an expansion, while exact point transfer depends on both descriptors and may fail. The supplied interpreter fixes the vocabulary.
- [Cyclic](cyclic/README.md) has equal current distances for masks 1127 and 1126, but deletion of 0→1 separates them. Distance answers alone are not an operational congruence for those deletions. The surviving-path word supports the stipulated deletions; the authoritative graph is needed for stronger operations.

The [research navigation](RESEARCH.md) describes the complementary width-three result: exact contextual equivalence for fresh finite undirected panels with nonnegative weights, ordered serial joins and a fixed outer cross-distance observation (provisional C031). The Boolean example has 128 raw cross blocks, 179 exact contextual classes and 203 unrestricted boundary partitions. The quotient characterizes the distinctions required by that context family, not arbitrary edits or a minimum-cost implementation; both 179 and 203 classes require eight bits in fixed-width dense storage. No minimum probe family, efficient direct composition algorithm or general performance superiority follows from the characterization.

## Costs and design implications

Representational economy counts meaningful primitives or expression length under declared conventions. Storage counts actual bits, tags, dictionaries and provenance. The pair takes 3+3 bits in separate fixed fields versus 5 packed, before overhead. Computation counts construction, conversion, composition, lookup and interpretation. Incremental cost includes invalidation, rebuilding and maintaining indexes. A small summary may cost more to build than a direct answer. The [benchmarks](PERFORMANCE.md) retain the slower modular cube and table comparisons. No speed claim follows from this demo.

The [machine](MACHINE.md) seeks composable boundary summaries for connectivity. Spatial words preserve sets of order possibilities. Contact words carry motion. Each has a different proof obligation. A common design question is which differences become visible to the next consumer.

A lesson from Dee’s 1564 *Monas*, XXIII, is to distinguish **occurrence, value and role**. With lengths (1,2,3,2), exchanging the two 2s preserves the displayed word. Replacing the original second piece by 5 afterwards yields either (1,5,3,2) or (1,2,3,5). Permanent alphabet identity alone cannot address a moving occurrence. Keep a position-to-origin permutation only when the interface needs it. In contrast, the sum over all unordered pair sums equals three times the total, since each slot occurs three times. That query needs no labels. This modern edit is a design probe, not Dee’s instruction.

## Prior work and limits

- [Burris and Sankappanavar, II §§5–6](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf) give the congruence and homomorphism background. Partial actions here explicitly expose definedness.
- [Reynolds on abstraction](https://www.cs.cmu.edu/~crary/819-f09/Reynolds83.pdf) motivates relating implementations through permitted clients. Timing or access to raw storage changes the clients.
- [Blackwell on comparison of experiments](https://celebratio.org/Blackwell_DH/article/26/) gives the broader decision context. Our sufficiency test is deterministic factorization of a specified answer, without a statistical model.
- [Larkin and Simon (1987)](https://www.sciencedirect.com/science/article/pii/S0364021387800265) distinguish available information from the search and inference it affords. A later review could ask whether unfamiliar relations are found and transferred with fewer false conjectures under matched time, training, tools and conversion costs. Separate people from models and counterbalance notation. No such comparison has run here.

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
