# What the comparisons support

[First word and comparison criteria](REPRESENTATION.md)

No general performance advantage has been demonstrated. Each row below concerns a different contract. Recorded numbers are examples from individual runs. Do not combine them into one ranking.

| Workload | Observations | What accounts for the difference |
|---|---|---|
| [SQLite panels](RESULTS.md) | Generating 768 payload bytes took 1,241 µs. Repeated aligned pairs averaged 0.076 µs with memoization and 0.096 with the table. Update ordering changed across runs. | Both reuse work. Equal-answer cutoff and a tree can benefit either. Full traversal without persistence is a different service. |
| [Cube pair](studies/mv005/cube-times.txt) | Direct pair table 0.84 ns/action, modular 15 representation 2.12 in the recorded chain. | A small direct table fits the domain. Three feature lookups and decoding can cost more than a pair ID. |
| [Collections](studies/mv006/replay.csv) | At size 48, one replacement and query each step, incremental 13.81 µs/step vs SIMD 17.14 and FFT 22.626. | Separate construction, edit and read columns. Update sparsity and query gap matter. Floating comparisons need error checks. |
| [Cubic moments](studies/mv007/moments.txt) | At 768, incremental 26.77 µs vs cubic 10,961.48. Direct was faster at 12. | Extra moment information is useful only if requested. Carry bounds and extraction matter. Multiprecision is costly. |
| [Exceptions](studies/mv009/exceptions.txt) | Sparse payload 4,928 bytes vs full 57,600. Full lookup led the recorded query comparison. | Smaller storage introduces search. Changing an exception can invalidate several upstream entries. |
| [Repair](cyclic/README.md) | Compare 512 deletions on 128 panels. The scan memoizes leaves. Both include initialization and result reads. | A tree avoids unaffected products. The logical path word uses 16 bits vs 12 for the graph. Its advantage is direct invalidation. The benchmark combines hierarchy and early cutoff. |
| [Contact](contact/README.md) | For 32,768 intervals, cached Cartesian prefixes took 2.82 ns/answer and packed axial prefixes with basis rotation 3.06. Prefix payloads were 98,328 and 32,776 bytes. | Both skip traversal. Axial words are exact at contacts within bounds. Packing cuts payload here. A switch-based packed variant took 8.79 ns. |

Use the linked procedures and [replay shelf](studies/README.md) to regenerate measurements. The [original contact output](studies/mv010/rolling.txt) reports setup separately. Cartesian methods round to the known lattice. Common phase extraction is shared. A fixed schedule allows prefix cancellation. Rebuilding edited prefixes can erase that benefit. A generated table prepays arithmetic and still needs memory accesses. A law that derives phase from existing counters can remove a separate phase update even without a table.

For new comparisons match outputs, revision guarantees, error tolerances and reconstruction. Count input conversion, table preparation, indexes, retained witnesses, extraction, validation, edits and representation switches. Report cold start separately from warm batches. Payload excludes allocator and runtime overhead unless measured. Existing warm loops do not measure controlled cold-cache behavior. Before adopting an adaptive policy require independent replay, held-out mixed traces, migration costs and multiple machines. A representation chosen after seeing every timing is an oracle comparison.

## Phase B: planar boundary comparison

### Prospective comparison contract (recorded before timing)

