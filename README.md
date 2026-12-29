# Transform Language

Transform Language investigates how mathematical representations can participate in computation, composition and discovery while preserving the distinctions needed for later operations, verification and correction.

## Your first word

Walk around a regular hexagon with a marked gear. Will the mark come home when you do? Run `python3 -m contact.first_word` from here with Python 3.10+. Press **6** then Enter for a lap. Try five laps. Use **0** to reset and Enter alone for one side.

The first letter belongs to Heading v1 (A–F permanently mean 0–5 sixth-turns). The second belongs to Count v1 (p–t mean 0–4 contacts modulo five). Add each place on its own dial. Starting at Ap, one side adds Bq. A lap adds Aq, so the heading returns but the mark advances six ticks on a 30-tick dial. Five laps restore Ap. Even Ap cannot tell you how many laps elapsed.

Open the [interactive contact diagram](contact/index.html) locally. Try 3, 5, 6 and 30 completed contacts inside. A side is the labeled triangle edge resting on the track. Position here means the starting vertex of the directed track edge.

| Steps | Position | Heading | Side | Gear tick | Word |
|---:|---|---|---|---:|---|
| 0 | home | east in engine coordinates | AB | 0 | Ap |
| 3 | opposite | west | AB | 3 | Ds |
| 5 | one short | −60° | CA | 25 | Fp |
| 6 | home | east | AB | 6 | Aq |
| 30 | home | east | AB | 0 | Ap |

Five steps restore the count letter alone. Six restore position and heading together because this track is regular. On an open straight track one forward step keeps heading but changes position. The picture uses its own initial angle. After 30 inside steps the triangle has spun five turns clockwise. A reset and five laps look alike. Recovering the route needs a log or a known schedule plus its length. Even total spin generally misses the order of turns.

