# Discover the observation quotient before selecting a representation

Run python3 diagnostic_partitions.py and python3 -m unittest test_diagnostic_partitions. The input is a finite state set, total deterministic operations on that set, and a sensor. The output includes class IDs and operation tables. In a separate query, breadth-first search on pairs returns a shortest unit-cost distinguishing word or reports equivalence. Class IDs are arbitrary. The algorithm has no parity predicate supplied to it.

Start by grouping equal readings. Intersect each part with the preimages of the current partition under every operation. By induction round k identifies agreement on all words of length at most k. Since a proper refinement increases the count, stabilization is finite. At stability equal labels have equal successor labels under every operation. This is standard Moore-machine minimization. It assumes a complete model and has no guarantee on unmodeled operations.

For [the square frame](FRAME-SELECTOR.md), allow commands (1,0) and (2,1). Read p,q and corner. The 112 visible outcomes refine to 224 classes, then stabilize. Only after discovery do tests compare the result with the parity quotient. One command already exposes parity through the second clock. The classes predict visible behavior, without reconstructing the exact hidden value. The earlier 56 rows parameterize four corners by a symmetry, so the counts are compatible. Adding a threshold reading x<10 gives 224, 1120, 2060 and 2464 classes. No state compression survives this sensor. Both results concern this exact action set. Dense replay remains the oracle.

The second demonstration enumerates middle-register shifts in a three-role ring. A diagnostic word includes a forward shift, an inverse and a decoder based on the changed membership. With known cyclic order, all 84 memberships on nine letters allow a temporary distinct-letter endpoint with a verified inverse. Just 30 permit an endpoint preserving cyclic order for every initial placement. For BCD a shift of three works if reordering is allowed. Its inverse of six restores the exact ordered input. A static page, irreversible operation, actuator fault or requirement to remain admissible at intermediate physical positions invalidates that contract. The checker verifies discrete endpoints. It makes no historical attribution.

## Reusable finite contracts (milestone A)

The original Moore refinement and pair search now also serve `FiniteContract`.
A caller supplies an explicit, closed finite population, deterministic unary
operations, optional binary operations and a hashable observation. A partial
operation returns the reserved `UNDEFINED` token. Failure is observable and
absorbing (no continuation after an inadmissible operation); it is not an
ordinary mathematical state. A named correction is a unary operation. Multiple
observations can be supplied as a tuple; unavailable reads and other fault
models need explicit modeling. Binary operations generate every constant
context in both argument positions (all constants in this population are
permitted). There is no multi-sorted grammar or restricted context-position
language yet.

```python
from diagnostic_partitions import FiniteContract

c = FiniteContract(range(8), {"next": lambda x: (x+1)%8},
                   lambda x: x%4 == 0)
assert c.check_projection(lambda x: x%4) is None
assert c.check_observations(lambda x: x%2) is not None
print(c.distinguish(1, 2))
labels, operations, counts = c.quotient()
```

There are two distinct contracts:

* `check_projection` checks the proposed fibers against observations, definedness
  and each successor's **projected** value. One failed operation is a local
  congruence counterexample, even when no future observation can distinguish it.
* `check_observations` checks whether the proposed representation determines every
  admissible future observation (including definedness). The quotient is the
  coarsest exact observable congruence. A sufficient over-refined projection
  can still fail to have well-defined operations on its own values.

Both return None for a satisfied finite contract, or a Counterexample with
initial states, operation word, final differing outcomes, and failure kind.
The pair search finds a shortest word for the selected pair, not necessarily
the globally shortest witness over all violating pairs. The representation
values and observations are assumed deterministic, hashable and stable.
Exact class IDs are arbitrary. A quotient counts classes, not encoding bits or
runtime. Binary contexts cost quadratic transition entries in population size
per operation, so this implementation is for small explicit models; it is not
an efficient large-state minimizer. It checks closure rather than silently
discarding successors outside the declared model.

Reproduction via `python3 -m unittest test_diagnostic_partitions`:

| Contract | Result and scope |
|---|---|
| Frame selector | 112 to 224 classes, parity suffices; extra threshold reaches 2,464 (existing checks retained). |
| O027 | Closed population of 140 states from the two seeds. Endpoint (17,9) at phases 4 and 5; next input-zero outputs 21 and 20, one-tick witness. |
| Four-port boundary | 15 unrestricted partitions; joint designated cross-connections, join only gives 12 classes; including overlay gives 15. Planar noncrossing space has 14, not 15. |
| Width-two distance | 24 states from selected weighted seeds closed under capped-distance join, 11 cross-block classes; cap 3 conflates distance >=3 with unreachable. Cross block suffices in this population and agrees with capped min-plus for every pair. Does not reproduce the unrestricted proof. |
| Selective occurrence | A named correction distinguishes equal displayed values with different occurrence locations; a partial probe separately checks definedness. |

O027 uses the canonical statement in Reasoning Research at the archive's
revision a8de88f4; the original pinned source is
[yippibrian/reasoning-bundle-symbolic-traditions at 57fcbd6](https://github.com/yippibrian/reasoning-bundle-symbolic-traditions/blob/57fcbd66e8a1b51ae6aa0789b90943dbac7b7027/research/clocked-composition/results.json).
The distance and class-count reference is the [panel companion](https://github.com/yippibrian/reasoning-bundle-reasoning/blob/3dabcf377d7eb4041fcbf7b7e46db43014225605/research/panel-companion/companion.tex).
The role-probe search remains a separate planning problem (choosing a legal
experiment and inverse for an unknown initial state). This checker does not
claim to synthesize its plans. Its input validation now rejects duplicate
occurrences and noninteger positions and accepts a one-pass iterable.

### Scope, inventory and precedents

Baseline main 6a364c4 had 27 root Python files (99 tracked Python files
including archives and subdirectories) and 17 root Markdown files. This gate
adds no root modules or documents. The independent historical
`studies/mv003/discover.py` stays immutable; its elementary-translation
refinement is a reference for the generalized binary contract.
`panels.py`, `clocked_composition.py` and `frame_selector.py` supply existing
operations; no changes to encoding or runtime are needed. The sustained loom
continues to consume the existing partition routine. No new benchmark was
introduced.

Refinement is standard finite automaton minimization. [Paige and Tarjan
(1987)](https://doi.org/10.1137/0216062) study more efficient partition refinement
algorithms; this deliberately simple fixed-point implementation does not
implement their algorithm. Elementary translations are the finite-algebra
congruence construction; see the universal algebra reference in
[Representation](REPRESENTATION.md). [Clarke et al. on CEGAR](https://www.cs.cmu.edu/~emc/papers/Papers%20In%20Refereed%20Journals/Counterexample-guided%20abstraction%20refinement.pdf)
provide related counterexample-driven abstraction refinement, not a novelty
claim for this checker. Here witnesses are exact in the supplied model,
rather than spurious traces of an overapproximation. This is an initial
precedent check, not a comprehensive literature review.

Next gate: six/eight-port boundary table versus direct/memoized composition,
then width-three distance distinctions. Do not extrapolate the four-port
finite reproduction to wider interfaces. Defer generic synthesis and hosted
experiments until the evidence warrants them.

Review regression: explicit graph traversal (reference.expand) independently
computes the four-port operation tables; a pair-marking oracle then measures
distinguishability and minimum continuation length for all 225 ordered pairs
in each of the join and join-plus-overlay grammars. Every checker witness is
replayed against those graph tables. Separate asymmetric partial binary
operations require definedness witnesses with the varying operand in each
argument position. These checks are independent computational methods within
the repository, not independent external review.
