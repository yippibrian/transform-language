# Research questions and public references

A representation can expose a symmetry, carry an operation or make a mistake easy to locate. The challenge is to say which of those benefits comes from the representation and which comes from the algorithm, precomputation or choice of task.

## The central research question

Can software discover mathematical representations that make difficult computations easier, establish that those representations preserve the distinctions required by their contracts, and transfer the resulting design knowledge to materially different problems? The aim is a reusable methodology for representation design, not another collection of specialized algorithms. An essential subproblem is reasoning about a representation's own information loss and future operational validity. Established ideas from quotient algebra, finite-state abstraction, composition and incremental computation provide building blocks. The research contribution would be making their design, discovery and validation accessible in a coherent programming model; it is not assumed to be new mathematics.

The finite checker already reasons about a supplied representation contract: it can exhibit a collision, find permitted operations that expose a lost distinction, and construct a stable refinement from the retained source. The [lifecycle](LIFECYCLE.md) adds bounded alternative selection, coarsening and checked migration; the [explanation library](checked_views/README.md#can-a-simpler-description-replace-a-computed-partition) tests supplied features against a computed behavioral partition. Automatic proposal of useful scalable representations, general applicability proofs and explanation of discovered finite classes as mathematical formulas are open problems. A system that merely gives an existing algorithm another syntax has not demonstrated a general representation-design capability.

## Three levels of research

| Level | Question | Evidence required |
|---|---|---|
| Verification | Does a proposed representation preserve declared observations, outcomes and successor behavior? | Complete finite checks or separately justified general arguments, with explicit domains and failure witnesses |
| Discovery | Can a method propose a representation that makes a computation easier, cheaper or structurally safer? | A prospective candidate, independently checked contract, and comparison of design and operational costs against direct alternatives |
| Transfer | Can knowledge about one representation help solve an unfamiliar problem? | A relevant mathematical relationship, prediction before testing, changed problem assumptions, verified adaptation and evidence of useful contribution |

These levels are not interchangeable. Finding a stable partition in a supplied finite model is a real bounded discovery, but not the discovery of a scalable explanatory formula. Obtaining the same answer in another domain is not itself evidence that an inherited instrument helped. Conversely, a representation can be valuable even when it retains more information than the minimum, if the extra distinctions make permitted operations or verification less expensive.

Reconstructibility is a separate consideration: information required by a future operation may be stored, derived from surviving information, or reconstructed from a declared available source. The cost and availability of that reconstruction are part of the design. Do not claim a self-contained representation is sufficient when its operation silently needs a discarded distinction.

## From finite refinement to representation discovery

The longer-term objective is to move beyond checking a representation proposed by the programmer. Given a source model and a declared contract, investigate whether software can propose candidate representations (e.g. quotients, coordinate projections, invariants or algebraic laws), find counterexamples, repair the candidates, and construct checked operations that remain useful in other problems.

The existing finite tools provide building blocks: search within a supplied coordinate vocabulary, compute behavioral partitions, refine an existing key, merge distinctions when operations are retired, and test whether familiar features exactly describe a computed partition. A minimal class count is not a prescription for an efficient or explanatory mathematical encoding. Search cost, interpretation, applicability, construction, updates and execution all matter. Compare discovery against direct design using the same available information, resources and requirements. Do not reward unnecessary dimensions or dependencies. General representation synthesis and automatic mathematical explanation are research objectives, not delivered features.

## AI-assisted discovery and accumulation

A reasoner (human, programmatic search or AI) can propose a candidate; the checker evaluates it against an independently specified contract. A counterexample constrains the next proposal. This resembles counterexample-guided abstraction refinement, but the intended output also includes a usable mathematical representation, its transformations, costs and applicability conditions. The checker does not establish that a proposed finite vocabulary contains the best formula, nor that a contract accurately captures an informal requirement.

A research direction is to accumulate mathematical instruments together with claims, invariants, applicability conditions, failed cases, dependencies and validation scope. In a new problem, distinguish **recognition** (finding a relevant instrument), **adaptation** (adjusting it to new assumptions), and **composition** (using multiple compatible instruments to construct another). Preserve whether a method was supplied, independently rediscovered, actually executed, or merely cited. Test both positive transfer and cases where an inherited method is inappropriate. The public catalog in [lab](lab/README.md) is a bounded starting point; automatic problem-to-instrument matching and a generally reusable knowledge library are not established capabilities of this repository.

## Questions to explore

| Question | Example to inspect | What remains open |
|---|---|---|
| When does a change of coordinates reveal a simpler rule? | [Integer points](COORDINATE-EXPERIMENT.md) and [spatial words](REPRESENTATION.md#experiment-001-relational-words) | Can a search find the helpful basis without spending more than it saves? |
| What survives a change of context? | [Wheel expansion](contexts/README.md) and [clocked composition](CLOCKED-COMPOSITION.md) | Which changes preserve exact transfer, and which require another observation? |
| How can a word expose a hidden mistake? | [Named occurrences](REPRESENTATION.md#which-identity-must-travel) and [finite tests](DIAGNOSTIC-PARTITIONS.md) | How quickly can a short distinguishing sequence be found as the state space grows? |
| Which edits leave a summary reusable? | [Network edits](MACHINE.md) and [path deletion](cyclic/README.md) | When does maintaining an index cost more than starting over? |
| How much inference fits into a letter operation? | [Typed relations](EXPERIMENT-002.md) and [synchronized clocks](SYNCHRONIZED-SELECTORS.md) | Which combinations require remembering a shared intermediate value? |

## Practical evaluation

The following are proposed evaluation directions built on existing public demonstrations, not claims that new end-to-end benchmarks have already been run. Prioritize showing that the same design-and-check workflow is useful across domains over adding unrelated mathematical examples.

| Workload | Starting point in the repository | Matched conventional comparison |
|---|---|---|
| Dynamic graphs | [Connectivity](MACHINE.md) and [cyclic path deletion](cyclic/README.md): preserve boundary relationships and named edits when edges change | Direct graph traversal after the same edits; a suitable maintained connectivity structure with equal update and query guarantees. A fixed separator model cannot establish results for arbitrary dynamic graphs. |
| Incremental computation | [Synchronized selectors](SYNCHRONIZED-SELECTORS.md): retain enough context to reuse summaries after earlier edits | Direct evaluation, cached summaries and a conventional segment tree using an equivalent transition representation. Separate the effect of the tree from the effect of the representation. |
| Geometry | [Contact motion](contact/README.md) and [coordinate changes](COORDINATE-EXPERIMENT.md): transform structured relationships without reconstructing full coordinates | Direct numerical geometry or exact lattice arithmetic as appropriate, with equivalent precision, queries, conversion and reconstruction guarantees; compare cached alternatives too. |

In each domain, first declare the source states or objects, required observations, allowed transformations, correction semantics and failure behavior. Then propose or discover a representation, check it against the contract, and change an operation or requirement to test its limits. A useful negative result identifies exactly which distinction was missing or which assumption failed.

Evaluate the following separately:

- **Correctness:** agreement with an independent oracle, rejected inputs, boundary cases and counterexamples when assumptions change.
- **Design effort and usability:** time and work to produce a correct implementation, explicit assumptions, errors and corrections; source length alone is not a measure of difficulty.
- **Execution and memory:** elapsed time, logical work, actual memory where measured, and storage for retained source data, keys, indexes and evidence.
- **Setup and maintenance:** representation discovery/construction, conversion, validation, edit and rebuild costs, amortized over realistic query and update workloads.
- **Transfer:** whether a design rule produces a falsifiable prediction about a materially different problem, whether that prediction holds, and whether a fresh implementer can apply the resulting knowledge. A renamed or reparameterized example is not evidence of cross-domain transfer.

### Selecting by workload and cost

Record a candidate's cost profile rather than ranking by state count or coordinate count alone. For a specified workload, record construction/search time, storage (including retained information), query and update cost, migration/conversion cost, and validation or verification cost. Report units, workload size, query/update mix, warm-up, reuse horizon and uncertainty; keep measured and estimated values distinct. A workload-specific objective may combine compatible costs, or compare a Pareto frontier subject to correctness, memory and latency constraints. Do not sum unlike quantities without an explicit weighting or conversion. The caller-supplied cost function in `alternatives` supports bounded ranking, not an automatic cost estimator. A larger representation can win when it reduces recurring work; reject candidates whose savings do not repay their construction and maintenance costs.

Freeze the design objective, candidate selection method, held-out workload policy and comparison conditions before measuring held-out outcomes. When studying recursive knowledge, compare inherited instruments with fresh reasoning and a sustained reasoner under comparable author resources; report extra validation costs and actual usage. Score missing submissions separately from wrong answers. Do not force use of a mathematical vocabulary merely because it is available. Start with tractable, discriminating workloads; scale promising constructions to test their operating limits, rather than treating large inputs alone as evidence of discovery.

Compare equivalent guarantees and strong conventional alternatives on the same inputs with documented workloads. Do not treat the finite checker's cost, a small representation, fewer lines of code, or the use of a named vocabulary as proof of a performance or usability advantage. Consult [Performance](PERFORMANCE.md) for existing comparisons and their limitations. Report non-use, failed transfers, incomplete comparisons and cases where ordinary implementations win.

## What the checker compares

The [machine contract](MACHINE.md) uses elementary quotient algebra. A homomorphism respects composition, its kernel is a congruence for total operations, and typed partial operations require compatibility of domains as well. Finite algebras and compositional semantics supply this vocabulary. In abstraction terms we require exact answers on specified observations. Sound overapproximation alone would allow false connections. Compare the [tree automata Myhill–Nerode construction](https://www.eecs.harvard.edu/shieber/Projects/Transducers/Papers/comon-tata.pdf) for finite contextual distinctions. None of these ideas is claimed as new.

### Choosing a finite checker

Use `FiniteContract.check_observations` to ask whether two inputs with the same proposed representation can give different observations after a permitted operation sequence. Check the returned word and outcomes. The existing named-correction example in [test_diagnostic_partitions.py](test_diagnostic_partitions.py) starts from two displays of (2, 2). Correcting the original occurrence gives (5, 2) or (2, 5). A difference in whether an operation is defined also counts.

Use `check_projection` when an update must return the next represented value itself. The three-state cycle test has a constant observation. The projection that records whether the state is 2 passes the observation check, yet states 0 and 1 have different projected successors. Run `python3 -m unittest -v test_diagnostic_partitions.FiniteContracts` to replay these examples.

For acceptable outputs, see the [coordination example](REPRESENTATION.md#exact-answers-and-acceptable-choices). It asks a different question from predicting every future observation.

## Comparators and antecedents

| Established technique | Design consequence |
|---|---|
| [Samet's quadtree component labeling](https://www.cs.umd.edu/~hjs/pubs/SametJACM81.pdf) and [Bodlaender et al. on connectivity DP](https://pure.tue.nl/ws/files/57608658/journaldeterministic_complete.pdf) | Hierarchical processing and separator partitions have prior art. Charge for the number of contacts in a separator. This chain has fixed separators by construction. |
| [Holm, de Lichtenberg and Thorup](https://di.ku.dk/forskning/Publikationer/tekniske_rapporter/tekniske-rapporter-1997/97-17.pdf) | General fully dynamic connectivity supports a different edit language. Compare it before claiming advantages for arbitrary graph updates. Simple insertion-only union-find cannot handle our cuts. |
| [McEliece and Posner](https://doi.org/10.1214/aoms/1177693169) and [Abroshan, Gohari and Jaggi](https://arxiv.org/abs/1505.01110) | An input may permit several answers. The number of messages depends on which responses can serve several inputs. |
| [Larkin and Simon](https://mechanism.ucsd.edu/bill/teaching/F12/cs200/Readings/larkin.whyadiagramissometimesworth.1987.pdf) | Information can be equally available in two representations while the work needed to find a relationship differs. |

## Width-three distances under serial composition

The [distance implementation](distance_summary.py) and [tests](test_diagnostic_partitions.py) use fresh undirected finite panels with nonnegative edge costs,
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

* Cross-only is insufficient: the 5-versus-infinity test case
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


A separate literature studies preserving all terminal distances in a smaller graph. See [Krauthgamer, Nguyễn and Zondiner](https://arxiv.org/abs/1202.5675). Here the task fixes one outer query but permits many surrounding panels. The argument above is specific to those operations and makes no priority claim.

### Reading the width-three checks

Run `python3 -m unittest -v test_diagnostic_partitions.WidthThreeDistance` to see the checks separately. In `test_boolean_profile_matches_full_context_quotient`, the finite domain consists of all 203 partitions of six labeled ports. The test compares the classes induced by profiles with those obtained by composition in both argument positions. The weighted graph oracle in `test_weighted_exterior_against_graph_oracle` samples a different domain. Its passing comparisons cannot exhaust real edge weights.

For background on the algebra of partitions, see [East et al., Congruence lattices of finite diagram monoids](https://arxiv.org/abs/1709.00142). The observation and the allowed operations determine which distinctions a particular checker must preserve.
