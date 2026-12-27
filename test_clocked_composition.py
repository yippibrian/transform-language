import unittest

from clocked_composition import Segment, compile_program, incremental_workload, workload


class ClockedCompositionTests(unittest.TestCase):
    def test_workload(self):
        stats = workload()
        self.assertEqual(stats["programs"], 112)
        self.assertEqual(stats["queries"], 2464)
        self.assertEqual(stats["affine_compositions"], stats["dense_compositions"])

    def test_equal_endpoints_distinct_continuations(self):
        first = Segment(4, 1, 7)
        second = Segment(5, 1, 7)
        self.assertEqual(compile_program((first,), "affine")[0],
                         compile_program((second,), "affine")[0])
        next_first = Segment(first.operator(7), 1, 1)
        next_second = Segment(second.operator(7), 1, 1)
        self.assertNotEqual(compile_program((first, next_first), "affine")[0],
                            compile_program((second, next_second), "affine")[0])

    def test_incremental_cached_reduction(self):
        stats = incremental_workload()
        self.assertEqual(stats["balanced_joins"], 256*7)
        self.assertEqual(stats["flat_joins"], 256*127)
        self.assertEqual(stats["direct_checks"], 16*22)

    def test_empty_and_invalid_programs(self):
        self.assertEqual(compile_program((Segment(0, 1, 0),), "affine")[0], (1, 0))
        for phase, direction, length in ((-1, 1, 1), (7, 1, 1), (0, 0, 1), (0, -1, -1)):
            with self.assertRaises(ValueError):
                Segment(phase, direction, length)
