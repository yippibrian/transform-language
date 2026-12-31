# Concepts

[Home](README.md) · [Getting started](GETTING_STARTED.md) · [Transformations](TRANSFORMATIONS.md)

The terms below describe the design vocabulary. The repository uses different concrete implementations; it does not provide one universal alphabet or word class.

| Concept | Meaning | Example |
|---|---|---|
| Alphabet | A set of admissible symbols with a specified meaning and operation laws. Finite alphabets have a cardinality (number of symbols). | Six heading symbols |
| Letter | A particular symbol within an alphabet; its identity, assigned value and current role need not be the same thing. | A means heading 0 in the contact example |
| Word | Ordered positions carrying symbols or structured values under declared interpretations. | Ap, or a tuple of exact rational coefficients |
| Axis | A named coordinate or role. Its geometry or legal values must be specified separately. | Heading, column, generator exponent |
| Context | The domain, interpretation, permitted operations and observations needed to use a representation correctly. | A closed versus open traversal |
| Representation | A mapping from source objects to represented states, with an interpretation for the distinctions retained. | A motion mapped to two residues |
| Observation | A required result that the representation must support. | Current gear phase |
| Transformation | An operation with a specified outcome and successor; it may reject an input. | Step, rotate, join |
| Contract | The source population, observations, and permitted actions (including definedness and correction requests). | A phase summary supporting arbitrary forward walks |

## Mathematics is not the glyph

The same glyph may have another meaning in another alphabet. Two positions may share numerical assignments without sharing operation laws. In the [contexts interpreter](contexts/README.md), an atom's identity remains fixed while its selected role changes from step to multiplier to expansion. The interpreter has a predefined vocabulary, not arbitrary meanings inferred from a letter.

A structured word need not be a text string or a uniform-radix numeral. Some implementations use actual letter strings, others use tuples, component labels or exact coefficients. A coefficient can be rational and need not belong to a finite alphabet. The finite-symbol examples are a starting point, not a restriction on every mathematical domain.

## Ask what must survive

Two different source states may map to the same word. That is safe for a particular observation if both answers are identical. It is safe for the complete declared contract only if every action has the same visible outcome and successor key. Repeating that condition covers finite sequences of the permitted actions.

If a named correction must be possible, occurrence identity or an equivalent locator may matter even when the current values agree. If only the sum is needed, those identities can be omitted. The distinction depends on the next consumer. See [which identity must travel](REPRESENTATION.md#which-identity-must-travel).

## Distinguish storage, meaning and operations

Readdressing a word need not change its meaning. Changing its interpretation may change the available operations without changing its glyphs. Discarding a coordinate can change which distinctions survive. Keeping the same number of cells does not mean two layouts have the same adjacency, geometry or allowed transitions.

Design a word with its consumers in mind. The [design guide](DESIGN.md) develops this idea with worked mathematics, and [representation contracts](REPRESENTATION.md) gives the formal tests.
