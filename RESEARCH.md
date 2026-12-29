# Research map and continuation

[First word and comparison criteria](REPRESENTATION.md)

## What is being tested?

A word can be a value, operand, index key, summary and result. A reusable representation must state what can observe it. Compare the cost of constructing, storing, transporting, transforming and recovering that information with computing the permitted answer directly. An encoding alone establishes no computational gain.

The [machine contract](MACHINE.md) uses elementary quotient algebra. A homomorphism respects composition, its kernel is a congruence for total operations, and typed partial operations require compatibility of domains as well. Finite algebras and compositional semantics supply this vocabulary. In abstraction terms we require exact answers on specified observations. Sound overapproximation alone would allow false connections. Compare the [tree automata Myhill–Nerode construction](https://www.eecs.harvard.edu/shieber/Projects/Transducers/Papers/comon-tata.pdf) for finite contextual distinctions. None of these ideas is claimed as new.

### Choosing a finite checker

Use `FiniteContract.check_observations` to ask whether two inputs with the same proposed representation can give different observations after a permitted operation sequence. Check the returned word and outcomes. The existing named-correction example in [test_diagnostic_partitions.py](test_diagnostic_partitions.py) starts from two displays of (2, 2). Correcting the original occurrence gives (5, 2) or (2, 5). A difference in whether an operation is defined also counts.

Use `check_projection` when an update must return the next represented value itself. The three-state cycle test has a constant observation. The projection that records whether the state is 2 passes the observation check, yet states 0 and 1 have different projected successors. Run `python3 -m unittest -v test_diagnostic_partitions.FiniteContracts` to replay these examples.

### Why the question matters

With joint success of both designated left-to-right connections as the only observable, the [Research companion](https://github.com/yippibrian/reasoning-bundle-reasoning/blob/3dabcf377d7eb4041fcbf7b7e46db43014225605/research/panel-companion/companion.tex) reports 12 undirected and 16 directed classes for join alone. With arbitrary constant panels, one hole, fixed purchases, join and overlay, the counts become 15 and 355. This is a grammar-dependent classification. Our six pair observations already distinguish all 15 undirected states without extension. The SQLite application retains the undirected contract. The separate MV003 replay includes directed classification.

[PR 75](https://github.com/yippibrian/reasoning-bundle-reasoning/pull/75) merged at 372f71c. [PR 76](https://github.com/yippibrian/reasoning-bundle-reasoning/pull/76) merged at 3dabcf3 and updated the companion. [C030](https://github.com/yippibrian/reasoning-bundle-reasoning/blob/3dabcf377d7eb4041fcbf7b7e46db43014225605/claims/C030.yaml) credits Claude's join-only contribution with independent AI argument assessment by Codex. Provisional, mathematical priority unresolved, no claim of human peer review. For fresh finite panels with nonnegative weights and hidden ordered width-two seams, forward distance blocks compose by min-plus including infinity. The fixed outer observation needs unrestricted unit selectors for the stated minimality argument. Do not extend this to wider seams, same-side answers or overlays. A designated deletion needs the corresponding post-deletion block. An intact path length does not identify a surviving route.

## Comparators and antecedents

| Established technique | Design consequence |
|---|---|
| [Samet's quadtree component labeling](https://www.cs.umd.edu/~hjs/pubs/SametJACM81.pdf) and [Bodlaender et al. on connectivity DP](https://pure.tue.nl/ws/files/57608658/journaldeterministic_complete.pdf) | Hierarchical processing and separator partitions have prior art. Charge for the number of contacts in a separator. This chain has fixed separators by construction. |
| [Holm, de Lichtenberg and Thorup](https://di.ku.dk/forskning/Publikationer/tekniske_rapporter/tekniske-rapporter-1997/97-17.pdf) | General fully dynamic connectivity supports a different edit language. Compare it before claiming advantages for arbitrary graph updates. Simple insertion-only union-find cannot handle our cuts. |
| [Early cutoff in incremental builds](https://www.pantsbuild.org/blog/2021/02/01/fast-incremental-builds-speculation-cancellation) and [DBToaster](https://dbtoaster.github.io/docs_architecture.html) | Equality-based reuse, memoization and incremental maintenance of relational views are conventional. Cache by oriented inputs and operator. A changed raw row can have zero delta in one view. |
| [Morton's sequencing](https://books.google.com/books?id=9FFdHAAACAAJ), [Schrack's neighbors](https://doi.org/10.1016/1049-9660(92)90022-U), [bit-sliced indexes](https://cs.umb.edu/~poneil/DenisRinfretThesis.pdf) | Interleaving, dilated arithmetic and bitwise operations on indexed data solve different tasks. Compare exact range decomposition including cover construction with equally indexed alternatives. |
| [Geometric hashing](https://cris.tau.ac.il/en/publications/geometric-hashing-a-general-and-efficient-model-based-recognition/) and [RaBitQ](https://arxiv.org/abs/2405.12497) | Frame-dependent feature matching, exact finite orbit representatives and approximate quantized similarity have distinct error contracts. Measure orientation recovery and tie rules. |
| [Kronecker substitution and REDQ](https://arxiv.org/abs/0809.0063) and [SWAR](https://www.aggregate.org/SWAR/) | Packing multiple coefficients into one multiplication needs a carry proof. Simultaneous modular reduction, register lanes and SIMD are established alternatives. Include conversion and a fused vectorized comparator. |

This is a selected review, not a priority search. The Claude critique as summarized by the owner motivates planar controls, strong comparators and mutation tests. The Codex design review motivates the congruence test. These are design inputs, separate from C030.

## Ownership and research directions

* [Reasoning Research](https://github.com/yippibrian/reasoning-bundle-reasoning) owns panel proofs, reconstructibility under projection and scientific evaluation. [AI Memory](https://github.com/yippibrian/ai-memory) routes between owners. Keep this repository responsible for software.
* [Mathematical Transform](https://github.com/yippibrian/reasoning-bundle-math-transform) is a reference for reusable transform contracts. Compare representations only after aligning types, precision and loss. [Reasoning Auditor](https://github.com/yippibrian/reasoning-bundle-reasoning-auditor) can independently challenge a scoped proof or comparison. A request is not an endorsement.
* [Chemical Table of Elements](https://github.com/yippibrian/reasoning-bundle-chemical-table-of-elements) owns the occupancy source and licensing. Ordered keys in the archive do not imply a chemical metric.
* [History](https://github.com/yippibrian/reasoning-bundle-history), [Dee](https://github.com/yippibrian/reasoning-bundle-dee), [Symbolic Traditions](https://github.com/yippibrian/reasoning-bundle-symbolic-traditions) and [Steganographia](https://github.com/yippibrian/reasoning-bundle-steganographia) motivate questions about tables, letter procedures and changing frames. These are modern engineering analogies. They establish no historical intent or decipherment.

### Research checkpoint

**Manuscript consolidation closed after Phase 4.** The research questions remain open.

1. Phase 1 separated recoverable information, the work of using it and the ability to correct it. Sharing a rule can simplify common changes while increasing the burden of local exceptions.
2. Phase 2 assigned representation and correction to [Q003](https://github.com/yippibrian/reasoning-bundle-reasoning/pull/79), historical evidence to [Q014](https://github.com/yippibrian/reasoning-bundle-history/pull/18) and navigation to [AI Memory](https://github.com/yippibrian/ai-memory/pull/70). Keep the original evidence pins.
3. Phase 3 distinguished computational, historical and correction equivalence in the [mathematical companion](https://github.com/yippibrian/reasoning-bundle-reasoning/pull/80), [Reconstruction 01-03](https://github.com/yippibrian/reconstructibility-under-projection/pull/59) and [History 01-08](https://github.com/yippibrian/history/pull/493). Equal present answers can hide different repair obligations.
4. Phase 4 added [History 00-04](https://github.com/yippibrian/history/pull/494) on shared practices, [Reconstruction 01-07](https://github.com/yippibrian/reconstructibility-under-projection/pull/61) on discovering distinctions and [Philosophy 03-01](https://github.com/yippibrian/reconstructibility-under-projection/pull/60) on inherited worlds. History 00-03, 01-06 and Philosophy 03-03 stayed unchanged.

Conventional memoization explains reuse. Incremental correlation remains a strong baseline. Packed timings depend on workload and hardware. A count loses source identities, and a reversible encoding must preserve them to recover the set. Shared signs or stated intentions cannot establish transfer or benefit. No ancient implementation or cognitive advantage follows.

Keep code and counterexamples here. Route language discovery, including the separate tasks of use, selection and invention, to Q003. Route attested transfer and textual work on Logos to Q014. Neither bundle is a runtime dependency.

The [Research dossier](https://github.com/yippibrian/reasoning-bundle-reasoning/tree/8c14527651926e054e920efd52cda0c25e2e4f58/research/transform-language) maps opening work through MV010, with proofs, independent deletion review and limits. MV001 in the Research ledger identifies a different import. [History](history/README.md) preserves original sources. [Studies](studies/README.md) preserves selected experimental programs. The [maintained demonstrations](README.md#start-with-motion) adapt the final examples with separate tests. The earlier experiment questions remain historical prompts.

Resume with a specific observation. For heterogeneous geometry, change a contact ratio and ask which marked quantities remain derivable without tracing every step. For repair, change the revocation grammar and test where path isolation breaks. For AI, evaluate the [representation discovery hypothesis](DESIGN.md#research-hypothesis-for-ai) only after separate design review. [Performance evidence](PERFORMANCE.md) records why no automatic dispatcher is recommended yet.

## Working across repositories

The [platform guide for related repositories](https://github.com/yippibrian/reasoning-bundle-template/blob/a59bdcef194a35bdbb4155edd0b65b32b06e0511/docs/RELATED-REPOSITORY-WORK.md) covers repository mechanics. No bundle installation or activation is required to build, use or test this software.

For a research-led change, use a short paragraph in the existing issue or PR. Name the mathematical owner and pinned source, the decision and its scope, each affected repository and revision, the exact checks and any unresolved obligation. After integration, record the merge and the result on the integrated tree. Use the same research reference across multiple implementations. Keep private session state, custody records and restricted inputs outside software repositories.

For example, the [panel companion](https://github.com/yippibrian/reasoning-bundle-reasoning/blob/3dabcf377d7eb4041fcbf7b7e46db43014225605/research/panel-companion/companion.tex) classifies fixed-purchase joint service under specified contexts. [The maintained implementation](https://github.com/yippibrian/transform-language/tree/83d1e3c4ecd8cbfa3d4d67f02f152b4f24c56624) answers all six undirected pair questions. Its [validation run](https://github.com/yippibrian/transform-language/actions/runs/51683184375) checks composition and historical integrity. It does not establish the directed classification or a speed advantage. Return a changed mathematical assumption or counterexample to Research for evaluation before changing a claim. Implementation regressions and their tests belong here.

## Clocked finite composition

The [clocked study](CLOCKED-COMPOSITION.md) compares direct replay, compiled dense maps, and compiled affine maps for runs with explicit phase and direction changes. It includes a continuation counterexample for equal endpoint summaries.

## Selective repair after rearrangement

Run python3 -m unittest contact.test_first_word from the repository root. Compare the two ordered repairs before asking for a sum. The locator proof treats an operation on a known inventory. It provides no measured savings or evidence about historical operators.

The [Dee source study](https://github.com/yippibrian/reasoning-bundle-dee/blob/704915ac3553c9236b055a8f28c224dfe538fe9b/docs/monas/README.md) owns the printed readings and geometric replay. [Transform Language](https://github.com/yippibrian/transform-language/blob/1b8c5558575eb3a5c7e4f336cbf970a05ecbe047/REPRESENTATION.md) owns the modern correction example.

Integrated manuscripts include [History 04-04](https://github.com/yippibrian/history/blob/3766702e4914022a9f26089bd9987f561a53f639/04-machines-and-procedures/04-04-john-dee/04-04-john-dee.tex) and [Reconstruction 01-07](https://github.com/yippibrian/reconstructibility-under-projection/blob/71869a86b154d30bfdff097f1d06ac1dc1fd5a4e/01-reconstruction/07-emergent/01-07-emergent.tex).

## Width-three distance sufficiency (Phase C, provisional proof)

The [width-two note and width-three counterexample](https://github.com/yippibrian/reasoning-bundle-reasoning/blob/3dabcf377d7eb4041fcbf7b7e46db43014225605/research/join-only-cross-port-distance/JOIN-ONLY-CROSS-PORT-DISTANCE.md)
fix the contract: fresh undirected finite panels, nonnegative edge costs,
three ordered ports on each side, serial aligned join, arbitrary constant
panels and one exact outer left-to-right distance. Unreachable means
infinity. No overlay, deletion, witness recovery or planarity restriction.
A chain with one hole is equivalent to left context, hole, right context;
at an exposed end use a zero-cost identity panel. Directed reverse
distances and directed zero arcs require a different profile.

### Exact contextual classes by zero-cost probes

For each of the five partitions P of the three left ports and each of
the five partitions Q of the three right ports, add zero-cost edges
connecting ports within each block, and read the cross distances. One
representative per block suffices: there are 3+2+2+2+1=10 blocks across
the five choices per side, giving 100 ordered block-pair measurements.
Call their ordered vector F(A). This is not a claim that 100 stored
numbers are minimal or that the probes are independent.

**Necessity.** Every measurement is attainable by a constant left
panel with a selector from the designated outer source to the selected
left block, zero edges on the seam realizing P, and a constant right
panel with the analogous selector and Q. Unit selector edges add exactly
two to the distance (and preserve infinity). Thus any unequal F values
have a legal distinguishing context.

**Sufficiency.** Replace the actual context on each side by its exact
terminal-distance graph on the adjacent three seam ports and the
specified outer source or target. This replacement is exact: paths
decompose into within-panel segments, and replacing any segment by a
shortest path gives a walk of no greater cost. Conversely each summary
edge lifts to a path. Unused outer ports can be internal to those paths.
All edge costs are nonnegative.

Write l_i, r_j for the source and target selector distances, and
w_L, w_R for the two seam weight matrices. For a partition P define
c_L(P) as the minimum sum of a subset of the three possible left seam
edges whose connected-component partition is P (infinity if no finite
subset); define c_R analogously. Let F(P,Q,i,j) be the read for the
corresponding blocks. Then the outer distance equals

```text
min over P,Q and blocks I in P, J in Q:
  F(P,Q,I,J) + c_L(P) + c_R(Q)
             + min_{i in I} l_i + min_{j in J} r_j.
```

To see one inequality, take a shortest simple path in the weighted
context graph if one exists. Collect the exterior seam edges it uses
and their induced partitions P,Q. Their total costs bound c_L,c_R;
zeroing those edges can only decrease the middle-path cost. The
minimum formula is therefore no greater than the actual distance.
For the opposite inequality, select finite edge subsets attaining
c_L,c_R and endpoints attaining the two selector minima. With those
subsets made free, the middle distance is exactly F: their zero
connectivity is equivalent to the partition's zero clique edges.
Take a shortest simple path in that zero-weight graph, using only
the selected exterior edges (not the artificial clique edges).
Restore their actual weights; each selected edge is traversed at
most once, so the cost of the resulting walk including selectors
is at most the formula term. Thus the actual distance is at most
every finite term. These two inequalities also handle infinity.
With nonnegative real weights, a minimum simple path exists whenever
a finite path exists in the finite graph. The executable model uses
exact integers and rational weights plus infinity.

Consequently equality of F is **exactly** equivalence under every
declared join-only context for the fixed cross query. This proves the
coarsest contextual equivalence relation, not minimum physical storage.
It induces an associative quotient operation, by substituting equal
tiles one at a time in every context; no efficient profile-only join
algorithm is claimed. Evaluating a hole in known weighted exterior
contexts is implemented by distance_summary.observed_distance.

### Width-three consequences and constructive checks

* Cross-only is insufficient: the inherited 5-versus-infinity example
  has a distinguishing zero-probe: connect left ports 1 and 2 at
  zero cost, select left 0 and right 0, and leave the right seam discrete;
  the readings are 2 and infinity. Its original weighted continuation
  is reproduced exactly.
* The full metric is strictly more informative than required, even
  for connected tiles: put weight one on all nine cross edges.
  Adding a unit same-side edge changes a distance from two to one
  but every zero-probe cross distance stays one. Every crossing
  path must use a cross edge costing at least one. Hence the two
  distinct full metrics cannot be distinguished by the fixed query
  in any allowed context.
* Boolean special case: among all 203 unrestricted six-port
  partitions (zero distance within blocks, infinity between them),
  there are 128 distinct raw cross blocks and **179 exact contextual
  classes**. Exactly the 25 partitions having no left-right
  connection collapse into one class; the remaining 178 each stand
  alone. Explanation: when any cross connection exists, cross rows
  determine the connectivity of all left vertices that connect to
  the right, and analogously on the right. To test a pair of left
  vertices neither of which crosses, zero-connect the second to
  a third left vertex with a cross connection, select the first
  as source and that cross component's right port as target.
  The result is finite iff the original pair is connected.
  Reflect on the right. A tile with no through connection cannot be crossed by any serial
  context.
  This uses arbitrary (not geometrically noncrossing) partitions
  and contexts. Both 179 and 203 require eight bits for arbitrary
  dense ranks, so the reduction proves no bit or runtime saving.
* The existing finite checker independently obtains the 179-class
  quotient over both argument positions and confirms that the
  profiles define a congruence. Weighted checks compare 1,440
  exact outer-query values on 160 seeded three-panel graphs with
  independent Dijkstra on explicit separate seam vertices.
  Regression covers the original witness, strict weighted quotient,
  invalid weights and integers larger than floating point range.

Run `python3 -m unittest test_diagnostic_partitions.WidthThreeDistance`.
The proof is constructive and independent of finite test coverage;
external theorem and precedence review remain open. Terminal-distance
preservation has substantial antecedents (e.g. Krauthgamer, Nguyen
and Zondiner, [Preserving terminal distances using minors](https://www.wisdom.weizmann.ac.il/~robi/papers/KNZ-DPminor-SIDMA14.pdf)).
That literature concerns preservation of all terminal distances by
a smaller graph, whereas the contract here is equivalence for a
specific cross observation under serial contexts. This initial
comparison is not a priority claim. The Reasoning Research owner
should review the exact characterization before canonical promotion.
No manuscripts or performance receipts are modified. D–F remain
deferred.

### Reading the width-three checks

Run `python3 -m unittest -v test_diagnostic_partitions.WidthThreeDistance` to see the checks separately. In `test_boolean_profile_matches_full_context_quotient`, the finite domain consists of all 203 partitions of six labeled ports. The test compares the classes induced by profiles with those obtained by composition in both argument positions. The weighted graph oracle in `test_weighted_exterior_against_graph_oracle` samples a different domain. Its passing comparisons cannot exhaust real edge weights.

For background on the algebra of partitions, see [East et al., Congruence lattices of finite diagram monoids](https://arxiv.org/abs/1709.00142). The observation and the allowed operations determine which distinctions a particular checker must preserve.
