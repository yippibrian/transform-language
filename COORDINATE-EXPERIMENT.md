# Can a change of coordinates remove a stored correlation?

Each fixture has an explicit set of valid integer points. Encode the points in a candidate coordinate system, retain each coordinate's exact set of values, and form their Cartesian product. Decode the product, counting addresses outside the image lattice separately from legal integer addresses outside the fixture. The identity basis is the baseline. The search enumerates all 104 unimodular two-by-two matrices with coefficients from minus two through two. Two explicitly motivated maps are also evaluated.

| Fixture | Valid points | Candidates in original coordinates | Best outcome |
| --- | ---: | ---: | --- |
| Independent square | 25 | 25 | The identity is exact. |
| Shared drift with bounded residual | 15 | 35 | The integer basis (x, y−x) gives exactly 15 candidates. |
| Integer diamond | 13 | 25 | The sum/difference map gives 25 candidates. A same-parity test retains exactly the 13 valid states. |
| Crossed diagonals | 9 | 25 | Every tested unimodular basis admits at least 16 extra states. |

For the shared-drift case, the new axes are independently bounded and every pair decodes to a valid point. No per-state relation is needed. A common increment of x and y changes only the first coordinate in the new basis. A threshold on the old y coordinate now uses the sum of the new coordinates. The benefit therefore depends on which operation is frequent.

For the integer diamond, the sum/difference map has determinant minus two. Its inverse divides by two, so the legal addresses have the same parity. This moves the dependence into one fixed lattice rule. It removes the need for a per-state lookup while retaining a rule involving both coordinates.

There is a stronger result for the crossed diagonals. Each nonzero linear coordinate varies on at least one of the two diagonals, so its marginal contains at least 2r+1 values at radius r. A unimodular integer basis decodes their whole product. The product therefore has at least (2r+1)^2 points, although the original union contains only 4r+1. Identity attains the lower bound of 4r^2 extra points. A union of two line descriptions remains a compact exact option.

Run with python3 coordinate_experiment.py and python3 -m unittest. These controls use exact integer marginals to test the representational question. Transform Language's sign words are coarser. This study does not benchmark reindexing or change the word runtime.

## A non-unimodular mixed-radix control

For a bounded integer grid with y between −r and r, let K = 2r + 1 and encode (x, y) as (u, v) = (Kx + y, y). The determinant is K and the image lattice satisfies u ≡ v (mod K). The allowed y values are a complete set of centered residues. Each retained u therefore determines a unique y, followed by x = (u − y)/K. For any subset of the grid, storing its exact u values and enforcing the congruence recovers the subset. The same principle extends to finite rectangular grids by shifting digits to start at zero and using mixed-radix strides.

For crossed diagonals at r = 2, the two marginals give 9 × 5 = 45 candidates. The congruence admits 9, all valid. Exhaustive checks at radii 1–8 reproduce the pattern. The unimodular lower bound still applies to its original class of bases.

The allowed u set holds one distinct rank for each valid pair. In general it needs one entry per valid pair in a sparse list, or a bitmap over the ambient rank range, unless the set itself has structure that can be encoded more compactly. For this fixture the v range can be represented by its bounds, and the two diagonal equations give a compact exact alternative. Packing coordinates can remove a separately maintained relation without reducing its information content. These controls count states and candidate addresses. They leave storage implementation and timing to workload-specific measurement.

## Open experimental work

Measure construction, maintenance, and query costs for the exact coordinate sets under a declared workload. Compare ranks, explicit sparse sets, and compact unions of constraints. Test whether the same benefits survive the runtime's coarser sign-word representation.

## A piecewise historical workload

