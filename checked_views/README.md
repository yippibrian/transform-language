# Constructing representations

[Representation lifecycle](../LIFECYCLE.md) connects alternative selection, contract changes, refinement, coarsening, verified migration and typed communication. Run `python3 -m lab.evolution` from the repository root for two worked systems.

Checked views is the experimental implementation of Transform Language's [central representation-design principle](../README.md#theory-and-implementation): design a representation and its operations together, retaining the distinctions its contract requires. Its small Python vocabulary supports declaring axes and views, specifying observations and transformations, composing actions, checking sufficiency, returning counterexamples, and refining views. The replayable finite format in [lab](../lab/README.md) records selected constructions as data.

This is a bounded deterministic checker, not a general-purpose language or a proof system for infinite domains. The domain-specific mathematical examples retain their own laws; this vocabulary provides a shared method for testing their finite representations. Start in the directory containing checked_views with Python 3.10 or newer. Only the standard library is required.

    python3 -m checked_views.demo
    python3 -m checked_views.instrument
    python3 -m unittest discover -s checked_views -t .

The first command uses the existing Transform Language relation algebra. Of the 344 normalized meanings, two words aaa and gaa both fail the strict X-less test. Reversing them gives different answers. Retaining the X letter repairs that query. See [the original contracts](../REPRESENTATION.md) and demo.py.

## From a question to a representation

A **view** maps source states to tuples. States sharing a tuple must agree on
the requested observation. For each permitted operation they must also agree on
the visible outcome and the next tuple. This makes the operation well defined
on the tuples. Applying that argument repeatedly covers every finite sequence
of the declared operations.

Try this independent example from the repository root.

~~~python
from checked_views import Axis, View, projections, traverse

states = range(8)
grid = View(states, (Axis("row", "space"), Axis("column", "space")),
            lambda i: divmod(i, 4))
observe = lambda i: i % 4
moves = {"step": traverse(states, cyclic=True)}
column, = projections(grid, observe, moves)
print(column.check(observe, moves).step((3,), "step"))  # (True, (0,))

moves["step"] = traverse(states, cyclic=False)
print(column.distinguish(0, 4, observe, moves))  # four steps
fixed = column.refine(Axis("end", "context"), observe, moves)
print(fixed.check(observe, moves).step(fixed.codes[7], "step"))  # (False, (3, 1))
~~~

On the fourth step, state 3 advances and state 7 refuses. With wraparound
their columns would still agree. Here the original row is one explanation for
the extra distinction. Compare `fixed.factor(grid)` and `grid.factor(fixed)`
to verify that explanation without relying on the numbering of the new axis.

* **Choose** with `projections`. It enumerates inclusion-minimal sufficient
  nonempty subsets of the supplied axes. Several answers may work. It does
  not search arbitrary formulas or minimize execution cost. The default width
  limit is ten because subset enumeration is exponential.
* **Diagnose** with `check` and `distinguish`. Check for a `Failure` before
  using a table. A shortest separating trace may be empty if observations or
  keys already differ. `None` means the pair agrees for all permitted futures.
  Pair search can visit quadratically many state pairs.
* **Change** a key using `compose`, add a source feature using `extend`, or
  split existing classes using `refine`. Repeat the check whenever the
  observation or allowed operations change.
* **Reuse** a checked transition with `use`. To store and rebuild finite
  constructions, follow the [recipe guide](../lab/README.md) and the
  [source layout](../lab/SURFACE.md). The source population stays available
  while constructing a view. A compiled table alone may have discarded
  information needed to change its contract.

## Build a cyclic instrument from algebra

Run the remaining Python blocks in order in one interpreter.

~~~python
from checked_views import Axis, Tower, View, Failure, orbit, sequence, use, traverse, transport

r, i = Tower().root("i", -1)
r, u = r.root("u", i)
advance = lambda z: r.mul(z, u)
states = orbit(r.lift(1), advance, 8)
rank = {z: (j,) for j, z in enumerate(states)}
phase = View(states, (Axis("phase", "cyclic"),), rank.__getitem__)
turns = phase.check(lambda z: z == states[0], {"turn": lambda z: (True, advance(z))})
print(turns.step((7,), "turn"))    # (True, (0,))
~~~

The orbit constructs eight distinct powers. The checker requires the next state to remain in the population. Multiplication supplies the closing edge. The table can be used without a tower or the original elements.

~~~python
line = View(turns.observations, (Axis("index", "linear"),), lambda k: k)
grid = line.reshape((Axis("row", "spatial"), 2), (Axis("col", "spatial"), 4))
turn = use(turns, "turn")
actions = {"next": turn, "pair": sequence(turn, turn),
           "stop": traverse(line.codes, cyclic=False)}
