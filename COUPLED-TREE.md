# What can be reused when three clocks interact?

This bounded extension of [the two-clock study](SYNCHRONIZED-SELECTORS.md) uses a modern three-phase rule. No historical timer is inferred. Run `python3 -m unittest test_coupled_tree` and `python3 bench_coupled.py`. The [local timing receipt](coupled-results.json) records one environment. Times vary.

A state consists of phases p, q, r modulo 7, 4, 3 and x modulo 22. All right-hand sides use the incoming state. As before, q=3 bypasses the value operation. Otherwise x becomes 7x+6−p+r. The pace changes sign when q≥2 and changes sign again when r=2. Add that signed pace to p. Advance q by the cadence plus one if r=1. Advance r by one plus one if p=0. A run specifies duration, pace and cadence. There are no internal phase resets.

For each of 84 inputs u the summary gives (v,a,b) meaning u goes to v and x goes to ax+b. Following with (w,c,d) selected at v gives (w,ca,cb+d). This is ordinary function composition, associative even if phases coalesce. Identity rows pad power-of-two trees. Binary powering compiles long runs. Decisions that depend on x can break closure. A dense map remains available.

**Repair contract.** Replace a run and recompose ordered ancestors until the entire summary agrees. Full agreement permits stopping because all ancestor inputs then stay unchanged. The edited descendant must still be retained for later edits. A checkpoint cache for a single initial state can stop on that state's equality alone. Replacing zero ticks by forty at unit pace and cadence leaves (0,0,0,0) unchanged but sends (0,0,2,0) to (2,0,1,13). This is a counterexample to reusing the single-input stopping rule for arbitrary future queries.

## Local comparison

128 runs, 256 replacements, then one or sixteen fixed starting-state queries after each edit. Five rotated repetitions per workload. Medians in milliseconds on the recorded arm64 Python 3.12.16 host. Each cell gives build / all edits and reads.

| Method | One | Sixteen |
|---|---:|---:|
| Direct loop | 0.00 / 24.91 | 0.00 / 404.51 |
| Cached conventional prefixes | 0.13 / 14.12 | 1.90 / 224.59 |
| Affine tree | 4.75 / 14.99 | 4.76 / 16.02 |
| Dense lookup tree | 15.74 / 69.16 | 15.61 / 72.83 |

Direct replay validates every output. The dense baseline uses the same compiler followed by expansion, then integer indexing. It is a conventional table implementation, not an independent mathematical oracle. Timings include leaf replacement and answer extraction. The workload and query list are prepared outside the timers. Both trees made 1,785 joins. Each stores 255 summaries of either 84 triples or 1,848 dense integers. The prefix method keeps 129 checkpoints per starting state. Counts exclude Python object overhead. Keeping results for comparison costs the same number of answer tuples across methods.

For one fixed input, ordinary prefix repair was cheaper here. With repeated queries the all-input summary amortized its construction. This is workload-specific. No native speedup, general advantage, historical use or discovery benefit follows. A next comparator would share prefix work across queries that coalesce.
