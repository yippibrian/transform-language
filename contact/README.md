# Contact, nested motion and marked phases

Open [index.html](index.html) locally. This maintained MV010 demonstration follows marked objects across geometries. It uses a continuously rotating triangle around successive contact vertices. The gear inset is a separate ideal coupling, not a collision-checked physical assembly.

## Equal-edge rolling

Direct the supporting polygon so the equilateral triangle lies to the left of each oriented edge. Match edge lengths, mark the triangle's three vertices permanently and use the trailing-to-leading vertex direction. At a pivot the next material edge initially points 120° beyond the old one. If the supporting edge turns by δ, rotating the triangle about the shared endpoint through δ−120° aligns the next edge. A regular hexagon inside sweep uses δ=60°; outside uses −60°. The pivot is instantaneous contact without sliding. Clockwise outside is a different motion. One can verify admissibility at a regular corner by the swept sector. Inside, the 60° triangle sweeps 60° more, exactly filling the 120° interior wedge. All points stay within unit radius of the corner, inside the hexagon in that sector. Outside, the sweep spans the 240° external sector. rolling.py also samples the vertex half-plane tests at 121 instants per pivot. The test alone is not a general collision proof. During rolling, vertices pass through nonlattice positions.

General oriented contacts of convex regular polygons of side counts m and n with the same edge length use step δ−2π/m with δ=±2π/n when the next contact is admissible. After one boundary circuit the labeled body turns ±1−n/m times. Material side labels return after m/gcd(m,n) circuits. Interior clearance, equal contact length and the admissible pivot branch must be checked independently. Unequal edges or smooth rolling have different laws. Shared angular subdivisions describe possibilities, not physical admissibility.

## An exact triangular lattice word

Use axial basis (1,0),(1/2,√3/2). One sixth-turn maps (x,y) to (−y,x+y). Begin at a vertex facing east. Each step advances one axial unit along the current heading then takes a signed heading increment −1,0,1. The chain may follow a tessellation without lying on one solid. These arbitrary tracks are ideal contact schedules without a global obstacle model. A word W=(p,h,k) retains displacement, lifted heading measured in sixth-turns, and contact count. With rotation R, concatenate

    (p,h,k) ⋅ (q,j,l) = (p + R^h q, h+j, k+l).

This follows by applying the incoming pose to the child coordinates. Reversing the order of [+1] and [−1] yields (1,1) versus (2,−1), even though both have final heading zero. Nested frames compose by the same rule. The triple decodes side k mod 3, heading h mod 6, lifted body rotation h−2k, and labeled orientation (h−2k) mod 6. The initial world frame and the mark convention are fixed. For an interval between two prefixes rotate their displacement difference by the negative starting heading, subtract the lifted headings and use the index difference for k. This cancels the complete prefix. It cannot recover individual contact order. Whole-step heading and orientation counts do not encode continuous elapsed time or motion between contacts.

A tagged atom with value 5 stays the same when read as hexagon edge 5, triangle side 2, or tooth 5 of a 20-tooth wheel. Permanent membership does not imply coincident geometric points. For these motions side numbering advances with the contacts. Shape membership, step count and world frame are part of the contract.

## Turning carrier and gear phase

A driver with 12 teeth follows body rotation θ. A marked external follower with 20 teeth rides on a carrier at heading H. Relative rolling at the pitch circles gives 12(θ−H)+20(φ−H)=0 for zero initial phases, angles in turns. Hence with H=h/6 and θ=(h−2k)/6,

    φ = h/6 + k/5 = (5h+6k)/30.

This is a numerical relationship between alphabets. The follower can be read with two small multipliers and a remainder. No additional orientation integration is required. During a pivot, interpolate both angles linearly in the same contact parameter. An internal gear would reverse the relative sign. The gear graphic shows pitch radii and marks, not teeth meshing or a claim that this carrier follows the triangle passively.

At six inside contacts h=6 and θ=−1. Outside h=−6 and θ=−3. Both have zero displacement, the original labeled triangle pose and a marked follower phase of 1/5 turn. Five circuits or 30 contacts are necessary and sufficient for this full marked pose. Unmarked identical follower teeth show no difference after four tooth pitches. Lifted turn totals never reset. Removing the follower mark or adding accumulated spin changes the equivalence question. The bound is for pose, not history.

## Fold and hinge

The equilateral triangle apex at (1/2,√3/2,0) folded around its base through an angle with cosine 3/5 and sine 4/5 becomes (1/2,3√3/10,2√3/5). Coordinates (x,√3 y,√3 z) permit rational arithmetic. hinge.py conjugates this fold by sixth-turns to use six fixed axes through a shared origin and checks 1296 ordered triples against Rodrigues rotation, inverse and length. Axis order matters. Moving an axis with its parent requires transforming that axis too. These checks cover fixed world seams and shared origins. Arbitrary translated seams require origin offsets. Numerator and denominator growth means no general fixed-width guarantee. No performance advantage for fold arithmetic is claimed.

## Evaluation

rolling.py checked 9841 tracks of length 0 to 8, every binary split, and an independent floating rotation of labeled vertices and gear phase. benchmark.cpp uses 4096 generated turns and 32768 intervals of 1–128 steps. All methods return the same two displacement coordinates, heading, side, orientation, spin and marked phase. Methods 0 and 1 move three Cartesian vertices using trig or six cached rotations. Method 2 accumulates axial steps, 3 uses floating prefix coordinates with cached inverse rotations, 4 unpacked axial prefixes, 5 packed prefixes with a switch and 6 packed with two rotated basis vectors. The common readout uses the algebraic spin and phase for all seven. Cartesian displacement is rounded to the known lattice. Method 6 stores three signed integer fields biased by 4096 at 14 bits each. Contact count comes from the external indices. The 42-bit payload fits a native 64-bit word for these traces only.

The benchmark reports prefix payload, creation excluding trace generation and median batched cost per answer over five passes after warmup. The very small setup values for replay are clock-scale. The original run gave 404.9, 363.4, 42.5, 2.82, 5.26, 8.79 and 3.06 ns per answer respectively. Packed storage was 32776 bytes versus 98328 for method 3. Strongest Cartesian and exact batch results are close and can change order. These are not latency guarantees. Prefixes cost O(N) and require repair after an edit. The main savings come from factoring pose composition and not visiting the intervening contacts. A Cartesian method uses that same algebra. Integer axial motion removes intermediate trigonometry and rounding, while packing mostly changes storage. A six-entry basis table precomputes rotations. The physical motion is not made cheaper by its description.

## Run from the repository root

```sh
python3 -m contact
python3 -m unittest contact.test_contact
(cd contact && node check.js)
c++ -std=c++17 -O3 -Wall -Wextra contact/benchmark.cpp -o /tmp/tl-contact
/tmp/tl-contact
```

Python 3.10+ runs the numerical checks. Node and a C++17 compiler are optional. The benchmark checks all seven outputs before accepting timings. Construction excludes the query generator. A fixed trace enables prefix cancellation. Do not apply its ranking to mutable routes. The original archived timings above describe a single ARM64 machine. The original provisional package remains separate.