machine = grid.check(lambda k: k, actions)
print(machine.step((1, 3), "pair"))  # ((True, True), (0, 1))
print(machine.step((1, 3), "stop"))  # (False, (1, 3))
payload = dict(zip(line.codes.values(), "abcdefgh"))
print(transport(payload, line, grid)[1, 2])   # g
~~~

A row ending does not create an edge. An axis names a coordinate and describes its role. The declared actions give that coordinate operational meaning. The tuple order represents logical axes, with no implicit wire format. To store data, retain the route and axis order separately. Try changing the route to a path around the perimeter. instrument.layouts uses a reflected binary Gray route on three axes. instrument.geometric_demo compares all cube edges with just the transported cycle.

## Ask for less, then change the requirement

~~~python
parity = line.compose((Axis("odd", "predicate"),), lambda k: (k[0] % 2,))
print(parity.check(lambda k: k[0] % 2, {"turn": turn}).step((1,), "turn"))
home = turns.observations.__getitem__
bad = parity.check(home, {"turn": turn})
print(bad.left, bad.right)
fine = parity.refine(Axis("part", "local distinction"), home, {"turn": turn})
print(len(fine.check(home, {"turn": turn}).observations))  # 8
print(fine.factor(line)[fine.codes[(3,)]])  # (3,)
print(isinstance(parity.factor(line), Failure))  # True
~~~

Today only zero is home. Every phase can eventually be singled out by a suitable number of turns. Refinement starts with the old key and observation. It repeatedly splits classes by visible outcomes and destination classes until stable. Any stable refinement must respect every split, so the result is the coarsest stable refinement of that starting key. It never merges an unnecessary old distinction. Begin with a constant key if you want to allow all merges.

## Replace an opaque distinction by a mathematical description

For a block of samples let Q be the sum of squares. Asking for energy after adding one to each sample can distinguish blocks of equal energy. Try this independent exercise before looking at instrument.signal.

1. Enumerate short integer blocks with itertools.product. Use a one-axis view keyed by Q.
2. Add a query action returning the shifted energy and the unchanged block. Inspect the failure, then refine it.
3. Propose a feature S. Append it with view.extend(Axis("S", "candidate"), feature).
4. Try auto.factor(named) and named.factor(auto). If both succeed the reachable keys translate in both directions. Check both action tables as well. Translating a key does not prove that two differently defined actions agree.
5. Change the query to energy after squaring each sample. Save a separating pair as a regression test. A sample population alone cannot justify extrapolation to other lengths.

## Compose generators and change laws

~~~python
q, a = Tower().radical("a", 2)
q, b = q.radical("b", 3)
same, c = q.radical("c", 6)
print(same is q, c == q.mul(a, b))  # True True
f, t = Tower().extend("t", 1, 1)
print(f.power(t, 10).coefficients)  # (34, 55)
~~~

Tower.extend(name,c,b) adjoins a commuting formal generator satisfying t²=c+bt over the prior tower. Each new basis is the old basis followed by that basis times t. Elements carry the full ordered rules. Earlier elements can be lifted through compatible prefixes. Use integers and fractions.Fraction. No floating approximation or automatic field assumption is involved. With c=1 and b=1, multiplication by t sends (x,y) to (y,x+y). Change b to 2 and rerun the construction. The same power orbit operator constructs the recurrence and the cyclic example.

Tower.root(name,d) abbreviates the formal relation t²=d. A supplied witness is checked by squaring and reused without adding an axis. A formal root does not choose a complex branch. Successive roots of i produce elements of orders 8 and 16. In a tower already containing i and √2, (1+i)√2/2 is a witness for the first root. See test_instrument.py. An unnecessary formal extension can introduce zero divisors.

Tower.radical handles positive integer square roots. Start from an empty tower and use this method consistently for independent positive axes. For a basis monomial with square w, a square d·w yields the candidate √(d·w)/w times that monomial. The search checks all existing basis monomials. It does not factor arbitrary polynomials or discover arbitrary dependencies in formal towers. A reused label is not added as a new axis. Keep the returned value yourself. Rank doubles per new quadratic axis. Keep towers small.

### Reduce the relation as well as its coefficients

~~~python
from checked_views import remod

z = remod(f, t, 5)
print(z * z == z + remod(f, 1, 5))  # True
~~~

The same defining relation holds after reduction. The modulus need not be
prime. Denominators in the coefficients and defining rules must be units
modulo that modulus. Addition and multiplication reject incompatible rules
or moduli. Keep the original tower if another modulus will be needed.

