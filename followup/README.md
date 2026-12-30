# Which primes can a splitting table distinguish?

In [primes.csv](primes.csv) the first six columns after the prime correspond to −1,2,3,5,7,11. Primes 113 and 137 agree on all six. Both have signs (+,+,−,−,+,+). The new column for 13 gives +1 at 113 and −1 at 137. Every question expressible by products of the old signs gives the same answer on the two rows.

See [running the examples](../quadratic/README.md#run-the-examples) for exact commands. To display the summary run `python3 -m followup.atlas`. The [implementation](atlas.py) uses only primes below 10,000.

## Fields, scales and characters

An axis identifies a signed generator. A subset represents the square class of the product d of its entries. The sign and prime valuations modulo two distinguish all subsets. The empty subset is the rational identity 1 and has character +1 by convention. Excluding it leaves 63 quadratic fields for six generators and 127 for seven. Appending an axis leaves earlier masks unchanged.

Compose masks by XOR. Record the positive scale separately if it matters. For example 6·15=90=3²·10. The resulting square class is 10. The number 3 cannot be recovered from class 10 alone. This operation discards square factors that the coefficient algebra retains in arithmetic.

For signed squarefree d other than 1 the field discriminant D is d for d≡1 modulo 4 and 4d otherwise. The generating polynomial X²−d always has discriminant 4d. At an odd prime p the character is +1 for split, −1 for inert and 0 for ramified. Compute it by Euler's criterion on D. For a squarefree mask multiply the selected axis entries. At 2 use the field discriminant directly. Even D means ramification. Odd D gives splitting at 1 modulo 8 and inertia at 5 modulo 8. For d=5 the field is inert at 2 although the polynomial discriminant is 20. The prime-aware signature shortcut rejects 2.

See [Mascot, The case of quadratic fields, §3.9](https://www.maths.tcd.ie/~mascotn/teaching/2024/MAU34109/Poly.pdf#page=78) for the underlying splitting rules.

## Verification

The program generates primes by trial division. It checks every squarefree mask at odd primes against a set built by squaring integers modulo p. It checks the dyadic rule by counting roots of X²−X+(1−d)/4 when d≡1 modulo 4 and X²−d otherwise, with the identity handled separately.

| Prime range | Rows | Fields | Comparisons | Disagreements |
|---|---:|---:|---:|---:|
| 11 < p < 10,000 | 1,224 | 63 | 77,112 | 0 |
| 13 < p < 10,000 | 1,223 | 127 | 155,321 | 0 |

The CSV includes p=13 with a zero in the last column. Grouping by the original signs gives all 64 fingerprints with 10 to 25 rows per group. All 128 extended sign patterns occur above 13. A conventional table grouped by the same columns gives identical answers.

## Why evaluating first can fail

At 3, the pairs (3,3) and (3,6) both give observed entries (0,0). Composing the underlying classes gives 1 and 2 respectively. Their characters are +1 and −1. No function of just the observed pair can always return the character of the composed class.

For each p in {3,5,7,11}, compare products of observed entries with evaluation after XOR for all 64² ordered pairs, including the identity and repeated inputs. Exactly 32 masks contain p. When both masks contain it, projection gives two zeros but cancelling the common square removes p. All other pairs agree. This gives 4·32²=4,096 failures in 4·64²=16,384 comparisons. Multiplicativity on integer products remains valid. Changing to the squarefree representative is the consequential step. The last line of pair counts in [the output](expected.txt) also includes a separate seven-axis check at 13 with the same counts on that prime alone.

## A small identification limit

[The period example](inverse.py) starts at 1 and iterates multiplication modulo a prime. Multipliers 2 and 3 have period four modulo 5. Observing one step distinguishes them, as does adding the period modulo 11. If the only candidates are 2 and 3, an actual multiplier of 7 still looks like 2 at 5,11,13. Adding 17 rules out both. A unique match within a finite menu can therefore be wrong. [Regression tests](test_tracks.py) preserve the ambiguous and empty results.
