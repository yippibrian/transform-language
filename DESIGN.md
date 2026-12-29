# Designing a word that does useful work

Suppose you have two walks and want the gear phase at the end of the second. You could replay every contact. Or you could keep a two-letter word for each walk. In the [hexagon example](README.md#your-first-word), three sides give **Ds** and another three give **Ds** again. Add the headings modulo six and the counts modulo five. The result is **Aq**, exactly the word for one lap.

Why does this work? Six increments of the carrier heading contribute 6 × 5 ticks to the gear. Five contacts contribute 5 × 6 ticks. Either change is invisible on a 30-tick dial. The arithmetic of each alphabet therefore discards whole turns that the gear reading would discard anyway. Building each summary from a list of contacts takes work. Once both summaries are available, combining them takes the same two modular additions regardless of how many contacts either walk contains.

## The alphabet supplies the mathematics

A letter has a permanent identity within a particular alphabet and version. Its numerical assignment lets us calculate with it. The alphabet tells us which calculations make sense. On a wheel, each position has two neighbors and addition wraps around. On an ordered line, the endpoints have different neighbors. Even if both alphabets number their points from 0 to 5, the same instruction to advance one place can have different domains.

A word can bring several mathematical systems into contact. In **Bq**, B belongs to a cycle of six headings and q to a cycle of five counts. Both have value 1. Their contributions to the gear differ because the coupling maps them into a third cycle in different ways. Reading the positions separately exposes the two periods. Reading them together gives the marked phase. The single dial sequence 0, 11, 22, 3, … makes a different fact easy to see. Since 11 and 30 have no common factor greater than one, the walk visits every tick.

An alphabet can also carry an order, a geometry or a group action. In [relational words](REPRESENTATION.md#experiment-001-relational-words), each letter specifies possible comparisons along one axis. The word `A:lgg:B` says that A has a smaller x coordinate than B and larger y and z coordinates. Exchanging the points reverses the comparisons to `gll`. A quarter-turn about z sends `lgg` to `llg` by swapping axes and reversing one sign. The symmetry acts directly on the description, even though we never supplied the points' coordinates.

## What kind of object is a word?

The gear word is a value that also summarizes a walk. A relational word describes a set of possible arrangements. A motion word can itself act on another motion. In [contact](contact/README.md), write a displacement p, a signed heading h in sixth-turns and a contact count k. Appending a second motion (q,j,l) gives

    (p + R^h q, h+j, k+l)       R(x,y) = (−y,x+y)

The first heading rotates the second displacement into the correct frame. This interaction explains why exchanging the walks can change the endpoint even when it leaves the gear reading unchanged. Keeping full motions also lets us cancel a known prefix in the correct frame. The gear word alone cannot recover the route.

### A word can describe a new space

In [contexts](contexts/README.md), the same atom 5 can advance five ticks on a 12-position wheel, multiply a slope of 5 to give 25 mod 12 = 1, or expand the wheel to 60 positions. The context selects the operation. Expansion returns a descriptor from which the program generates new points and moves. The atom keeps its identity throughout.

The new space changes what we can express. Old point 5 transfers to point 25 at the same angle. New point 26 lies between old positions. Reducing 26 modulo 12 would give a number but would lose the angle. In general, point j on an n-wheel transfers exactly to an m-wheel when n divides jm.

The interpreter supplies a bounded set of rules. It can combine compatible axes into a product and generate affine jumps x ↦ ax+b. A translation by t commutes with that jump exactly when (a−1)t vanishes modulo the axis size. We can find these symmetries arithmetically without listing every edge. An arbitrary seam or conditional rule can require extra data.

### A word can summarize a computation

In [synchronized selectors](SYNCHRONIZED-SELECTORS.md), two clocks determine how a run transforms a value. There are 616 possible starting states, but only 28 pairs of clock positions. Each pair selects a row giving the outgoing positions and two coefficients for the value transformation. To join two runs, follow the first row to the appropriate second row and compose their transformations.

This choice pays off during correction. An edit to an early run can change the starting phase of every later run. Their summaries already cover every incoming phase, so they remain usable. Only the edited run and its ancestors in the composition tree need rebuilding. If a clock transition could depend on the evolving value, the same 28 rows might no longer suffice. The row count alone tells us little about elapsed time.

## Designing in both directions

**Start with an operation and ask what must survive.** A triangle rolling inside a hexagon and one rolling outside can both finish a circuit at their starting pose. One turns clockwise once and the other three times. To report accumulated spin we must keep whole turns as well as the final angle. The [Fold–Spin examples](history/README.md) suggest a useful way to keep both. For a positive period d, writing x = qd + r with 0 ≤ r < d makes the carry from adding remainders part of the turn count, even for negative inputs.

**Start with a representation and ask what it reveals.** In the [coordinate study](COORDINATE-EXPERIMENT.md), 15 points lie in a diagonal strip. List the observed x and y values separately and pair them freely. You get 35 candidates. Now write each point as (x, y−x). Every combination of the new coordinate values is valid, giving exactly 15 points. The second coordinate reveals what stays fixed when both original coordinates advance together. A shared movement becomes a change to one field.

That observation suggests three distinct activities. **Using** the representation means updating x while keeping the difference fixed. **Selecting** it means deciding whether common movements matter more than tests on y, which now require addition. **Inventing** it begins with noticing shared movement and asking which quantity would stay fixed. For the crossed diagonals in the same study, every integer change of basis with an integer inverse still leaves extra combinations. Describing two lines separately works better there.

## Will the word still work after an edit?

In [cyclic paths](cyclic/README.md), two graphs can give the same distances until a deletion exposes a missing alternative. In the [connectivity machine](MACHINE.md), a changed route can leave the boundary partition unchanged. We can stop propagating the partition while still recording the changed route locally. A correct answer, a current witness and enough information for the next repair are distinct requirements.

To check a [finite model](DIAGNOSTIC-PARTITIONS.md), begin by grouping states with equal observations. Split a group whenever an allowed operation applies to only some members or sends members to different groups. For composition, test both positions against every partner. Repeat to stability and keep the distinguishing sequences. They explain exactly why a proposed summary failed. Agreement through longer compositions then follows by induction within the specified operations. See [transformational completeness](REPRESENTATION.md#transformational-completeness) for the scope of this test.

## What would a language contribute?

Modular arithmetic, group actions, coordinate changes and trees of composable summaries are established tools. The design ambition is to let a programmer specify an alphabet, express how its words interact with others and check which operations survive a change of representation. The demonstrations implement particular choices independently. Whether a language could help someone discover a useful alphabet or recognize when to replace it remains open.

A fair [cost comparison](PERFORMANCE.md) includes finding and building the representation, translating existing data, checking the answers and maintaining the result through edits. A compact rule can generate a large table. A revealing coordinate system can be slower than a direct lookup. Both facts matter when deciding what work to give the representation.
