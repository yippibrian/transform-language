# Python mappings

In a Python runner use `from lab.walk import run; run()`. In a shell use `python3 -m lab.walk`. Expect (True, (0,)) and (False, (3, 1)).

Use ordinary dictionaries from states to coordinate tuples. Keep column names and roles in a list. Build new dictionaries with {x:f(k) for x,k in codes.items()} for a coordinate change, {x:k+(g(x),) for x,k in codes.items()} to add a feature, or slice the tuples to project. For a rectangular layout use dict(zip(dict.fromkeys(codes.values()),itertools.product(*map(range,sizes)),strict=True)) then translate each key. Replace product with a permutation of sites for a custom route. Radial coordinates can be (distance,direction) with a separate central address. Map sparse shapes directly.

Import subsets, check, distinguish, residual and factor from checked_views.finite. Apply subsets(codes,observe,actions) to propose minimal index sets. Compile with check(codes,observe,actions). Diagnose a pair with distinguish(codes,observe,actions,x,y). Append any residual class numbers using a comprehension. For an inverse swap keys and values and verify unchanged size. For complete payloads check matching key sets and injectivity of both layouts before reindexing with factor(source,target).

Change one parameter or transition at a time. Repeat the contract after each change. Role names document intent. Declare wrap, adjacency and dependency as actual operations. The replay helper uses named columns for exchange. Ordinary tuples, dictionaries and other Python algorithms are available throughout.

Use `factor(a, b)` to test whether the new coordinates follow from the current keys. Use `combine(a, b)` on the same states. Use `values = {k: f(k) for k in dict.fromkeys(a.values())}` to compute once per key. Recheck with `check(joined, observe, actions)`.

For lifecycle operations, alternatives(codes, observe, actions, cost) ranks projections. evidence = revise(codes, observe, actions, retain=True) exposes the new mapping in evidence.codes. migrate(codes, evidence.codes, supplement=side_codes) checks migration. See the shared lifecycle example in lab.evolution.
