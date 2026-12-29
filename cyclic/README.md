# Same answer, different repair

Run from the repository root with Python 3.10+. Open [index.html](index.html) locally, or run the first command for the two distances before and after deletion.

```sh
python3 -m cyclic
python3 -m unittest cyclic.test_panel
python3 -m cyclic.benchmark
(cd cyclic && node check.js)
```

Node is optional for the scripted interface check. In the page delete 0→1. Reset and delete 2→3 first, then 0→1. The second order exposes a lost backup even though the first edit preserves every distance.

Six vertices form two directed three-cycles with a two-way crossover at each column. The left entrances are 0 and 1, the right exits 4 and 5. The twelve edge positions in [panel.py](panel.py) are fixed. Mask 1127 differs from 1126 by 0→2. Both start with all sixteen port distances identical. Removing 0→1 leaves 0→2→3→5 only in the first. The four returned distances are row major, with infinity for disconnected pairs.

## What must survive

Each bit of the path word names one of the 16 simple forward paths. Delete an edge by AND with its survival mask. Only 113 path words occur. Unit costs make path length a population count. This 16-bit logical representation is larger than the 12-bit graph mask. It directly supports revocations. Keep the authoritative graph separately for insertions, audit and changing costs. A shared seven-bit codebook is possible, but this implementation uses the path word.

A chain has a positive power of two leaves. Glue exactly two corresponding ports per seam, with no other shared vertices. A nonnegative shortest walk has a simple representative. Crossing a seam three times would require three distinct ports, so the four forward distances compose by minimizing over the two seam choices. Update the leaf's **repair word** even when the **distance answer** is stable. Then stop propagating equal answers. The separate SQLite connectivity application has different observations and no storage dependency here.

The seeded benchmark times identical 512-deletion streams on 128 panels, including initialization and reading every result. The scan memoizes leaf answers and recomputes the entire product. The tree reuses intermediate products. This tests hierarchy and cutoff together, without isolating packing or claiming an advantage over other trees. Tests use independent whole-graph shortest paths. This is a maintained adaptation of the [recorded masks](../studies/motion/repair.py), distinct from the original exploratory replay.
