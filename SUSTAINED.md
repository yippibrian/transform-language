# A diagnostic that chooses the next edit

Run **python3 loom_demo.py --step 1** from the repository root. Try steps 2 through 256 or change --seed. Run **python3 sustained.py** for the five-method comparison and **make check** for regression and historical checks. Standard library only. See [criteria](SUSTAINED-CRITERIA.md) committed at ffa5a22 before the first run and the [original local receipt](sustained-results.json).

## One trace

The frame inherits two clocks, a value modulo 22 and a marked square corner. Each of 128 positions rotates or reflects the corner, changes both clocks and updates the value under a value-dependent guard. The final frame and a challenge select a three-letter membership. The device uses the value to orient it. The decoder only sees the membership after the selected middle shift and uses a prepared plan for the original membership. After exact return the recovered middle index offsets the next replacement address. This is a synthetic interface between a device and a reader. In ordinary code with access to the entire state one can read that index immediately. A diagnostic is justified only by restricted access.

With seed 613 the first replacement is at slot 28. The first frame becomes (6,3,1,0). For BFG the admissible-only plan fails. In the temporary space the planner adds two to the middle position, reads BFI and infers the missing G and the placement FGB. Adding seven restores FGB. The next nominal address 80 becomes 85. All five implementations agree through 256 replacements. The trace visits 80 of the 84 memberships. The cyclic restriction blocks 155 of 256 selected probes. A fixed method that simply accesses the unprojected state would avoid that diagnostic work.

## What was learned

1. Refine by observable clocks and corner. Search divisors of 22 for an exact representation of the resulting classes. A constant hidden field fails. Residue modulo two works. A threshold requirement instead forces all 2,464 states.
2. For each clock pair and residue, infer output key and affine coefficients from the zero and one images on the complementary coordinate and corner. Check every transition, including independence from other fields. Retain 56 rows of five integers per node, versus 2,464 indices for dense maps. For 255 nodes these are 71,400 and 628,320 logical scalar entries, excluding decode maps and Python object costs. The learned code builds dense leaf maps during preparation. This comparison does not measure peak memory.
3. Search all 88 constant translations of value and corner. Only the identity and corner half-turn commute with both commands. By induction the result persists under arbitrary edits. The demo obtains a second output by flipping the corner without another traversal and checks it by direct replay. Here the benefit is also available to any ordinary implementation recognizing that symmetry.
4. Recompose seven ancestors per replacement. All 1,792 joins were needed. There was no early convergence advantage. The final roots were checked on all inputs. The exact-output check is stronger than agreement on the observed coordinates alone.

The supplied hypothesis family includes coordinate moduli, an affine form and a translation search. The machine finds parameters, tests closure and rejects alternatives. It does not invent the family. Generalizing beyond it requires a richer hypothesis language and new checks.

## First-run comparison

Milliseconds on arm64 Python 3.12.16. Values are medians of five rotated runs. Each pair gives execution with edits and extraction / total including preparation and build. Total uses the median preparation cost of each shared stage. Exclude challenge generation, test-only full final replay, and threshold sensitivity analysis. The fixed query population is shared. Both loads use the same first query to steer edits.

| Engine | 1 query | 16 queries |
|---|---:|---:|
| Direct arithmetic | 2.01 / 2.19 | 29.80 / 29.98 |
| Prefix with compiled command lookups | 0.65 / 1.53 | 8.16 / 9.10 |
| Dense tree | 54.98 / 59.91 | 54.33 / 59.02 |
| Supplied affine tree | 6.02 / 6.75 | 6.91 / 7.67 |
| Discovered tree | 6.33 / 13.41 | 7.55 / 14.63 |

Every method pays 0.18 ms for common probe preparation. Prefix, dense and discovered versions also pay 0.69 ms for leaf maps. Inference and symmetry search add 5.64 ms. Only the restricted diagnostic is checked for feasibility. The temporary plan is executed consistently. The 10 percent improvement target failed twice. Even excluding discovery, the supplied arithmetic tree beat the inferred tree on this host. These timings do not estimate general performance or the cost of physically moving a historical instrument.
