import itertools
import unittest
from .admission import assess, reach
from .admission_demo import ribbon
from .construct import View
from .model import Axis


class Admission(unittest.TestCase):
    def test_stop(self):
        r = ribbon("available")
        self.assertEqual((r.disposition, r.witness.operation), ("repairable", "advance"))
        self.assertEqual((r.witness.left, r.witness.right), (1, 5))
        self.assertEqual(len(set(r.repair.codes.values())), 6)
        for i, k in r.repair.codes.items():
            self.assertEqual(r.checked_repair.step(k, "advance"),
                             (i < 5, r.repair.codes[min(i + 1, 5)]))
        self.assertEqual(ribbon("ask").disposition, "supplement")
        denied = ribbon("forbidden")
        self.assertEqual(denied.disposition, "inadmissible")
        self.assertIsNone(denied.repair)

    def test_typed(self):
        v = View(range(3), [Axis("key", "label")], lambda i: ((1, True, None)[i],))
        r = assess(v, str, {}, requires=frozenset(["open"]))
        self.assertEqual(r.disposition, "conditional")
        self.assertEqual(r.missing_permissions, {"open"})
        self.assertEqual([r.original.answer(k) for k in v.codes.values()], ["0","1","2"])
        self.assertEqual(assess(v, str, {}).disposition, "admissible")

    def test_snapshot(self):
        seen = []
        v = View([None, "a"], [Axis("x", "label")], lambda i: (0,))
        def act(x):
            seen.append(x)
            return (True if x is None else 1), x
        r = assess(v, lambda x: None, {"test": act}, requires=frozenset(["read"]))
        self.assertEqual(seen, [None, "a"])
        self.assertEqual(r.checked_repair.permissions, {"read"})
        self.assertIs(r.checked_repair.step(r.repair.codes[None], "test")[0], True)
        self.assertIs(type(r.checked_repair.step(r.repair.codes["a"], "test")[0]), int)
        with self.assertRaises(ValueError):
            assess(v, str, {}, source="maybe")
        with self.assertRaises(ValueError):
            assess(v, str, {"go": lambda x: (True, "missing")})

    def test_bounded(self):
        g = {None: {"go": 1}, 1: {"go": 2}, 2: {}}
        self.assertEqual(reach(g, None, None, limit=0).path, ())
        self.assertEqual(reach(g, None, 2, limit=1).status, "unknown")
        self.assertEqual(reach(g, None, 2, limit=2).path, ("go", "go"))
        with self.assertRaises(ValueError):
            reach(g, 1, 2, limit=True)
        with self.assertRaises(ValueError):
            reach({0: {"go": 1}}, 0, 0, limit=0)

    def test_all_three_vertex_graphs(self):
        for bits in itertools.product(range(2), repeat=9):
            g = {i: {j: j for j in range(3) if bits[3*i+j]} for i in range(3)}
            for x, y in itertools.product(g, repeat=2):
                r = reach(g, x, y, limit=3)
                exists = x == y or y in g[x] or any(y in g[z] for z in g[x])
                if exists:
                    cur = x
                    for a in r.path:
                        cur = g[cur][a]
                    self.assertEqual(cur, y)
                else:
                    self.assertEqual(r.status, "unreachable")
                    self.assertIn(x, r.reached)
                    self.assertNotIn(y, r.reached)
                    self.assertTrue(all(z in r.reached for i in r.reached for z in g[i]))

    def test_typed_repair_migration(self):
        for values in [(1, 1, True), ((1,), (1,), (True,))]:
            v = View(range(3), [Axis("key", "label")], lambda i: (values[i],))
            r = assess(v, str, {}, source="available")
            side = View(range(3), [Axis("extra", "supplement")],
                        lambda i: ((0, 1, 0)[i],))
            plan = v.migration_to(r.repair, supplement=side)
            self.assertEqual(plan.route, "supplement")
            for i in range(3):
                key = plan.apply(v.codes[i], side.codes[i])
                self.assertEqual(r.checked_repair.answer(key), str(i))
            with self.assertRaises(KeyError):
                plan.apply(v.codes[0], (False,))
            self.assertEqual(v.migration_to(r.repair).route, "unavailable")

    def test_nonreflexive(self):
        x = float('nan')
        self.assertEqual(reach({x: {}}, x, x, limit=0).path, ())
        self.assertEqual(reach({x: {"next": None}, None: {}}, x, None, limit=1).path,
                         ("next",))

    def test_migration_modes(self):
        from .lifecycle import migrate, typed_migrate
        src = {0: (0,), 1: (1,)}
        dst = {0: (False,), 1: (0,)}
        self.assertFalse(migrate(src, dst).reversible)
        self.assertTrue(typed_migrate(src, dst).reversible)
        old = dict.fromkeys(src, (None,))
        self.assertEqual(typed_migrate(old, dst).route, "unavailable")
        reload = typed_migrate(old, dst, authoritative=True)
        self.assertIs(reload.apply((0,))[0], False)
        self.assertIs(type(reload.apply((1,))[0]), int)
        with self.assertRaises(ValueError):
            typed_migrate({0: [1]}, {0: (1,)})
