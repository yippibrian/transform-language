# Recognizing structure and deciding when to switch

Run `python3 -m checked_views.selection_demo`. A twelve-position dial advances by one and reports parity. A six-position window loses the distinction between 1 and 7. That loss is harmless for parity and tick. It prevents answering whether the original position was 7. Change the observation and rerun the entire check before deploying the old translation.

In [the demo](checked_views/selection_demo.py) the folded path requires calibration. A second path computes parity directly. Even with equal final keys, the two routes retain different authority requirements. The program prints the ordered steps, the light at position 7 (1), the next outcome and key (None and (0,)), then three decisions. Under the stated illustrative costs the direct path wins for one use, ties at six and the cached path wins at seven. Removing authorization, tightening memory or adding repairs can reverse the choice. These numbers are examples, not measurements.

## Mathematical contract

* [laws](checked_views/selection.py) checks closure on a supplied finite domain and then tests commutation and association by enumeration. Time is cubic and table space quadratic. Missing closure leaves both other questions unknown. Keep callbacks deterministic and pure.
* Supply aligned views on the same states and directed candidate edges. Use distinct Python dictionary keys for state IDs. Coordinates, observations and outcomes use integers, strings, bytes, booleans, None or nested tuples. These checks tag atoms so True and 1 stay distinct. The ordinary lower-level Python APIs use Python equality.
* `routes` tries simple paths to the target up to a given edge depth. At each step, the next description must be constant on every current fiber. A reverse collision records a lost distinction. Only the final description runs the operations. Every pair sharing a final key must agree on observation, action outcomes and next keys. Induction then gives agreement for every finite permitted sequence. A failed prefix has no executable route. Empty search results alone establish no impossibility. The search can grow exponentially. Iteration snapshots all view rows on first advancement. Changes between yields have no effect. Start a new search after any change.
* Use `route.translate` once, then `answer` and `step` on target keys. `route.loss` aligns with the successfully constructed translations. A failure identifies the edge or final operation to revisit. Names and requirements describe dependencies. Keep different paths separate even if the same description is reached. No inference is made about hidden state, missing operations or populations outside the table.

## Prospective decision

Call `route.option(cost)` to bind the path's mathematical result and required permissions. `select` considers only verified, authorized entries that meet memory and minimum quality. A missing profile excludes that option. Without an eligible direct baseline it abstains. Ties prefer direct computation. Use integer units throughout. Total equals build + migration + verification + queries × query cost + updates × update cost + changes × repair cost. Include search overhead where incurred, recurring checks in unit costs and the compound peak in the path profile. Use remaining costs for a continuation decision. Quality is a caller-defined higher-is-better measure.

This is an advisory calculation over trusted statements, not access control. Authorization to construct or inspect data must already exist before calling any checker. Enforce permissions separately at use. Verify solver correctness, decoding, quality, measurements and scope externally. Recheck on changed requirements, evidence permissions or data. Distinguish an interrupted measurement from a completed failure. No timeout is a measured success time.

## Precedents and limits

[Korf 1980](https://www.sciencedirect.com/science/article/abs/pii/0004370280900338) described executable representation transformations, inversion and composition. [Korf 1985](https://www.sciencedirect.com/science/article/pii/0004370285900128) studied learning useful operator sequences and the cost of acquiring them. Our paths are supplied candidates. We do not learn macros here.

[Fink 1995](https://www.cs.cmu.edu/~eugene/research/full/systematic-approach.pdf) examines designing changes for specified purposes. The [1999 thesis](https://www.csd.cmu.edu/sites/default/files/phd-thesis/CMU-CS-99-150.pdf) and [2003 book](https://www.cs.cmu.edu/~eugene/research/full/rep-full.pdf) develop representation changes, compatible solvers and their selection. See also [method selection](https://www.cs.cmu.edu/~eugene/research/full/auto-selection.pdf) and [representation evaluation](https://www.cs.cmu.edu/~eugene/research/full/rep-eval.pdf). Their scope includes empirical strategy selection beyond this small prospective cost model.

The mathematics of factorization through a quotient is established. The [tests](checked_views/test_selection.py) exercise our implementation on bounded examples. Whether these checks help an independent reasoner choose a better method on unfamiliar problems remains open.
