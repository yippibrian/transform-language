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
