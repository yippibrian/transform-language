import unittest
from itertools import product

from .finite import subsets
from .lifecycle import alternatives, communicate, migrate, reduce_table, revise, verify_stream


class Lifecycle(unittest.TestCase):
    def test_alternatives(self):
        codes = {(a, b): (a ^ b, a, b) for a, b in product(range(2), repeat=2)}
        observe = lambda x: codes[x][0]
        choices = alternatives(codes, observe, {}, lambda c, t: 100*(0 in c)+len(c))
        self.assertEqual(choices[0].columns, (1, 2))
        self.assertEqual([c.columns for c in choices if c.minimum], [(0,)])
        self.assertEqual({c.columns for c in choices if c.minimal},
                         set(subsets(codes, observe, {})))
        self.assertEqual(len(choices), 5)
        self.assertRaises(ValueError, alternatives, codes, observe, {}, limit=2)

    def test_migration(self):
        old = {None: (0,), 1: (0,), 2: (1,)}
        full = {x: (x,) for x in old}
        identity = migrate(old, old)
        self.assertTrue(identity.reversible)
        self.assertFalse(migrate(full, old).reversible)
        lost = migrate(old, full, supplement=old)
        self.assertEqual(lost.route, "unavailable")
        self.assertIsNone(lost.collision.left)
        self.assertRaises(ValueError, lost.apply, (0,))
        assisted = migrate(old, full, supplement=full)
        reload = migrate(old, full, authoritative=True)
        for x in old:
            self.assertEqual(assisted.apply(old[x], full[x]), reload.apply((x,)))
        self.assertRaises(KeyError, assisted.apply, (1,), (None,))
        self.assertRaises(ValueError, migrate, old, {1: (1,)})

    def test_reduce_without_source(self):
        states = range(8)
        actions = {"shift": lambda x: (None, x//2), "read": lambda x: (None, x)}
        old = {x: (x % 2,) for x in states}
        split = revise(old, lambda x: x % 2, actions)
        self.assertEqual(split.witness, ("shift",))
        self.assertEqual(len(split.table.observations), 8)
        small = reduce_table(split.table, lambda answer: answer, ["read"])
        self.assertEqual(len(small.table.observations), 2)
        for x in states:
            k = small.codes[split.codes[x]]
            self.assertEqual(small.table.observations[k], x % 2)
            self.assertEqual(small.table.step(k, "read"), (None, k))
        self.assertRaises(ValueError, reduce_table, split.table, bool, ["bad"])
        constant = reduce_table(split.table, lambda _: None, [])
        self.assertEqual(len(constant.table.observations), 1)
        self.assertRaises(ValueError, revise, old, bool, {"escape": lambda _: (0, 9)})

    def test_visible_rejection(self):
        result = revise({0: (0,), 1: (0,)}, lambda _: None,
                        {"write": lambda x: ("deny" if x else "ok", x)})
        self.assertEqual(len(result.table.observations), 2)
        self.assertEqual(result.witness, ("write",))

    def test_stream(self):
        ops = {"read": lambda x: (None, x), "write": lambda x: ("deny", x)}
        t = revise({0: (0,)}, lambda _: True, ops).table
        expected = ((1, True), (1, None))
        got, key = communicate(t, (0,), ["write", "read"], {"read": lambda s, a: (a, s)})
        self.assertEqual(key, (0,))
        self.assertTrue(verify_stream(expected, got))
        for bad in [got[:1], got[::-1], ((0, "deny"),)+got, ((1, 1), got[1]),
                    ((0, True), got[1])]:
            self.assertFalse(verify_stream(expected, bad))
        self.assertRaises(TypeError, verify_stream, expected, ((True, True),))
        self.assertRaises(KeyError, communicate, t, (0,), ["unknown"], {})
