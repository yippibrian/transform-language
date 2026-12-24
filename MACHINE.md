# A chain of small networks

Use Python 3.10+ with sqlite3 and a fresh file. Run from the repository root. There is no package installation. The commands below use a POSIX shell.

```sh
python3 machine.py demo.sqlite init 8
python3 machine.py demo.sqlite ask 0 2
python3 machine.py demo.sqlite edit 0 '[[0,4],[4,2],[1,3]]'
python3 machine.py demo.sqlite edit 0 '[[1,3]]'
python3 machine.py demo.sqlite ask 0 2
python3 machine.py demo.sqlite ask 1 3
python3 machine.py demo.sqlite ask 0 2 --node 3
python3 machine.py demo.sqlite audit
```

Each starting panel has two independent tracks.

    0 ── 2    0 ── 2
    1 ── 3    1 ── 3
         ↑ seam ↑

An edit replaces one zero-based leaf's entire undirected edge list. Every leaf has four ports including isolated ones. Larger integer names are local internal vertices. The first edit subdivides the upper track. The next keeps only the lower track. Root answers change from both tracks connected across to lower only. The right half (node 3) is unaffected. Node 1 is the root, children of i are 2i and 2i+1. Leaves start at node n. Use a positive power of two. A printed tuple assigns equal numbers to connected ports.

For reversed seams use the Python API with a fresh sqlite3 connection:

```python
import sqlite3
from machine import create, query
db = sqlite3.connect(":memory:")
tracks = [(0, 2), (1, 3)]
create(db, [tracks, tracks], ["reverse_join"])
print(query(db))  # (0, (0, 1, 1, 0))
db.close()
```

## Mathematical contract

An alphabet declares its object domain, typed interface, valid codes, admissible contexts, observations, composition and failure rules. Here objects are fresh finite undirected graphs with distinct terminals (LT, LB, RT, RB). Cyclic order is 0,2,3,1. Interiors are disjoint and inaccessible to contexts. Encode by labeling connected components in order of first encounter on ports. Lexicographically rank these restricted growth words from 0 to 14. Code 15 is invalid. Each pair query tests label equality. The six possible pair tests distinguish every partition. They do not distinguish every graph.

Join identifies 2,3 with 0,1 respectively, or 1,0 for reverse_join. Outer ports retain their order. Overlay identifies corresponding ports and retains all four. The persistent tree uses series joins only. The API rejects overlay as a tree seam. Reversing a seam differs from reversing an entire directed panel. Only matching interfaces and declared operations are admissible.

**Proof.** Split a path at each change of child. Every within-child segment induces a pair in its partition. Conversely replace each such pair by a realizing path and concatenate at the seam. Therefore projecting the equivalence closure of the two transported partitions onto the exposed ports gives exactly E(A ∘ B) = E(A) ★ E(B). This also proves closure. Structural induction gives substitution in every allowed one-hole context. Conversely the identity context with all pair tests recovers the partition, so equality is exactly observational equivalence here. Aligned series association follows from identical global identifications. Moving a reversal without transporting its seam is unjustified.

For any new representation prove that equal codes imply equal answers and preserved definedness under each permitted extension. This is the congruence condition behind the homomorphism. A coarser query can have smaller classes of required distinctions. A conversion f from E to F exists on the image precisely if F is constant on E's fibers. Combining encodings intersects their indistinguishability relations. If a target still varies, recover from authorized source information or return unknown. Replaying a path, validating its provenance and authorizing disclosure are separate obligations.

## Planarity and scale

For disk drawings, alternating disjoint pairs force a crossing by separation. All other partitions have a noncrossing realization by joining consecutive members of each block inside its polygon. Only (0,1,1,0) is excluded. Aligned gluing joins two disks without crossings. Of 196 ordered noncrossing pairs, one reversed join escapes (two straight tracks) and two overlays escape (single edges 0–3 and 1–2 in either order). The planar function checks realizability of the summary only. It does not certify an embedding of the original graph. A spatial cut with more contacts needs its own interface.

For k terminals unrestricted count B(k) is the Bell number. Choosing the other members of the first block gives B(k+1) = sum binomial(k,j) B(k-j), B(0)=1. Disk counts are Catalan. At 4, 8 and 12 ports counts are 15/14, 4140/1430 and 4213597/208012. A dense unrestricted binary table at 12 needs over 17 trillion entries per operation. Use direct composition there. Symmetry reduction must carry a map back to labeled ports whenever the query distinguishes orientations.

## Storage and trust

One network per database, fixed topology. SQLite stores integer ranks (not a packed four-bit file), source JSON at leaves, seam at each internal node, and one global revision. A write reserves the database before reading, then commits the replacement, revision and affected summaries together. Query returns revision and partition from one snapshot. Each unchanged partition stops further connectivity work by congruence. At most 1 + log2(n) summaries change. All accepted replacements invalidate prior witness use even when the partition is unchanged. There is no historical version store or witness service.

Use audit to independently expand every subtree with explicit seam links. Cost is proportional to total expanded size across levels for fixed port count. Use repair only on a backed-up database with trusted edges and seams to rebuild inconsistent codes. Neither command authenticates source data. A normal point query trusts the cached row. External edits, schema migrations, arbitrary DAGs and concurrent stale-client conflict detection are outside the contract.
