# When can this operation proceed?

Run `python3 -m checked_views.admission_demo` from the checkout. See [tests](checked_views/test_admission.py). These are finite, deterministic checks over trusted inputs. No inference of intent, general theorem proving or permission enforcement is implied.

## A repair with a witness

A ribbon shows alternating inks. Winding at the end must refuse and leave the position unchanged. Can a machine store only the visible ink?

```python
from checked_views.admission import assess
from checked_views.construct import View
from checked_views.model import Axis

ink = View(range(6), [Axis("ink", "visible color")], lambda x: (x % 2,))
actions = {"advance": lambda x: (x < 5, min(x+1, 5))}
result = assess(ink, lambda x: x % 2, actions, source="available")
print(result.disposition, result.witness.left, result.witness.right)
for x, key in result.repair.codes.items():
    print(x, key, result.checked_repair.step(key, "advance"))
```

Expect `repairable 1 5`. Positions 1 and 5 share a key. One permits advance and one refuses it. The original table cannot be deterministic. Stable refinement propagates this distinction back to earlier positions. All six end up distinct. A cyclic ribbon with a wrap instead would preserve the ink key. The demo checks every repaired transition against the specified motion.

A usable key requires identical observations, visible outcomes and successor keys on each fiber. Necessity follows from determinism. Sufficiency follows by induction on operation sequences. Inspect the witness operation on its two source states to check a negative answer. For a positive answer compare route.answer and route.step with each source row. Use the raw key from representation.codes or repair.codes. The internal route starts with dense one-element source IDs in declaration order.

## Refuse when the information is gone

Repeat with `source="forbidden"` when only the recorded ink survives and additional data cannot be obtained. Reject this exact operation. No function of that ink alone can give different answers for positions 1 and 5. Adding a coordinate derived only from the ink cannot help. With `source="ask"` (default), request a supplementary distinction before migrating. The returned refinement is a blueprint using the model's source rows. It does not identify which row generated an old record. For actual recovery call ink.migration_to(result.repair, supplement=side) with an aligned side View. Check the returned route and apply it before calling checked_repair.answer. Assessed repairs are TypedView endpoints. Migration involving one uses recursive exact coordinate types, including supplementary values. When passing raw mappings use checked_views.lifecycle.typed_migrate explicitly. The ordinary migrate function and other View operations still use Python equality. Derived ordinary views do not inherit this marker. Reassess any changed contract. Authoritative reload takes a source ID under the original dictionary semantics.

## Boundaries and costs

* A valid key gives admissible or conditional when declared permissions are missing. An invalid key stays invalid even if a repair exists. Inspect missing_permissions also on repairable and supplement results. The caller must already have permission to inspect the model. Route tables do not police access. Supply a distinct axis name for any new coordinate. Use pure total callbacks, a nonempty finite View, named actions and the [typed wire domain](SELECTION.md). Source identifiers use ordinary Python dictionary equality. Use distinct labels. Model undefined operations explicitly as visible refusals. Malformed declarations raise exceptions.
* To compare viable routes pass their option(cost) to [select](SELECTION.md) alongside a verified direct baseline. Include reconstruction, checking and updates. Missing evidence can force abstention. Choosing a cheaper baseline does not refute a transformation. Changing data, operations, authority or workload calls for a fresh assessment.
* For reach(graph, start, goal, limit=n), supply a complete finite mapping from state to action-to-destination dictionary. The expansion budget counts removed queue entries, excluding graph copying and validation. Replay a returned path. A closed reached set containing the start and excluding the goal proves unreachability. An unfinished frontier with no path gives unknown. On the ribbon, searching from 3 for 0 with one expansion gives unknown. With six, the certificate is {3,4,5}. Exhaustion says nothing about other graphs. Search uses linear graph storage and time. Stable refinement can require a linear number of full table passes.

## Context

These techniques draw on established [state distinguishability](https://www.cs.cmu.edu/~lblum/flac/Handouts_pdf/minimization%20overview.pdf), [finite model checking](https://lamport.azurewebsites.net/tla/model-popup.html) and [representation change and selection](SELECTION.md). The implementation integrates them with checked views. Whether this improves reasoning in unfamiliar domains is an open question.
