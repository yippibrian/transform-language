import unittest

from synchronized_selectors import Run, compile_run, direct, execute, fold, report


class InheritedSelectorTests(unittest.TestCase):
    def test_static_and_repair_workloads(self):
        actual = report()
        self.assertEqual(actual["static_state_queries"], 24*616)
        self.assertEqual(actual["point_repair"]["tree_joins"], 256*7)
        self.assertEqual(actual["point_repair"]["flat_joins"], 256*127)

    def test_run_boundary_preserves_both_selector_coordinates(self):
        p, q, x = 3, 2, 11
        program = (Run(3, -1, 2), Run(1, 1, 1))
        state = (p, q, x)
        first = direct(program[:1], state)
        self.assertEqual(direct(program[1:], first), execute(fold(map(compile_run, program)), state))
        self.assertNotEqual(direct(program[1:], (p, q, first[-1])), direct(program, state))

    def test_zero_ticks_are_identity(self):
        self.assertEqual(execute(compile_run(Run(0)), (4, 3, 10)), (4, 3, 10))
