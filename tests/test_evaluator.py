"""Public API invariants, independent of the legacy Metric implementations."""

import unittest

import numpy as np

from pfevaluator import ParetoEvaluator, find_reference_front


class ParetoEvaluatorTests(unittest.TestCase):
    def setUp(self):
        # Minimize cost, maximize quality. The last row loses to the first.
        self.points = np.array([[10, 70], [20, 90], [30, 60]])
        self.reference = [[10, 80], [20, 90]]
        self.directions = ["min", "max"]

    def test_reference_in_original_units(self):
        result = find_reference_front(self.points, directions=self.directions)
        np.testing.assert_array_equal(result, [[10, 70], [20, 90]])
        np.testing.assert_array_equal(find_reference_front([[1, 2], [2, 2]], directions="max"), [[2, 2]])

    def test_mixed_objectives_match_manual_orientation(self):
        before = self.points.copy()
        mixed = ParetoEvaluator(self.points, self.reference, directions=self.directions, hv_point=[40, 50])
        manual = ParetoEvaluator(self.points * [1, -1], [[10, -80], [20, -90]], hv_point=[40, -50])
        self.assertEqual(len(mixed.available_metrics), 32)
        self.assertEqual(mixed.evaluate(), manual.evaluate())
        # Keep printed results consistent across NumPy 1.x and 2.x.
        for value in mixed.evaluate().values():
            self.assertIn(type(value), (float, int))
        self.assertEqual(mixed.RNI(), 2 / 3)
        # 10 * (70 - 50) plus 20 * (90 - 50).
        self.assertEqual(mixed.HV(), 1000)
        np.testing.assert_array_equal(self.points, before)

    def test_joint_normalization_and_reference_point(self):
        # Both fronts use the same extrema. The external point is allowed
        # outside those extrema and is never clipped to the unit square.
        obj = ParetoEvaluator([[10, 70], [20, 90]], self.reference,
                              directions=self.directions, normalize=True, hv_point=[30, 50])
        self.assertEqual(obj.GD(), 0.25)
        self.assertEqual(obj.HV(), 3)
        self.assertAlmostEqual(obj.HAR(), 3 / 3.5)
        self.assertEqual(obj.C(), 0.5)

    def test_normalize_without_reference(self):
        # A normalized pair of endpoints covers two unit strips and their overlap.
        obj = ParetoEvaluator([[10, 70], [20, 90]], directions=self.directions,
                              normalize=True, hv_point=[30, 50])
        self.assertEqual(obj.evaluate(["HV", "S"]), {"HV": 3, "S": 0})
        self.assertNotIn("HAR", obj.available_metrics)

    def test_shared_bounds_and_constant_objective(self):
        obj = ParetoEvaluator([[2, 1]], [[4, 1]], bounds=[[0, 1], [10, 1]],
                              normalize=True, hv_point=[10, 3])
        self.assertAlmostEqual(obj.GD(), 0.2)
        self.assertAlmostEqual(obj.HV(), 1.6)
        self.assertEqual(obj.GD_PLUS(), 0)
        self.assertAlmostEqual(obj.EPS(), -0.0)

    def test_normalization_invariant_to_change_of_units(self):
        # Milliseconds versus seconds must lead to the same normalized metrics.
        def evaluate(factor):
            return ParetoEvaluator(self.points * factor, np.array(self.reference) * factor,
                                   normalize=True, directions=self.directions,
                                   hv_point=np.array([40, 50]) * factor).evaluate()
        original = evaluate([1, 1])
        converted = evaluate([1000, 1])
        for key in original:
            self.assertAlmostEqual(original[key], converted[key], msg=key)

    def test_lookup_and_individual_options(self):
        obj = ParetoEvaluator(self.points, directions=self.directions)
        params = {"NDC": {"bins": 1}, "UD": {"radius": 5}}
        expected = {"NDC": 1, "UD": 1}
        self.assertEqual(obj.evaluate(params), expected)
        self.assertEqual(obj.get_metrics_by_dict(params), expected)
        self.assertEqual(obj.get_metrics_by_list_names(list(params), list(params.values())), expected)
        self.assertEqual(obj.get_metric_by_name("number_of_distinct_choices", {"bins": 1}), 1)
        self.assertEqual(obj.evaluate("S"), {"S": obj.spacing()})
        self.assertEqual(len(obj.evaluate()), 10)
        for key in ("GD", "HV", "HAR", "__init__"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                obj.evaluate(key)

    def test_invalid_inputs(self):
        for options in ({"directions": ["max"]}, {"directions": "minimize"},
                        {"normalize": "yes"}, {"bounds": [[0, 0], [1, 1]]},
                        {"hv_point": [np.inf, 2]}, {"reference_front": [[1]]}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                ParetoEvaluator(self.points, **options)
        with self.assertRaises(ValueError):
            ParetoEvaluator(self.points, directions=self.directions, hv_point=[40, 100]).HV()
        with self.assertRaises(ValueError):
            ParetoEvaluator(self.points).get_metrics_by_list_names(["UD"], [])

    def test_grid_membership_does_not_depend_on_direction(self):
        # 0.5 belongs to the right cell even for a maximized objective.
        for direction in ("min", "max"):
            for normalize in (False, True):
                obj = ParetoEvaluator([[0.4], [0.5]], directions=direction,
                                      bounds=[[0], [1]], normalize=normalize)
                self.assertEqual(obj.NDC(bins=2), 2)

    def test_complex_coordinates_are_rejected(self):
        for points in ([[np.complex128(1j)]], [np.array([2j])]):
            with self.assertRaises(ValueError):
                ParetoEvaluator(points)
        for key in ("pareto_front", "reference_front", "bounds", "hv_point"):
            args = {"pareto_front": [[0.0]], key: np.array([[1j]])}
            if key == "hv_point":
                args[key] = np.array([1j])
            with self.subTest(key=key), self.assertRaises(ValueError):
                ParetoEvaluator(**args)
