import unittest

from coordinate_experiment import finite_cases, mixed_radix_crossed_diagonals


class CoordinateExperimentTests(unittest.TestCase):
    def test_shared_drift_is_exact_in_integer_basis(self):
        case = finite_cases()["cases"]["shared_drift_with_residual"]
        self.assertEqual(case["support"], 15)
        self.assertEqual(case["original"]["cartesian_candidates"], 35)
        self.assertEqual(case["drift_residual"]["false_positives_after_lattice_check"], 0)
        self.assertEqual(case["drift_residual"]["off_lattice"], 0)

    def test_diamond_needs_image_lattice(self):
        results = finite_cases()["cases"]["diamond"]
        value = results["sum_difference"]
        self.assertEqual(value["cartesian_candidates"], 25)
        self.assertEqual(value["off_lattice"], 12)
        self.assertEqual(value["false_positives_after_lattice_check"], 0)

    def test_crossed_diagonals_resist_linear_factorization(self):
        for radius in (2, 3):
            case = finite_cases(radius)["cases"]["crossed_diagonals"]
            self.assertEqual(case["minimum_unimodular_false_positives"], 4 * radius**2)

    def test_mixed_radix_is_exact_after_congruence(self):
        for radius in range(1, 9):
            result = mixed_radix_crossed_diagonals(radius)
            states = 4 * radius + 1
            self.assertEqual(result["cartesian_candidates"], states * (2 * radius + 1))
            self.assertEqual(result["off_lattice"], 2 * radius * states)
            self.assertEqual(result["false_positives_after_lattice_check"], 0)


if __name__ == "__main__":
    unittest.main()