The [contact engine](contact/README.md#turning-carrier-and-gear-phase) tracks the vertex and triangle separately. The word alone computes the ideal follower phase. [Why two letters?](REPRESENTATION.md) The same information on one dial makes different questions easy to ask.

## Start with motion

Read [the design](DESIGN.md) and try the three independent demonstrations with Python 3.10+ from the repository root. Open each folder’s index.html locally for the interactive view.

| Run | Question |
|---|---|
| [`python3 -m contact`](contact/README.md) | What can a triangle rolling inside or outside a hexagon tell us about orientation, winding and a coupled gear? |
| [`python3 -m contexts`](contexts/README.md) | How can the same permanent letter generate a new space? |
| [`python3 -m cyclic`](cyclic/README.md) | Why can an unchanged answer still require a repair? |

Read [performance evidence](PERFORMANCE.md) before choosing a representation. See [the replay shelf](studies/README.md) for earlier exploratory programs and [research navigation](RESEARCH.md) for proofs, open questions and ownership. The demos share mathematical questions and operate independently of SQLite.

## Representational capability

The original idea was to make the spelling of a word carry mathematical structure on which transformations can act. The three demonstrations extend that idea: judge a representation not only by what it can answer now, but also by what it allows a machine or operator to do next.

| Demonstration | Capability carried by the representation |
|---|---|
| [Contact](contact/README.md) | Compose motion summaries in their moving frames without replaying every contact; recover an interval from complete prefixes under the stated schedule. |
| [Contexts](contexts/README.md) | Change a typed representational space as well as a value within it; distinguish exact transfer from a lossy or differently interpreted operation. |
| [Cyclic](cyclic/README.md) | Retain surviving paths needed for future deletions, even when the current distance answer has not changed. |

These are complementary aspects of one design question, not a single implemented algorithm. **Transformational completeness** is relative to a declared family of operations and observations: the representation must preserve their applicability, results and the distinctions needed for subsequent permitted operations. A correct present answer alone need not meet that contract.

See [the design principles](DESIGN.md#representational-capability) and [the precise representation contract](REPRESENTATION.md#transformational-completeness). The examples neither establish a universal language nor show that a word representation is always smaller or faster.

## Try the connectivity machine

Use Python 3.10+ and a new SQLite file. No package install.

```sh
python3 machine.py network.sqlite init 8
python3 machine.py network.sqlite edit 0 '[[0,4],[4,2],[1,3]]'
python3 machine.py network.sqlite edit 0 '[[1,3]]'
python3 machine.py network.sqlite ask 0 2
python3 machine.py network.sqlite audit
```

The first replacement changes a path while preserving connectivity. Only one summary is recomputed. The second cuts a track, recomputing four summaries. The last query reports disconnected. Try replacing leaf 0 with `[[0,2],[1,3]]` to restore service.

| Start here | Status |
|---|---|
| [Walkthrough, proof and storage model](MACHINE.md) | Maintained four-port undirected series machine |
| [Build and test](DEVELOPMENT.md) | Run `make check` before changes |
| [Comparison](RESULTS.md) | Exploratory replay with conventional baselines |
| [Research, prior art and next decisions](RESEARCH.md) | Broader program and mathematical owners |
| [Source gallery](history/README.md) | Historical and experimental code, no supported build guarantee |

The four-port machine is the first exercise. Its fixed interface excludes arbitrary spatial boundaries. A partition answers connectivity and cannot supply the path, its length or permission to inspect it. The contact and context demonstrations exercise different mathematical contracts.

## Original experiments

An experimental operational language: **make the spelling of a word encode the logical structure on which transformations act.**

Inspired by the constructive questions raised by symbolic geometry, letter procedures, mixed-radix registers, and representation-first information design. This is a modern experiment, not a reconstruction of any historical language or ritual.

## Early experiment navigation

- [Experiment 001](#experiment-001-relational-words) covers Cartesian order words and rotations.
- [Experiment 002](EXPERIMENT-002.md) covers exact Boolean relations, selected typed path rules and a synthetic grant checker. Missing rules leave conclusions unresolved. The checker assumes authenticated inputs and evaluates only the supplied chain.
- The [coordinate study](COORDINATE-EXPERIMENT.md) examines factorization, lattice constraints, mixed-radix carry and workload-dependent costs. Its historical comparisons are separate from the typed rules.

## Experiment 001: relational words

Represent the relationship between two points A and B in a three-axis coordinate frame as `A:word:B`. Each letter is a set of possible signs of the corresponding coordinate difference A minus B, ordered X, Y, Z. The names A and B are external identifiers; the executable prototype takes just the words, and composition requires the caller to connect the same intermediate entity in the same frame.

The eight relation letters encode three bits (less, equal, greater), hence all subsets of the three atomic relations:

| Letter | Meaning |
|---|---|
| n | impossible (empty set) |
| l | less than |
| e | equal |
| p | less than or equal |
| g | greater than |
| d | unequal |
| q | greater than or equal |
| a | any / unresolved |

For example, `A:lgg:B` says A is below B on X, above B on Y, and above B on Z. Words with any empty coordinate are canonicalized to `nnn`. There are 27 atomic direction words and 344 distinct Cartesian relation meanings (7^3 + 1), including the empty relation.

### Operations

| Operation | Example | Meaning |
|---|---|---|
| Converse | `lgg -> gll` | Exchange A and B |
| Rotate | `lgg -> llg` under `yXZ` | Change coordinates by a proper quarter-turn about Z |
| Compose | `lgg + leg -> lgg` | Eliminate the common intermediate point B |
| Compose | `lee + gee -> aee` | Opposing signs leave magnitude-dependent X unresolved |
| Meet | `lee & gee -> nnn` | Detect mutually incompatible assertions about the same pair |

Rotation is a signed permutation of letter positions. A frame word specifies the source axis of each output coordinate; lower case reverses its polarity. Only determinant +1 frames are allowed. The 24 proper rotations are the cube/octahedron symmetry group. Composition and meet operate letterwise; they are not mere rearrangements.

The 27 atomic words separate under this group into orbits of size 1, 6, 8, and 12: the zero displacement, axial directions, body-diagonal directions, and face-diagonal directions, respectively. The direction sets have the same incidence directions as the center, cube face centers, cube vertices, and cube edge centers. This is a concrete geometrical invariant, not a numerical correspondence inferred from historical materials.

## Run

Requires Python 3.10+ and no third-party packages.

```sh
python3 transform_language.py demo
python3 transform_language.py compose lgg leg
python3 transform_language.py compose lee gee
python3 transform_language.py rotate lgg yXZ
python3 transform_language.py frames
python3 typed_relations.py
python3 -m unittest -v
```

## Verification and limitations

The full suite includes nine spatial tests, seven [typed relation tests](test_typed_relations.py) and four [coordinate tests](test_coordinate_experiment.py). These finite checks establish no general reasoning or performance advantage.

The nine spatial test methods cover, among other things:

- all 64 single-letter composition pairs against an arithmetic reference over independently enumerated triples of scalar values;
- all 64 single-letter conjunction pairs, 512 raw words for converse and empty propagation, and 512 alphabet composition associativity triples (8^3 letter choices);
- 648 comparisons of rotated atomic words against numerical vectors (27 words × 24 frames);
- closure and action checks on all 576 pairs of proper rotation frames;
- 17,496 composition/rotation covariance checks (27 × 27 × 24);
- the four atomic-word orbits and explicit rejection of reflections.

Three ordered values suffice to witness all weak orders of three scalar points. The single-coordinate composition is exact over real-valued points; independent coordinates give exact Cartesian product relations. The tests do not establish general theorem proving, full satisfiability of multi-entity constraint networks, preservation of cross-coordinate correlations, or a more efficient implementation than standard encodings. The underlying point relation algebra and cube rotation group are established mathematics; no novelty or historical derivation is claimed. The experiment asks whether combining them into a compact executable *word representation* is a useful design approach.

The model uses letters that denote immediate order possibilities, not the full natural-language semantics of a proposition. Projection, mixed-radix carry, a historically meaningful 72-state model, and richer relational grammar are not yet implemented.

## Original research questions

The coordinate study addresses parts of questions 2–5. Experiment 002 records two-premise inferences but provides no general constraint network.

1. Extend to entity-labeled statements and a constraint network with explicit context, inference receipts, and independently checked inconsistency witnesses.
2. Introduce cross-coordinate relations and test exactly which information Cartesian words lose.
3. Compare word operations against an equally expressive numeric or conventional graph representation for readability, composition cost, and error rates; do not assume the word interface wins.
4. Investigate when a new coordinate system materially simplifies a task. Test alternative representations on held-out tasks.
5. Compare carefully bounded historical examples only after defining their attested inputs, operations, and success criteria. Keep speculative historical correspondences separate from constructive results.

## Research source archive

See the [source gallery](history/README.md) for Fold–Spin, numerical alphabets, indexing and panel prototypes. These snapshots are separate from the experiments above.

[Run the sustained frame and diagnostic workload](SUSTAINED.md) to inspect discovery, repair, return and conventional comparisons.