Measure serial aligned gluing with invisible internal components, ports in
two equally sized columns, circular order down the left and up the right.
This is the planar partition monoid (rotate the standard two-row drawing);
unlike the Jones/Temperley–Lieb pairing subfamily, arbitrary block sizes
are allowed, and internal components contribute no scalar weight. See
[East, Mitchell, Ruškuc and Torpey, Congruence lattices of finite diagram monoids](https://www.sciencedirect.com/science/article/pii/S0001870818301919)
and [Dorn et al., sphere cut branch decompositions](https://doi.org/10.1007/11561071_11).
The latter uses noncrossing partitions in planar separator algorithms;
our fixed strip is not a general separator or fully dynamic graph algorithm.
The historical 15 unrestricted four-port codes remain unchanged.

Evaluate width 3 and 4 (six and eight ports, 132 and 1,430 partitions);
width 2 provides backward-compatibility checks. Enumerate the full noncrossing
space separately from reachability by concatenating all subgraphs of a
two-column grid. No overlay/reversed seams. Compare direct union-find,
bit-row closure (precomputed masks), LRU memoization of direct joins
(4,096 entries), and compact complete lookup. These are conventional
representations; no novelty or general performance claim.

Use fixed seed 613, 128 leaves and 256 replacements, with two equally
shared streams: uniformly sampled planar ranks and independently sampled
two-column grid edge masks. The latter is still a synthetic grid workload,
not empirical edits. Each backend uses the same balanced tree (no early
cutoff) and flat reduction, observes the same root partition and one
designated connectivity query after each update. Count construction,
composition, queries and edits separately; repeat warm workloads three
times, rotate backend order where possible, preserve exact trace digests.
Report cold table preparation once per width, packed payload and isolated
process peak RSS where available, memo hit/miss counts and warm timings;
RSS includes the interpreter, not a cache-specific allocation measure.
No hardware cache counters are assumed. Timing claims are local and must
not conflate tree versus representation or compare warm lookup against
cold direct without charging setup. A slower method is an acceptable
result. No new runtime or formal experiment is introduced.

### First measured results

Replay: `python3 bench_planar.py` (POSIX resource module required).
The [original JSON receipt](studies/planar-boundary-results.json) includes
every mode, workload, trace digest, timings, cache counts and platform.
Receipt SHA-256: `9be5886426f00667bedeb07cd3a7206d7121666e203a6bad1d93173599abb078`.
The independent graph oracle checks all 17,424 six-port ordered
products and 4,096 seeded eight-port products; the complete table builds
also check closure for every pair. Identity is checked exhaustively, and
1,024 seeded associativity triples at each width supplement the
graph-gluing argument. Every timed backend and architecture agrees
on the full root rank and designated query after every edit. The test
suite does not repeat the expensive eight-port full table build.

| Interface | Whole noncrossing alphabet | Distinct two-column grid generators | Reachable by serial gluing | Pair table payload |
|---|---:|---:|---:|---:|
| Six ports | 132 | 74 | 132 | 17,424 bytes |
| Eight ports | 1,430 | 456 | 1,430 | 4,089,800 bytes |

Reachability is an exact finite closure computation: start with every
grid edge-subset partition, repeatedly right-multiply by every generator,
and stop only at saturation. All states are reached at both widths
under this specific grid grammar. This does not imply that every
partition is reachable within a fixed number of columns.

In this Linux x86-64 Python 3.12.16 run, the complete eight-port table
took about 7.44 seconds to generate, versus about 50 ms for six ports.
The following times sum component medians across three repetitions, in milliseconds,
for 256 updates and reads including each tree build, but excluding
one-time alphabet/backend preparation, and common workload creation and
trace hashing. Query timers include clock overhead; individual extremely
short timings are not precise hardware latency measurements.

| Width | Backend | Uniform tree | Grid tree | Uniform flat | Grid flat |
|---|---|---:|---:|---:|---:|
| 3 | direct | 4.997 | 7.018 | 92.572 | 87.813 |
| 3 | bits | 14.034 | 12.717 | 210.373 | 226.229 |
| 3 | memo | 3.027 | 2.851 | 4.418 | 3.802 |
| 3 | table | 0.505 | 0.460 | 9.630 | 7.473 |
| 4 | direct | 6.191 | 6.133 | 108.932 | 115.635 |
| 4 | bits | 18.259 | 20.694 | 351.858 | 344.393 |
| 4 | memo | 3.349 | 3.542 | 5.542 | 5.421 |
| 4 | table | 1.509 | 0.549 | 7.923 | 10.530 |

The table gives the fastest recurring balanced-tree workload in this
run, but the memoized conventional tree is substantially cheaper when
preparation is included. Memoization also wins both flat workloads
because many products repeat and a cached Python call is inexpensive.
Bit-row closure is slower than direct union-find here. Balanced trees
cut repeated composition work from 32,512 to 1,792 joins per 256 edits,
plus 127 initial joins; this applies to **every** backend and is not an
encoding advantage. No early cutoff is enabled.

Process peak RSS is recorded in the JSON receipt (Linux KiB), including
Python, shared alphabet, backend, traces and allocations. In the eight-port
case it was approximately 19.5 MiB for the complete table and 15–16 MiB
for the other backends; this is not isolated per-object allocation.
Memo counts (including misses and retained entries) are recorded for
each workload; no CPU cache-miss counters are available. The 4,096-pair
micro-batches report first and repeated executions, not controlled
hardware-cold cache timing. Alphabet initialization was measured only once
per process and includes scheduling noise; do not compare the common
alphabet costs as an algorithmic advantage.

This meets the bounded Phase B comparison, with a negative end-to-end
finding for full precomputation over these short workloads. It does not
settle an amortization threshold on other hardware or workloads, prove an
advantage for numerical representation, or substitute for a later empirical
edit study. The appropriate next mathematical question remains width-three
distance sufficiency; do not add other demonstration families.
