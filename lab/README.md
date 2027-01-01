# Finite exploration · 0.1.0rc4

Use Python 3.10 or later and the standard library. Run from the extracted package root after extracting the ZIP. Nothing needs to be installed. Work in a copy. The commands below create new packets. Choose fresh filenames.

    python3 -m unittest
    python3 -O -m unittest
    python3 -m lab.start
    python3 -m lab.catalog
    python3 -m lab.example 1 > one.json
    python3 -m lab.example 2 < one.json > two.json
    python3 -m lab.example 3 < two.json > three.json
    python3 -m lab.example 4 < three.json > four.json
    python3 -m lab.catalog four.json

When available, run `shasum -a 256 -c SHA256SUMS` first. A digest identifies content. Obtain the outer pin independently. The catalog returns JSON with schema inventory/1. Look up functions in checked_views.finite unless a module is given. The package also exports Axis, Failure, Table, Tower and remod from checked_views. See the accompanying SURFACE.md for the programming interface and run `python3 -m lab.walk`.

## Using a Python-only runner

Use `from lab.walk import run; run()` for the introductory example. Use
`from lab.boundary import run; run()` for the boundary example. These work
when the package is on the import path, including inside a ZIP. Commands
starting with `python3` above require a shell.

## What does another coordinate add?

Keep the source states fixed. For two tuple-valued mappings A and B, use
`factor(A, B)` to test whether A determines B. A translation table means B is
derived on this population. A failure gives two states with equal A and
different B. This witnesses a new distinction, without implying statistical
independence or usefulness. Test the reverse direction too.

Use `combine(A, B)` to append coordinates by source identity. Both mappings
must cover exactly the same nonempty population with hashable tuples of fixed
positive width per mapping. Retain both original constructions and domains.
Test the combined key against the required observations and actions. Checking
either parent under another contract gives no guarantee about the new one.
The combined mapping is an in-memory value. The finite recipe format still
has one parent per derived item.

Run `python3 -m lab.boundary` in a shell. The example holds observations fixed
and changes only the last transition. Two states with the same phase remain
indistinguishable under wraparound. With an open end, three advances reveal
a refusal on one path. A flag computed from phase cannot repair this loss.
Adding local residual context can. The check concerns the specified finite
population and operations only.

## First investigation

Start with a finite list of distinct states. Give each state a tuple of coordinates and a required observation. Include every operation that a user can perform. Each returns a visible outcome and a next state, including on refusal. Require pure total functions on a closed population, stable hashable keys, observations and outcomes, and deterministic iteration. Python considers True and 1 equal. Avoid mixing such types.

In lab/start.py two rings of four sites have a distance and a direction. A shift by four exchanges rings. Compare cyclic progression with an open end. Expect sufficient columns [(1,)] and [(0, 1)] in that order. The projected pair 0 and 4 agrees forever in the first model. Four steps distinguish it in the second. Try changing the observation to distance or adding a jump. A routing history or completed prerequisites can be source coordinates. Model dependency by allowing a step only after its required predecessors, returning a rejection otherwise. Treat a varied parameter as part of the state if the explorer can change it during execution.

## Reference

* check(codes, observe, actions) compiles a Table or returns Failure with operation, left, right and disputed outputs. Table.step(key,name) returns outcome and successor key. use(table,name) makes that action reusable on keys. Never call a rejected candidate a checked operation.
* distinguish(codes,observe,actions,x,y) finds a shortest separating action tuple including the effects of visible keys. () means different now. None means indistinguishable within this contract. symmetry(...,perm) tests a supplied state permutation with fixed operation names, unchanged observations and consistent key relabeling. Test candidate shifts, reflections or component exchanges. This does not enumerate a group.
* subsets(codes,observe,actions) searches nonempty coordinate subsets up to ten columns by default. It returns all inclusion-minimal sufficient index tuples. Empty output can mean that no projection works. residual returns local class numbers to append, or {} if already sufficient. Recheck with the new key. A sufficient key can still lose the original state. factor(A,B) translates A keys to B keys or gives a failure. Check both directions for equal distinctions.
* traverse(path,cyclic=bool) creates a successor over distinct sites. sequence(*steps) continues after refusal and records each outcome. orbit(seed,advance,n) requires a distinct prefix. Check closure separately. Shape and action are independent.
* Tower().extend(name,c,b=0) returns a new commuting tower and generator t with t²=c+bt. Use lift, add, mul and power (nonnegative integer). root(name,d,witness=...) checks a supplied square root or adjoins one if omitted. radical(name,d) detects dependencies only for positive integer radical towers. remod(tower,value,m) reduces the element and its defining rules together, with + and * in the result. Use m≥2 with invertible denominators. No field guarantee. Use factories for canonical elements.
* quadratic.kernel.Q takes rational coefficients in order 1,a,b,ab with squares 2 and 3. followup.atlas uses bit masks on (-1,2,3,5,7,11,13). representative returns the signed class, scaled_product returns positive scale and class mask up to sign. character(d,p) accepts representatives and primes below 10000. Values +1, −1 and 0 describe split, inert and ramified cases for nontrivial quadratic fields. The trivial class gives +1. Use the discriminant at 2. transform_language exposes three-letter Cartesian order relations with alphabet nlepgdqa in increasing bit-mask order on less, equal, greater. Try normalize, reverse, meet and compose.

