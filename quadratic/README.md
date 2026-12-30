# Transform Language • quadratic arithmetic

When does multiplying by a conjugate give a rational number? Start with two commuting generators a²=2 and b²=3. The product (a+b)(b−a) is 1. But (1+b) is unchanged by reversing a, and its product with that conjugate is 4+2b. The difference can be tested exactly.

## Run the examples

Use Python 3.10 or newer with the standard library. Work from the directory containing both quadratic and followup. These commands use a POSIX shell with shasum and cmp. The checksum list covers every file in the two-module distribution except itself.

```sh
set -e
shasum -a 256 -c quadratic/SHA256SUMS
python3 -m unittest quadratic.test_quadratic followup.test_tracks
python3 -O -m unittest quadratic.test_quadratic followup.test_tracks
out=$(mktemp -d)
python3 -m quadratic.views > "$out/views"
python3 -m quadratic.experiment > "$out/results"
cmp "$out/views" quadratic/views.txt
cmp "$out/results" quadratic/results.txt
python3 -m followup.accumulate > "$out/summary"
python3 -m followup.atlas "$out/primes.csv" >> "$out/summary"
python3 -m followup.inverse >> "$out/summary"
cmp "$out/summary" followup/expected.txt
cmp "$out/primes.csv" followup/primes.csv
```

A successful cmp prints nothing. The CSV writer requires a new path. In a full [Transform Language checkout](https://github.com/yippibrian/transform-language) also run `make check PYTHON=python3` for the complete repository checks.

## Coordinates and operations

[The kernel](kernel.py) stores x=s+ua+vb+wab as four integers or exact fractions converted to rational coefficients. The axis identifiers are fixed. Each bit records whether a factor occurs an odd number of times.

| b parity | even a | odd a |
|---|---|---|
| even | s on 1 | u on a |
| odd | v on b | w on ab |

A bit position selects a cell. A separate rule multiplies two basis elements. XOR the indices and multiply by 2 for a shared a and by 3 for a shared b. For example (ab)a=2b and (ab)²=6. The factors commute. Orthogonal Clifford generators would introduce an exchange sign. The same indexing scheme does not determine the algebra.

```python
from quadratic.kernel import A, Q
x = Q((2, 1, 1, 1))
print(x.grid())
print(x.relative(A).v)  # coefficients of -1
print(x.norm())         # 1
print(Q.from_ac(x.in_ac()) == x)  # True
```

The a flip negates the odd column. Applying it twice restores x. Multiplication by the flipped element gives a relative norm fixed by that flip. A second relative norm along b gives the rational full norm. Norms can identify distinct inputs. In contrast, changing coordinates to 1,a,c,ac with c=ab is reversible. Since ac=2b, the new coordinates are (s,u,w,v/2). Decode before using the original product. The original a flip also negates c.

## A sufficient test and a complete one

The [scripted comparison](experiment.py) checks each sum of two distinct basis terms. Four supports always give a rational a-relative norm, including their subsets. They are {1,a}, {1,ab}, {a,b}, {b,ab}. For terms re and tf with flip signs ε and δ, the cross term in the product is rt(ε+δ)ef. Opposite signs cancel. The equal-sign pairs {1,b} and {a,ab} fail the unit probe. The [saved rule](rule.json) includes those counterexamples.

The support test misses 2+a+b+ab. Write U=s+vb and V=u+wb. For a²=d the product is (U+aV)(U−aV)=U²−dV². Its b coefficient is 2(sv−duw). Since b is irrational, the product is rational precisely when sv=duw. With d=2 the missed example has scalar part 4+3−2−6=−1.

[The refinement](../followup/accumulate.py) tries the support test first and then the coefficient test in its original domain. Across all 625 tuples in {−2,−1,0,1,2}⁴ the old rule recognizes 81 and the refined rule 113. All 81 remain valid. Different squares or flip axes require the appropriate grouping. For up to three independent generators chosen from squares 2,3,5,−1 the implementation checks every remaining nonconstant coordinate. With h²=5 the square of b+h contains 2bh even though its individual b and h coefficients vanish.

## Checks and limits

The [polynomial comparator](reference.py) uses ordinary exponent tuples and reduces powers after expansion. It shares exact rational arithmetic with the kernel. [Tests](test_quadratic.py) compare all ordered basis products, a small coefficient box, rational cases and deliberately faulty multiplication rules. The follow-up has a separate direct expansion check.

On [eight inputs](targets.json), all three scripted routes returned the correct full norms. The conventional and grid implementations using the saved support rule both took four of five valid shortcuts. The explicit coefficient formula found all five. Starting without the rule used 16 relative products. Each saved-rule route used 12 plus six construction probes. These counts omit other work and give no speed conclusion. There was no demonstrated advantage over conventional representation. Improved human or AI reasoning productivity has not been established.

For context see [Iverson on executable notation](https://www.jsoftware.com/papers/tot1.htm), [Gaalop on geometric algebra compilation](https://www.esa.informatik.tu-darmstadt.de/assets/publications/materials/2010/GraVisMa10.pdf) and the [square-class and splitting examples](../followup/README.md). These are bounded implementations of established mathematics.
