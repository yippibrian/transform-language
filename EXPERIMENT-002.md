# Experiment 002 — typed relational transformations

[Research navigation](README.md#research-navigation) · [Implementation](typed_relations.py) · [Tests](test_typed_relations.py) · [Original PR](https://github.com/yippibrian/transform-language/pull/1)

## Question

Can compact letter operations implement meaningful inference outside the Cartesian order-word experiment? Test five domain families, separating exact relational algebra, sound but incomplete path rewrites, and scoped authority evaluation.

This is constructive research, not a claim about historical languages, general reasoning ability, or a new mathematical result.

## Exact Boolean-letter alphabet

Sixteen letters a–p encode all subsets of joint truth assignments (00, 01, 10, 11) as four-bit masks. E.g. l (mask 11) means implication A→B; j (mask 9) means equivalence; h (mask 7) means not both; p means no restriction; a means impossible. Converse swaps the roles; polarity flips an input's Boolean coordinate. Thus converse followed by flipping both coordinates converts an implication to its contrapositive, preserving its letter l. Composition eliminates an intermediate Boolean variable; meet intersects truth sets. These operations have exact pointwise semantics, including when used for membership predicates of an arbitrary element. Universal subset/disjointness claims require that the appropriate pointwise relation hold for every element, not merely one.

## Typed path words

A fact is a domain, typed left entity, letter, and typed right entity. Concatenation is only licensed if both domain and intermediate entity agree. A two-letter path reduces to a supported relationship if there is a declared rule; otherwise it yields an explicit unresolved result, not false. Inference receipts retain the two premises and rule. The alphabet is intentionally local to each domain; the same glyph can play different roles and is not safe to interpret without its type.

| Domain | Path → consequence | Interpretation |
|---|---|---|
| logic | ii → i | A implies B and B implies C entails A implies C |
| set | ss → s | Subset transitivity |
| set | ms → m | An item in a subset is in its superset |
| set | sd → d | A subset of a set disjoint from C is disjoint from C |
| kin | pp → g | Parent of parent yields grandparent |
| kin | cp → s | Child of same parent gives shared parent, **including self**, not necessarily distinct siblings |
| kin | pc → k | Shared child, including self |
| time | bb → b | Strict before composed with strict before |
| time | ba → ? | Before followed by after does not determine an order |
| cause | cc → r | Two direct edges yield nonempty graph reachability, **not** direct or intervention-defined causation |
| cause | rr → r | Reachability is transitive |

In the typed logic domain, `j` means reverse implication. In the Boolean mask alphabet, `j` means equivalence.

Converse direction for time, membership, implication, kinship and causal graph paths is explicitly encoded. No inference from temporal precedence alone to causation is licensed.

## Scoped authority is not just a letter rewrite

A supplied chain of grants must be authenticated elsewhere and has an explicitly trusted root. The verifier checks issuer continuity, unique grant IDs, delegability, child scope and lifetime containment, current time, revocation, and the requested recipient/right. Unknown or rejected chains do not demonstrate the absence of other valid chains.

The caller must bind the trusted ID and issuer to the authenticated root contents and supply the evaluation time and revocation set. Intervals include the start and exclude the end. Each delegable grant allows its recipient to pass on delegation within the same or narrower rights and interval.

Example: owner grants Alice read/write and permission to delegate; Alice grants Bob read for a shorter time. Bob can read in the accepted interval, cannot inherit write through that chain, and cannot rely on the revoked root. No new delegation right is inferred from a right to read. This is a synthetic policy model only; real revocation freshness, credential authentication, resources, policy conflict and operational enforcement remain outside the prototype.

## Execution and tests

```sh
python3 typed_relations.py
python3 -m unittest -v
```

The seven additional test methods cover:

- all 256 pairs of Boolean masks, comparing composition and meet to an independently expressed truth-table oracle;
- all masks, truth assignments and input polarity flips, including contraposition;
- every asserted rewrite and converse over 8 Boolean valuations and 27 three-event time assignments;
- every asserted set rewrite and converse over 512 assignments of three subsets of a three-element universe;
- every asserted kinship and causal-graph rewrite and converse over all 64 loop-free directed graphs on three vertices (including cyclic abstract graphs as stronger formal controls; not all graphs are historical or biological pedigrees);
- 1,280 scoped two-grant cases varying scope, delegation, evaluation time, requested right and revocation, plus invalid-root, disconnected, duplicate ID and scope/time escalation controls;
- explicit type and path mismatches and abstention when an order is underdetermined.

The original PR counted 16 methods. The integrated suite also includes four coordinate tests, bringing the total to 20. Finite checks support behavior on the declared populations; they are not general empirical evidence that the language improves human or AI reasoning.

## What this suggests

A transferable operator vocabulary is emerging: converse, polarity, compose, intersect, refine and abstain. But there are distinct mechanisms underneath. Boolean relations support exact algebra; kinship rewrites are only the selected sufficient rules; temporal order is transitive while causal-edge semantics must be explicitly restricted; delegated authority requires state and scope that letters alone do not retain. The language must communicate what kind of relationship each word represents and where its assumptions live.
