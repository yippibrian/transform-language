# Transformations

[Home](README.md) · [Concepts](CONCEPTS.md) · [Geometry](GEOMETRY.md)

A transformation acts according to a declared mathematical law. It need not be a substitution on literal characters. Distinguish acting **within** a representation from **changing** the representation itself.

## Within a representation

| Operation | Example | Boundary |
|---|---|---|
| Advance | Increment each contact clock and wrap at its own size | Does not retain lifted counts |
| Converse | Exchange the entities in a relational word | Needs a common axis context |
| Rotate | Apply a signed permutation of the relation axes | Only proper rotations in the current relational API |
| Compose | Combine consecutive walks or eliminate the common entity in two relations | Requires compatible endpoints, frames or types |
| Meet | Intersect two constraints about the same ordered entity pair | A conflict yields the impossible relation |
| Multiply | Reduce products of basis terms using declared quadratic rules | Commuting generators; not arbitrary geometric algebra |

For example, the relational word `lgg` describes a point A that is below B on X and above B on Y and Z. Exchanging the points gives `gll`. Rotation and composition need no coordinates for the original points:

```python
from transform_language import reverse, rotate, compose, meet

print(reverse("lgg"))           # gll
print(rotate("lgg", "yXZ"))      # llg
print(compose("lee", "gee"))     # aee (opposing X signs leave X unresolved)
print(meet("lee", "gee"))        # nnn (incompatible)
```

The alphabet denotes sets of possible signs, not numerical distances. These are precisely defined operations on Cartesian order relations; they are not a general language for arbitrary geometry. See [relational words](REPRESENTATION.md#experiment-001-relational-words).

## Between representations

The [checked-view vocabulary](checked_views/README.md#operator-boundaries) exposes constructors over a finite source population:

| Constructor | Purpose |
|---|---|
| `View`, `Axis` | Declare source states, named coordinates and keys |
| `compose`, `project` | Transform existing keys or retain selected coordinates |
| `reshape`, `transport` | Readdress keys along a bijection or transfer payload between invertible views |
| `extend`, `refine` | Add a source feature or split classes until declared observations and actions agree |
| `factor` | Find a translator between reachable keys, or a pair preventing it |
| `orbit`, `traverse` | Construct a bounded sequence or a path with an explicit end policy |
| `check`, `distinguish` | Compile a checked table or find a counterexample / separating sequence |
| `use`, `sequence` | Reuse a compiled action and compose operations |

Names are reused across modules with different signatures: the relational `compose` eliminates an intermediate entity; `View.compose` changes coordinate keys. Neither should silently replace the other.

A finite action returns an outcome and a successor state. Rejection is an explicit outcome; `sequence` records each outcome and continues after rejection. A short-circuit rule would be a different declared operation. Checking requires trusted pure functions on a closed finite domain and compares every recorded source state. Refinement retains the starting distinctions and can split them; it cannot recover discarded data without a retained source.

For a complete worked example see [check and refine](GETTING_STARTED.md#2-check-and-refine-a-representation). For exact formal algebra beyond finite enumeration see [quadratic arithmetic](quadratic/README.md) and the [tower constructors](checked_views/README.md#compose-generators-and-change-laws).

## When a transformation fails

A representation may be sufficient for answering today's question but not tomorrow's. A typed interface should say whether an action is defined and which observations are supported. A counterexample names two states with the same key but different required behavior. It identifies a lost distinction, not necessarily a formula for the best replacement. A refined representation must be checked again.

A mathematical table is not an authorization mechanism. External side effects, caller authority, trusted input, and security policy belong to the surrounding application.