## Store, inspect and reuse

lab.example is the complete data-producing example. Start with p = dict(items={},sha256={}). lab.replay.append(p,name,spec,parent=None) returns a new packet. Use distinct ASCII identifiers starting with a letter, then letters, digits or underscores, at most 40 characters. The JSON item embeds its single parent name and digest. Each report records shape, class count, action names, key digest, validity and on failure a pair and shortest trace. lab.catalog.inspect(p) replays and lists these records. Look up the full construction with json.loads(p["items"][name])["spec"].

A source spec has op "source", axes as [name,role] pairs, keys as coordinate lists in state order, observe as an array and actions as a map from names to arrays of [outcome,nextIndex]. Use integers or short strings for atoms and zero-based indices. Derived specs have exactly op and args.

| op | args |
|---|---|
| reshape | [name,role,size] triples in product order, last fastest |
| project | retained coordinate names in target order |
| sequence | fresh name followed by 1–16 existing action names |
| require | object containing replacement observe and actions, including any still needed |
| refine | fresh [name,role] for necessary residual context |

replay(p)[name] returns axes, codes, observations, actions and report. capability(p,name) exposes a checked table only for valid contracts. A verified counterexample can be the parent of a repair. An inherited action is materialized from its recorded definition. Changing requirements replaces the action menu. Keep a new version and rebuild dependent items, even if they appear unchanged.

Persist an object with dump(p). To persist a rule, keep its applicability condition in the source contract and its proposed construction in a derived item. To persist a procedure, use dump(procedure(p,name)) for the ordered specs. Use apply(p,newRoot,newNames,steps) on a different source and examine every new report. An explicit require step replaces requirements even on a new source. Save explanations, proof scope and failed assumptions alongside the recipe in the host artifact system. No arbitrary Python is loaded from packets. For mathematical objects outside this finite format keep explicit construction source and tests as separately reviewed artifacts.

## Debugging and scope

If an operation leaves the population, extend the universe or specify rejection. For a lost distinction inspect both states, follow the trace, add an axis or change the proposed rule. An inverse requires injectivity. If a dimension search fails, first try the full source identity. Stale pins require rebuilding from the corrected parent. Reject invalid records without salvaging partial results.

Naive refinement can take O(actions × states²) time. Pair search can visit states² pairs. Subset search is exponential in width. Tower rank doubles per generator. Start small. Packets allow 64 items, 262144 total canonical item characters, 4096 states, 16 axes and 32 operations per model, with bounded sequence outputs. These are format limits, not a sandbox. Use process limits and trusted code. Finite success covers only the supplied cases. An explanation needs an independent argument and general claims need proof.

## Test a change of names

Run `python3 -m lab.relabel` or use `from lab.relabel import run; run()`.
The contract gives three positions, an end observation and one operation.
Advance moves one position or refuses at the end. Change the names, keep
the operation fixed, then translate the successor back to its position.
Compare the observation, the success flag and the decoded successor at
every position.

The deliberately faulty version treats a site named `None` as an end.
It builds a consistent table for its own rule, yet violates the original
contract when that site is in the middle. Testing only the last position
would miss the error. If any hashable label is allowed, represent absence
separately, for instance by a separate presence flag. Check distinctness
before building a Python dictionary because `False` and `0` compare equal.

## Evolving a finite contract

Run `python3 -m lab.evolution` for a changing bitmap index and a rolling window. Both start from counts, need detail for new writes, then drop updates and keep only presence. Use `--bench` for local times. The lifecycle API operates on trusted Python mappings outside the closed replay grammar.

From checked_views.lifecycle import alternatives, revise, reduce_table, migrate, communicate and verify_stream. Call alternatives(codes, observe, actions, cost) to rank every sufficient nonempty subset by cost(column_indices, table). Compare minimum width against inclusion minimality. Call revise(codes, observe, actions) to retain old distinctions and obtain .failure, .witness, .codes and .table. Set retain=False to minimize afresh. Call reduce_table(table, recode_answer, retained_action_names) to minimize using only old keys. migrate(old, new, supplement=side) plans a translation verified on aligned source states. If .route is supplement use .apply(old_key, side_key). Each input must be an exact tuple of its own declared width. Moving a coordinate between inputs is invalid. Direct and reload plans require an empty supplement. A direct plan takes only an old key. The reversible flag requires a direct plan with unique reverse determination. The target_determines_source flag by itself never guarantees a forward route. An unavailable route needs another source. With authoritative=True a reload plan takes (source_state,) instead.

communicate(table, key, operations, emit) returns (stream, final_key). Each allowed emitter receives the visible status and successor observation, returning a tuple of fields. Unlisted operations emit nothing. Compare a separately specified tuple of (zero-based input index, field) pairs with verify_stream(expected, actual). Use immutable tuple keys, pure closed operations, hashable observations and outcomes with meaningful Python equality. Tag types before building a table if equality would conflate distinct answers. These checks apply only to declared channels and states.
