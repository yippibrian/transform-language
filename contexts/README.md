# Permanent identity, changing interpretation

Open [index.html](index.html) locally. From the repository root with Python 3.10+ run

```sh
python3 -m contexts
python3 -m unittest contexts.test_words
(cd contexts && node check.js)
```

Node is optional. This bounded MV010 example illustrates a design contract. Its binary layout is experimental.

An atom retains its alphabet tag, version and integer. The atom numbered 5 on a 12-wheel with slope 5 and offset 2 can indicate a step of 5, a new slope 25 mod 12 = 1 or an expansion by the third prime to 60 positions. The context fixes the operation on the first axis. The first two operations return parameters. The last returns a descriptor. None renumbers the letter. A point with number 5 in the original wheel belongs to a different alphabet, identified by the full bare descriptor. Exact transfer creates point 25 on the finer grid. Point 26 cannot be transferred back at the same angle. Reducing modulo 12 is a different question.

## Bounded construction

The low two bits give 1–3 axes. Each subsequent 20-bit record supplies exponents of 2, 3 and 5 in 3, 2 and 2 bits, then a six-bit slope, six-bit offset and a step-wrap flag. The high two context bits select step, scale or expansion. All sizes are 2–64. Unknown roles, incompatible shapes and overflow fail. The interpreter is predefined. Independent descriptors generate product coordinates, unit steps and affine jumps, with the last coordinate varying fastest. A cyclic step and the jump ax+b modulo n commute with translations t satisfying (a−1)t = 0 modulo n. The translation count is gcd(a−1,n). The open step has only the identity translation.

`tensor` concatenates axes within the size limit. `after` composes just the affine actions on matching domains. Neither describes arbitrary gluing. No database migration or universal syntax is implied. Do not cache by the integer alone. Include alphabet, version, interpretation, question and relevant input revision.
