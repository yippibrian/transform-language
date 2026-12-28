# When the value steers the frame

A modern extension of [inherited phase repair](COUPLED-TREE.md). The two clocks p,q have periods 7 and 4. Each command supplies pace h and offset b. On an even value x use x′ = 7x+b+p−q modulo 22, advance the clocks by h and 1, and rotate corner z by q+h modulo four. On odd x use multiplier 3, advance by −h and 2, and reflect z to q+h−z. Every right side uses incoming values. For example with p=q=0 and command (1,0), x=0 and x=1 steer the first clock to 1 and 6 respectively. A single destination per clock pair fails.

Only parity controls the branch and parity propagates without the full value. Use 56 keys (p,q,parity). Within each key carry an affine function modulo 11 and a square symmetry z ↦ sz+t. Compose by evaluating the right row at the left destination, multiplying coefficients and transforming offsets in order. This is associative by substitution. Recover x from its residue y in 0…10 by adding 11 exactly when parity disagrees. The frame acts on a marked corner, without modeling translations.

Each node holds 56 five-field rows. A conventional dense map needs 2,464 destination indices. These are logical counts, not Python byte or speed estimates. Direct replay uses no summaries. A 16-command tree recomputes at most four joins per replacement and stops at equal rows. A threshold guard such as x<10 separates 0 and 10, so this parity partition would need revision. Do not apply this compression to arbitrary guards.

Run python3 -m unittest test_frame_selector. For each of 33 versions it checks every input against conventional sequential arithmetic and the root against a complete rebuild. No timing claim.
