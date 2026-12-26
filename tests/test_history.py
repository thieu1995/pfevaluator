"""Check incremental updates against evaluating each fixed-scale prefix from scratch."""

import unittest

import numpy as np

from pfevaluator import ParetoEvaluator
from pfevaluator.history import (
    attainment_curve,
    data_profile,
    ecdf,
    expected_running_time,
    first_hitting_time,
    mean_igd_over_time,
)


class HistoryTests(unittest.TestCase):
    def test_prefixes(self):
        points = [[1, 2], [2, 3], [3, 4]]
        options = {
            "reference_front": [[2, 4], [1, 1]], "directions": ["min", "max"],
            "bounds": ([0, 0], [4, 5]), "normalize": True, "hv_point": [4, 0],
        }
        obj = ParetoEvaluator(points, **options)
        names = ["GD", "IGD", "GD_MEAN", "IGD_MEAN", "EPS", "HV"]
        history = obj.evaluate_prefixes(names)
        for name in names:
            expected = [ParetoEvaluator(points[:i], **options).get_metric_by_name(name) for i in range(1, 4)]
            np.testing.assert_allclose(history[name], expected)
            np.testing.assert_array_equal(obj.evaluate_prefixes(name)[name], history[name])

    def test_invalid_prefix_requests(self):
        for name in ("UNKNOWN", "HV", "EPS", []):
            with self.assertRaises(ValueError):
                ParetoEvaluator([[1]]).evaluate_prefixes(name)

    def test_dynamic_reference(self):
        fronts = [[[1]], [[3]]]
        references = [[[1]], [[1], [3]]]
        self.assertEqual(mean_igd_over_time(fronts, references), 0.5)
        self.assertEqual(mean_igd_over_time(fronts, references, bounds=[[0], [4]]), 0.125)
        for bad in ([], [[[1]]]):
            with self.assertRaises(ValueError):
                mean_igd_over_time(bad, [])

    def test_budget_profiles(self):
        counts = [2, 4, 6]
        scores = [1, 3, 2]
        np.testing.assert_array_equal(attainment_curve(scores, direction="max"), [1, 3, 3])
        self.assertEqual(first_hitting_time(counts, scores, 2, direction="max"), 4)
        self.assertEqual(first_hitting_time(counts, scores, 0), np.inf)
        self.assertEqual(expected_running_time([2, 4, np.inf], 6), 6)
        self.assertEqual(expected_running_time([7, np.inf], 6), np.inf)
        np.testing.assert_allclose(ecdf([2, 4, np.inf], counts), [1 / 3, 2 / 3, 2 / 3])
        curves = [(counts, scores), (counts, [2, 1, 0])]
        np.testing.assert_allclose(data_profile(curves, [1, 0], counts), [0.25, 0.5, 0.75])

    def test_invalid_curves(self):
        for fn, args in [(attainment_curve, ([],)), (ecdf, ([-1], [1])), (ecdf, ([2], [-1])),
                         (expected_running_time, ([1], -1)), (first_hitting_time, ([1], [2], np.nan)),
                         (first_hitting_time, ([2, 1], [1, 2], 1))]:
            with self.subTest(fn=fn), self.assertRaises(ValueError):
                fn(*args)
        with self.assertRaises(ValueError):
            attainment_curve([1], direction="unknown")
