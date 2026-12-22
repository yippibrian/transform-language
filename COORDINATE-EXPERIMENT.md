# Can a change of coordinates remove a stored correlation?

Each fixture has an explicit set of valid integer points. Encode the points in a candidate coordinate system, retain each coordinate's exact set of values, and form their Cartesian product. Decode the product, counting addresses outside the image lattice separately from legal integer addresses outside the fixture. The identity basis is the baseline. The search enumerates all 104 unimodular two-by-two matrices with coefficients from minus two through two. Two explicitly motivated maps are also evaluated.

| Fixture | Valid points | Candidates in original coordinates | Best outcome |
| --- | ---: | ---: | --- |
| Independent square | 25 | 25 | The identity is exact. |
| Shared drift with bounded residual | 15 | 35 | The integer basis (x, y−x) gives exactly 15 candidates. |
| Integer diamond | 13 | 25 | The sum/difference map gives 25 candidates. A same-parity test retains exactly the 13 valid states. |
| Crossed diagonals | 9 | 25 | Every tested unimodular basis admits at least 16 extra states. |

For the shared-drift case, the new axes are independently bounded and every pair decodes to a valid point. No per-state relation is needed. A common increment of x and y changes only the first coordinate in the new basis. A threshold on the old y coordinate now uses the sum of the new coordinates. The benefit therefore depends on which operation is frequent.

For the integer diamond, the sum/difference map has determinant minus two. Its inverse divides by two, so the legal addresses have the same parity. This moves the dependence into one fixed lattice rule. It removes the need for a per-state lookup while retaining a rule involving both coordinates.

There is a stronger result for the crossed diagonals. Each nonzero linear coordinate varies on at least one of the two diagonals, so its marginal contains at least 2r+1 values at radius r. A unimodular integer basis decodes their whole product. The product therefore has at least (2r+1)^2 points, although the original union contains only 4r+1. Identity attains the lower bound of 4r^2 extra points. A union of two line descriptions remains a compact exact option.

Run with python3 coordinate_experiment.py and python3 -m unittest. These controls use exact integer marginals to test the representational question. Transform Language's sign words are coarser. This study does not benchmark reindexing or change the word runtime.
