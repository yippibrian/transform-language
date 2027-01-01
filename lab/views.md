# Named views

In a Python runner use `from lab.walk import run; run()`. In a shell use `python3 -m lab.walk`. Expect (True, (0,)) and (False, (3, 1)).

Import Axis, View, projections and transport from checked_views. Construct View(states,axes,encode) with a tuple-valued encoder. Axis(name,role) describes each column. The immutable codes mapping retains original source identities. Use view.compose(newAxes,transform) on old keys, view.extend(axis,feature) on original states or view.project(*names) for a subset. Use view.reshape((axis,size),...) to readdress distinct keys in first appearance order. Pass route= with a permutation of rectangular addresses to change placement. A radial coordinate can be (distance,direction) with a separate central address. Use an explicit encoder for a sparse shape.

Use projections(view,observe,actions) to propose minimal views. view.check(observe,actions) compiles the contract. view.distinguish(x,y,observe,actions) diagnoses a pair. view.refine(axis,observe,actions) adds context if needed. view.factor(target) returns a translation or Failure. view.inverse() rejects aliases. transport(payload,source,target) moves a complete key-indexed mapping when both views are bijections on the same population.

Change one parameter or transition at a time. Repeat the contract after each change. Role names document intent. Declare wrap, adjacency and dependency as actual operations. The finite mapping functions described in README are available too.

Use `a.factor(b)` to test whether the new coordinates follow from the current keys. Use `a.join(b)` for distinct axis names on the same states. Use `a.derive(axis, f)` to add a coordinate computed once per key. Recheck the result with `joined.check(observe, actions)`.

For lifecycle operations, view.alternatives(observe, actions, cost) ranks projections. next_view, evidence = view.evolve(axis, observe, actions, retain=True) wraps revision in a new view. view.migration_to(next_view, supplement=side_view) checks migration. See the shared lifecycle example in lab.evolution.