## Operator boundaries

| Construction | Contract |
|---|---|
| View(states, axes, encode) | Enumerate a nonempty population. Use immutable, hashable states and tuple keys with one coordinate per unique axis. |
| compose, project | Transform keys only, or select existing axes by name. Neither can restore discarded information. |
| extend, refine | Add source knowledge manually or infer local class labels from a finite operation grammar. This requires the retained population. |
| reshape, inverse, transport | Readdress distinct keys in first occurrence order using a bijective route. Payload transfer requires both views to be invertible on the same population. |
| factor | Construct a translator on reachable keys or exhibit two sources preventing translation. |
| orbit, traverse | Generate a distinct bounded prefix, or give a path an explicit end policy. Repetition needs a lap witness or a shorter prefix. |
| check, use, sequence | Compile a finite table, reuse a listed transition or chain total actions. Sequence records every outcome and continues after rejection. Define a different action for short-circuit semantics. |

Actions are trusted pure functions returning (visible status or answer, next source state). Model rejection explicitly. Include reconstruction targets in observations. Use hashable observations and statuses for refinement. For binary operations check all fixed partners on both sides. Do not mix keys Python equates, such as True and 1. Missing steps raise KeyError. Tables are not authorization or isolation mechanisms. Local class numbers depend on enumeration order. Never persist them as stable identifiers.

For reuse, save the construction and executable tests together. State the domain, observation, operation set, invariant, minimal failing pair if known, repair, direct comparator and invalidating change. Rebuild evidence for the next source population. Ordinary direct iteration is often cheaper when a single answer is all you need.

## Add or recover a distinction

`derive` computes one value per existing key. `extend` can consult the original
state. `join` aligns two views on the same population by state identity,
requiring distinct axis names across the result. Keep both parents available
for provenance and check the new contract even if both were previously useful.

```python
from checked_views import Axis, Failure, View, traverse

phase = View(range(6), (Axis("phase", "cyclic"),), lambda x: (x % 3,))
flagged = phase.derive(Axis("start", "flag"), lambda k: k[0] == 0)
lap = View(range(6), (Axis("lap", "count"),), lambda x: (x // 3,))
joint = phase.join(lap)
print(phase.factor(flagged)[(0,)])  # (0, True)
print(isinstance(phase.factor(joint), Failure))  # True
moves = {"next": traverse(range(6), cyclic=False)}
print(joint.check(lambda x: x % 3, moves).step((2, 1), "next"))  # (False, (2, 1))
```

See [the shared boundary example](../lab/boundary.py) and
[the executable checks](test_contribution.py). An added distinction can still
be unnecessary for a particular action menu.

## Can a simpler description replace a computed partition?

Run `python3 -m checked_views.explain_demo`. A four-stage process has two interchangeable carriers. Only completion is observed. Advance reports whether movement was allowed and stops at stage three. The classes are exactly described either by remaining steps or by two binary stage coordinates. Carrier identity is irrelevant. Starting at stages zero and one, two advances suffice to expose different completion answers.

Use `from checked_views.explain import behavior`. Supply a nonempty finite population, a pure observation function and total named actions returning (visible status, successor). Model refusal explicitly. Use stable hashable names and values with meaningful Python equality. Keep labels separate from control markers. Capture immutable callback results. The returned object combines the existing revision, checking and distinguishing operations. There are no additional replay opcodes.

* `model.table` executes over `model.partition` keys. `model.separate(x, y)` returns a shortest sequence exposing a difference in observations or statuses. An empty tuple means an immediate difference. None means no such sequence. Internal class identifiers must not serve as observations.
* `model.compare(keys)` checks proposed fixed-width nonempty tuple keys in both directions. A missing distinction comes with a shortest observable witness for that pair. A redundant distinction separates equivalent states. Both defects can occur together. Even if no distinction is missing, extra coordinates may have unstable updates. Recheck any over-detailed key with the original operation contract.
* `list(model.bases(features))` takes named feature functions on states. It finds inclusion-minimal exact descriptions, including the empty set when the behavior is constant. A feature varying within a class can never participate in an exact tuple description. Among the remaining features, a subset works precisely when every pair of classes differs on at least one selected feature. Each returned description is therefore a relabeling of the verified classes on this population. No returned basis means the proposed vocabulary is inadequate.

Search is exponential in the number of features (default limit ten). Separation can visit a quadratic number of state pairs. A compact explanation does not imply cheap evaluation or validity on a larger population. Compare a proposed direct rule with the table on new sizes and establish its assumptions separately. See test_explain.py for direct trace comparisons.
