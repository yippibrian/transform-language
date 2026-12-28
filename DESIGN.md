# How much of the computation can a word carry?

[First word and comparison criteria](REPRESENTATION.md)

Consider a triangle moving around a hexagon. Six contacts bring it back to its start. A marked triangle inside has turned once clockwise. Outside it has turned three times clockwise. The endpoint and final orientation alone conceal this difference. If the question includes accumulated spin, the representation must preserve a lifted angle. If the question concerns only which side touches next, the contact count modulo three suffices.

## Design principles

A letter has a permanent identity, numerical assignment and alphabet membership. Record which alphabet and version supplied it. Two equal integers can have different types. An alphabet can carry relationships such as adjacency, addition, reflection or a group action. For a particular application say which operations are defined and which distinctions matter. We have no universal definition or prescribed layout for every application.

A **context** states how to read a letter and where a transformation applies. In [the contexts example](contexts/README.md), atom 5 advances five ticks, scales a slope of 5 to 1 modulo 12, or generates a new wheel of size 60. The atom survives unchanged. A point on the new wheel has its own identity. To transfer j from n to m at equal angle, require n to divide jm. The old point 5 maps to 25. New point 26 has no exact preimage. A remainder operation answers a different question. Tag stored answers with the descriptor, interpretation, observation and source revision. Never infer authority from a numerical key.

A **word** can be a description, a point, an action or a summary. The original [Fold–Spin sources](history/README.md) motivate preserving quotient as well as remainder. For a positive period d, writing x=qd+r with 0≤r<d makes the carry in addition part of the turn count, including on negative inputs. Dropping q loses winding. Keep the source conventions when replaying historical programs. This example does not prescribe a new serialization for them.

## What geometry can do

In [contact](contact/README.md), combine axial displacement p, signed heading h in sixth-turns and contact count k. To append (q,j,l), the result is

    (p + R^h q, h+j, k+l)       R(x,y) = (−y,x+y)

Translation occurs in the moving frame. Reversing the order generally changes the endpoint. Three alphabets read the same motion. The track reads h mod 6, the triangle reads side k mod 3 and spin h−2k, and an ideal 12-to-20 gear coupling reads marked phase (5h+6k) mod 30. A full circuit can reset some marks while winding persists. Subtracting two prefixes in the correct frame skips the intervening contacts. None of these outputs reconstructs every pivot or proves clearance on an arbitrary route.

Nested rotations require the parent frame. Adjacent folded faces require a shared hinge and an order of application. The rational hinge example checks lengths and order effects. It does not solve general folding. A useful extension would infer which interactions close exactly when ratios, pivots or admissible contacts change.

## Generating a space

The bounded descriptor in contexts factors each axis size into powers of 2, 3 and 5. Axis coefficients generate steps and modular jumps ax+b. Concatenating compatible axes produces a product with newly generated points and edges. Composing a jump with cx+d applied second gives slope ca and offset cb+d on a common modulus. A translation t commutes with a jump precisely when (a−1)t vanishes modulo the size. These identities can generate a table or replace its entries with arithmetic. An arbitrary seam or conditional rule needs additional data. A compact generator can still generate a large table.

## Discovering what to keep

1. Specify inputs, outputs, permissible contexts, future changes and verification duties. For a small finite model start with classes of equal visible answers.
2. Split by definedness and successor class under each admissible elementary context. For binary composition test both argument positions against every constant. Retain the separating operation and follow its earlier witness. At stability, induction on context construction proves interchangeability within the chosen grammar.
3. Compute products on representatives and check independence from the representative. Inspect symmetries and fibers before assigning numbers. For example, separate charts modulo 12 and 16 identify one compatible point on 48 positions. For two points they can forget which residues belong together. A matching bit repairs a doubleton fiber, but updating that bit autonomously is a stronger demand.
4. Compare candidate numerical actions, table lookup, raw data, conventional indexes and mixed schemes. Include any complement needed for recovery. Check small domains exhaustively and larger ones with independent oracles and held-out traces. Minimal class count need not minimize execution time.

The [SQLite machine](MACHINE.md) retains a full undirected partition because every pair is observable. [Cyclic repair](cyclic/README.md) separates the answer from future corrections. Masks 1127 and 1126 have identical port distances until an edit exposes the missing alternative. Update local repair information even when propagation stops. A still-correct distance can also need a fresh path witness. Retain the graph for stronger requests.

These are design commitments and bounded demonstrations. [Historical studies](studies/README.md) explore automatic discovery and adaptation. They do not establish a general synthesizer, execution engine or preferred instruction set.

## Research hypothesis for AI

An AI given these contracts might discover a representation in which an operation becomes simpler, then transfer the result as a small description, composition law, witness and executable check. The difficult test is whether another researcher can use it on unfamiliar inputs without reconstructing the original reasoning.

A future comparison could randomize matched unseen tasks across isolated sessions with the same model, compute budget, examples, mathematical facts, compiler, solvers and conventional libraries. Compare ordinary tools with an equally informed group also using the Transform Language descriptions. Include a plain-text version of the same hints to isolate format effects. Separate search and preparation cost from downstream execution. Blind independent evaluators to condition. Score correctness, counterexamples, exact recovery when required, total effort, and reuse by a fresh AI and a human on changed tasks. Include tasks where direct arithmetic should win. Control leakage and repeated attempts before interpreting any difference. This is a proposal only.
