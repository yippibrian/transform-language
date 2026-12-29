# Contributor workflow

Use Python 3.10 or newer with sqlite3. No runtime dependencies beyond the standard library. From a clean checkout run `make check PYTHON=python3` (requires make and shasum). For direct execution run `python3 -m unittest`, `python3 -O -m unittest`, `python3 verify.py` and `python3 -O verify.py`. Check exit status for every process. Run both [replays](RESULTS.md) after changing the storage path.

* [Proof and typing](MACHINE.md) specify valid contexts. Change that document before extending the alphabet. Assign new storage semantics a new schema and migration. Never reinterpret stored ranks silently.
* panels.py generates tables with union-find. bitrows.py uses transitive closure. reference.py uses independent explicit graphs with separate vertices. Keep its seam mapping independent. verify.py requires 675 pairs, 3375 aligned triples and the three exact escape counts. Add failing examples for every new mode.
* test_machine.py checks both broken constant composition and ignored orientations in child interpreters. Their parent requires nonzero status and the intended exception. It also replays 400 seeded edits, rollback, repair and reopen. Random cases supplement the finite checks. Neither certifies SQLite crash behavior.
* Keep history immutable and outside test discovery. The old coordinate study now raises explicit exceptions for its three internal invariants. Never promote a historical success banner to a proof.
* Keep examples runnable from a checkout. State the inputs, permitted operations and expected output. Link the relevant test and cite public sources for mathematical background.

GitHub Actions runs the same make target on Python 3.12 for pull requests and pushes to main. It can also run manually. Timings are intentionally outside the gate.

## Demonstration checks

Run the [three module commands](README.md#start-with-motion). With Node available run the following from the root.

```sh
for demo in contact contexts cyclic; do
  (cd "$demo" && node check.js) || exit 1
done
```

Also inspect the local pages. Follow both rolling directions across a circuit, change the interpretation and expand the wheel, then compare the two masks before and after deletion. The scripted DOM checks cannot judge legibility. Run the optional [contact](contact/README.md) and [cyclic](cyclic/README.md) benchmarks separately. The contexts example tests semantics without a speed claim. For an archival reproduction use the isolated [studies instructions](studies/README.md). Avoid regenerating files in place.
