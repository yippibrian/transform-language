import unittest
from . import View, Axis


class Evolve(unittest.TestCase):
    def test_view(self):
        v = View(range(4), [Axis("p", "phase")], lambda x: (x % 2,))
        a = Axis("side", "context")
        refined, report = v.evolve(a, int, {})
        self.assertEqual(report.witness, ())
        self.assertEqual(len(refined.alternatives(int, {})), 1)
        side = View(range(4), [a], lambda x: (x // 2,))
        plan = v.migration_to(refined, supplement=side)
        small, reduced = refined.evolve(a, bool, {}, retain=False)
        for x in v.codes:
            self.assertEqual(plan.apply(v.codes[x], side.codes[x]), refined.codes[x])
            self.assertEqual(reduced.table.observations[small.codes[x]], bool(x))

    def test_named_certificate(self):
        v = View(range(4), [Axis("phase", "cycle")], lambda x: (x % 2,))
        for retain, observe in [(True, int), (True, lambda x: x % 2), (False, bool)]:
            actions = {"stay": lambda x: (None, x)}
            updated, report = v.evolve(Axis("extra", "context"), observe, actions,
                                       retain=retain)
            self.assertEqual(report.table.axes, updated.axes)
            self.assertEqual(report.table, updated.check(observe, actions))
