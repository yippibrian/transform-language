# Finding a useful difference

Suppose a scanner reads nonempty sequences of symbol indices. A client needs the initial symbol at closure, and another counts changes around the ring. On a binary alphabet, the parity of the ordinary change count suffices with the last symbol. With three symbols, 0,2,1 and 1,0,1 both end in 1 after two changes. Their closed counts are 3 and 2.

## Construct and compose

Run this in Python from the repository root. See [the tests](checked_views/test_differences.py).

```python
from checked_views.differences import construct, discover

f = construct(range(3))
s = f.fold([0, 2]).then(f.fold([1]))
print(s.last, s.delta, s.initial_answer(), s.close())  # 1 1 0 3

rows = [(0,0), (0,1), (1,0), (1,1)]
d = discover(rows, [0,1,1,0], modulus=2, limit=4)
print(d.weights)  # (1, 1)
print(d.instrument.fold([2,3]).initial_answer())  # 1
```

For label L modulo m, each step adds L(next) − L(current). Consecutive terms cancel, leaving L(last) − L(first). Subtract the residue from L(last) to recover L(first). This is ordinary telescoping in a cyclic group. No prime modulus is required. The old count alone fails for three symbols, and the residue alone cannot distinguish a constant sequence from a round trip. Keep the count when it is required.

The constructor labels exact typed answers by first occurrence. Equal labels must determine equal requested answers. With identity=True each symbol must instead remain distinct. This yields a sufficient minimum alphabet for the specified initial observation on unrestricted streams with a common possible endpoint. With the full alphabet the residue needs as many possible values as storing the first symbol directly. A direct register can be cheaper.

Two consecutive disjoint chunks compose by adding their residues and the directed difference across the seam. Changes add with one extra change when the seam endpoints differ. With injective labels this agrees with scanning the concatenation, hence is associative. Coarse labels can leave a seam ambiguous. The method rejects ambiguous seams and requires global injectivity for close, conservatively declining even some individually decidable closures. Use the same instrument instance throughout. Segment values are trusted summaries emitted by fold or then, not authenticated stream histories. Use nonempty ordered streams, exact integer symbol indices and immutable typed answer tuples or atoms. No missing edges, recoding or unannounced resets.

## Discover under constraints

The example synthesizes a sum of two features modulo two that preserves the required observation. Neither feature alone works. Each failed candidate contributes a pair of rows that future encodings must distinguish. A later candidate violating that constraint can be skipped before building all its labels. Recompute every winning label and check every fiber independently. To check exhaustion, verify each recorded pair needs separation and every weight vector collides on some recorded pair.

A three-vector budget here gives unknown. Requiring identity exhausts all four vectors modulo two. Modulo four, weights (1,2) work. Exhaustion only concerns these weighted sums over these rows and this modulus. The search is exponential in feature count. The limit counts candidates, not time. Stream operations count constant many arithmetic updates per symbol. Lookup and seam checks can scan the alphabet. Neither efficiency nor discovery beyond this family is claimed.

The contribution here is a bounded executable construction and search interface. The group arithmetic, finite enumeration and collision constraints are established methods. See the [representation-change background](SELECTION.md).