The [ACT 600 replay](https://github.com/yippibrian/history/tree/9a562f3943b5370e14580afab96e1df02b1b29cd/experiments/act600-jupiter) supplies an independent input for comparing coordinate choices. Longitude determines the next state in the nominal model. An exact displacement plus a known crossing branch recovers the longitude on that branch. Displacement alone yields two candidates for interior arc values and intervals for uniform arc values. A branch tag therefore disambiguates crossing inverses; it cannot restore within-zone position for a uniform arc. This test case needs explicit precision rules for any implementation that compares selective recovery or fault localization.

For uniformly rounded arc observations with the crossing branch fixed, the inverse amplifies errors by a factor of six at the fast-to-slow boundary and five at the reverse boundary. A half-minute arc error thus bounds the longitude error to three or two and a half minutes, respectively. Close to a plateau, a rounded reading may also admit an interval of uniform-zone starts. Report the compatible set at the stated precision. A nonempty set can conceal a perturbed report, and an empty set establishes inconsistency without establishing which field caused it.

## Query-specific carrier under known erasure

The [matched 12-bit workload](https://github.com/yippibrian/history/tree/31e82a79740e14903b0912251e6b402515c652e3/experiments/matched-carrier-recovery) fixes the decoder's erasure-location information and compares recovering instructions with recovering their final position. Encoding the final position first gives different guarantees from protecting the full transform sequence. The alternative turn-then-move interpreter shows that endpoint coincidence depends on the operation, in addition to the coordinate assignment. Future comparisons should include the cost of executing the program before encoding and state whether the query requires provenance or only the final value. The standard binary parity construction is a baseline for erasure protection.

## Query-dependent parity placement

In the [enumerated matched-carrier comparison](https://github.com/yippibrian/history/tree/b9874ddea06dbc2298ce0e4b0e58c6cf67b6ddf5/experiments/matched-carrier-recovery), the source set, 12-bit width, two known erasure locations, nine data bits and three binary check bits remain fixed. The standard parity-check rank condition explains where full program recovery fails. With five duplicate-column pairs, unresolved completions differ only in the erased pair. A query is determined whenever both completions produce the same answer under its interpreter.

The reviewed layout gives 31,232 exact programs, 31,552 absolute destinations and 31,372 relative-turn destinations. Across 48,195 distinct realizable pair placements, observed maxima are 31,552 for absolute destinations, 31,592 for relative-turn destinations, 31,456 for relative pose and 32,384 for easting alone. The easting-only optima are disjoint from the other three sets of optima. This is a finite comparison of the specified interpreters and target queries. The parity construction and erasure rank condition are established coding theory. Equal program recovery can conceal substantial differences in downstream distinguishability. Reuse the History replay for those counts; the coordinate experiment retains its different workload.

### Resource-sensitive lowering example

The [Fangcheng follow-up](https://github.com/yippibrian/history/tree/2b4f87ef0c9a5eee3e7c8675452e779434f59090/experiments/fangcheng-workspace/ARTICLE.md) holds the input and exact solution fixed while varying the forward-elimination representation and schedule. The original problem 8.7 envelope found a tariff and capacity-dependent preference under its stated assumptions. A lowering benchmark can therefore compare feasibility and arithmetic tariffs separately, with scratch lifetimes and display updates exposed. The History project maintains the replay and source qualifications. The historical procedure and the modern lowering comparison have separate evidence.

### Current Fangcheng correction

The original envelope found a tariff crossover at 3/10 and excluded the rational schedule under a 16-slot cap. An explicit register lifetime audit moved the crossover to 3/20 and put the peak for rational elimination at 13 slots, versus 15–16 for Bareiss. The capacity ordering therefore reverses across accounting conditions. Tariff-dependent choice survives. Preserve the two measurements as separate models. [History replay and audit](https://github.com/yippibrian/history/blob/e5e09780a484ccd798629a3a5cab5174597a0893/experiments/fangcheng-workspace/LIFETIME-STUDY.md).

### Decimal arithmetic and table access

The [decimal-primitive audit](https://github.com/yippibrian/history/blob/e49cabb4788bd5ca8cee288522d28b123ed4bda5/experiments/fangcheng-workspace/LIFETIME-STUDY.md) reduces the 8.7 tariff crossover to 1/11 with separate quotient and remainder storage and changes the conservative workspace ordering again. Capacities depend on the operation schedule and buffer convention. The [Rhind comparison](https://github.com/yippibrian/history/blob/e49cabb4788bd5ca8cee288522d28b123ed4bda5/experiments/rhind-unit-fractions/encoding-workloads-results.json) holds decoded rows fixed while varying index density and random-access cost. The [checkpoint comparison](https://github.com/yippibrian/history/blob/e49cabb4788bd5ca8cee288522d28b123ed4bda5/experiments/aryabhata-sine-differences/checkpoint-recovery-results.json) holds payload fixed while trading total weighted work, worst lookup and known-erasure recovery. These studies use modern query and storage assumptions. History owns the primary-source and computational records.

### Comparative access and trusted endpoints

The [History comparative draft](https://github.com/yippibrian/history/blob/95a1d2a7a0422a3b27be5ab50da17cfb3af443d8/research-notes/publication-readiness/historical-table-access.md) holds decoded answers fixed while varying access structure and independently trusted bounds. For Rhind, a scale-reference stream wins on size but loses on cold reads with a full row index. For sine differences, matched-storage checkpoint placements trade weighted work, worst lookup, and known-erasure coverage. A block sum can expose a single discrepancy while leaving its position ambiguous. In the Saros comparison, several phase candidates can determine one paragraph when the documentary route survives, while a unique phase with unavailable documentary routing may leave the paragraph unresolved. The History repository owns the source qualifications and replays.
