import math
import unittest

import numpy as np

import pfevaluator as pf
from pfevaluator.tpfront import Metric
from pfevaluator.volume import Metric as Volume


class PopulationTests(unittest.TestCase):
    def test_dominance_requires_at_least_one_strict_improvement(self):
        self.assertTrue(Metric.dominates([1, 2], [1, 3]))
        self.assertFalse(Metric.dominates([1, 2], [1, 2]))
        self.assertFalse(Metric.dominates([1, 2], [2, 1]))

    def test_duplicates_are_individuals_but_one_reference_vector(self):
        population = [[2, 1], [1, 2], [1, 2], [2, 3], [3, 3]]
        np.testing.assert_array_equal(pf.find_reference_front(population), [[2, 1], [1, 2]])
        self.assertEqual(pf.metric_front(population, ["RNI"]), {"RNI": 3 / 5})
        self.assertEqual(pf.metric_pfront(population, ["ONVG"]), {"ONVG": 2})
        np.testing.assert_array_equal(pf.find_reference_front([[1, 2]] * 3), [[1, 2]])

    def test_pooled_contribution_counts_each_vector_once(self):
        a = [[0, 3], [0, 3], [1, 2], [2, 2]]
        b = [[1, 2], [3, 0]]
        pooled = pf.find_reference_front(a + b)
        for points in (a, b):
            self.assertAlmostEqual(pf.metric_front(points, ["PDI"], pooled)["PDI"], 2 / 3)
        with self.assertRaises(ValueError):
            pf.metric_front(a, ["PDI"])

    def test_invalid_inputs(self):
        for bad in (None, [], [1, 2], [[]], [[1], [1, 2]], [[None]], np.array([[np.inf]]),
                    np.array([[np.nan]]), np.zeros((2, 3, 1))):
            with self.subTest(front=bad), self.assertRaises(ValueError):
                pf.find_reference_front(bad)
        with self.assertRaises(ValueError):
            pf.metric_tpfront([[1, 2]], [[1]], ["GD"])
        with self.assertRaises(ValueError):
            pf.metric_pfront([[1, 2]], ["unknown"])


class DistributionTests(unittest.TestCase):
    def test_distribution_parameters(self):
        points = [[0, 1], [1, 0]]
        for radius in (0, -1, np.inf, np.nan):
            with self.subTest(radius=radius), self.assertRaises(ValueError):
                pf.ParetoEvaluator(points).UD(radius=radius)
        with self.assertRaises(ValueError):
            pf.metric_pfront(points, ["NDC"], bounds=[[0], [1]])

    def test_grid_boundaries_duplicates_and_constant_axis(self):
        a = [[0, 4], [0.49, 4], [0.5, 4], [1, 4], [1, 4]]
        self.assertEqual(pf.metric_pfront(a, ["NDC"], bins=2)["NDC"], 2)
        self.assertEqual(pf.metric_pfront(a, ["NDC"], bins=2, bounds=[[0, 4], [3, 4]])["NDC"], 1)
        with self.assertRaises(ValueError):
            pf.metric_pfront(a, ["NDC"], bins=0)
        with self.assertRaises(ValueError):
            pf.metric_pfront(a, ["NDC"], bounds=[[0, 4], [0.5, 4]])

    def test_uniform_distribution(self):
        # Neighbour counts 1, 2, 1 within radius 2.
        result = pf.metric_pfront([[0, 2], [1, 1], [2, 0]], ["UD"], xichma_shared=2)
        self.assertAlmostEqual(result["UD"], 1 / (1 + math.sqrt(1 / 3)))

    def test_spacing_uses_neighbours_in_obtained_front(self):
        points = [[0, 4], [1, 3], [4, 0]]
        # L1 distances 2, 2, 6. L2 distances sqrt(2), sqrt(2), 3 sqrt(2).
        for result in (pf.metric_pfront(points, ["S", "STE"]),
                       pf.metric_tpfront(points, [[10, 10]], ["S", "STE"])):
            self.assertAlmostEqual(result["S"], math.sqrt(16 / 3))
            self.assertAlmostEqual(result["STE"], (8 / 3) / 8)

    def test_degenerate_front(self):
        for size in (1, 3):
            self.assertEqual(pf.metric_pfront([[2, 2]] * size, ["S", "STE", "UD", "NDC"]),
                             {"S": 0, "STE": 0, "UD": 1, "NDC": 1})


class ReferenceTests(unittest.TestCase):
    def test_legacy_lookup_rejects_constants_and_mismatched_options(self):
        class CustomMetric(Metric):
            UNITS = "ms"

        obj = CustomMetric([[1, 1]], [[0, 0]])
        with self.assertRaisesRegex(ValueError, "Unknown metric"):
            obj.get_metrics_by_name("UNITS")
        with self.assertRaisesRegex(ValueError, "Different numbers"):
            obj.get_metrics_by_list(["GD", "MS"], [{}])

    def test_cardinalities_and_error(self):
        a = [[0, 3], [0, 3], [1, 2], [2, 1]]
        r = [[0, 3], [3, 0]]
        result = pf.metric_tpfront(a, r, ["ER", "ONVG", "OTNVG", "ONVGR", "PDI"])
        self.assertEqual(result, {"ER": 0.5, "ONVG": 3, "OTNVG": 1, "ONVGR": 1.5, "PDI": 0.5})

    def test_distances_unequal_sizes_and_original_normalisation(self):
        a, r = [[0, 3], [4, 0]], [[0, 0]]
        self.assertEqual(pf.metric_tpfront(a, r, ["GD", "IGD", "MPFE"]),
                         {"GD": 2.5, "IGD": 3, "MPFE": 4})
        self.assertEqual(pf.metric_tpfront(r, a, ["GD", "IGD", "MPFE"]),
                         {"GD": 3, "IGD": 2.5, "MPFE": 3})

    def test_directional_metrics(self):
        a = [[1, 1]]
        r = [[2, 2], [0, 4], [3, 0], [1, 1]]
        result = pf.metric_tpfront(a, r, ["GD+", "IGD+", "EPS", "C"])
        self.assertEqual(result, {"GD+": 0, "IGD+": 0.5, "EPS": 1, "C": 0.5})
        self.assertEqual(pf.metric_tpfront(r, a, ["C", "GD_PLUS", "IGD_PLUS"]),
                         {"C": 1, "GD_PLUS": math.sqrt(2) / 4 + 1.25, "IGD_PLUS": 0})
        self.assertEqual(pf.metric_tpfront(a, [[2, 3]], ["EPS"]), {"EPS": -1})

    def test_spread_disjoint_partial_and_constant(self):
        r = [[0, 2], [2, 0]]
        self.assertEqual(Metric([[5, 6], [6, 5]], r).MS(), 0)
        self.assertEqual(Metric([[0, 2], [1, 1]], r).MS(), 0.5)
        self.assertEqual(Metric([[1, 2]], [[1, 2]]).MS(), 1)
        self.assertAlmostEqual(Metric([[1, 2]], [[1, 3]]).MS(), math.sqrt(0.5))

    def test_class_defaults_overrides_and_aliases(self):
        obj = Metric(pareto_fronts=[[1, 1]], reference_fronts=[[1, 0]])
        self.assertEqual(obj.get_metrics_by_name("GD", "IGD+", "S"), [1, 1, 0])
        self.assertEqual(obj.get_metrics_by_list(["GD"], [{"pareto_front": [[1, 3]]}]), [3])
        self.assertEqual(pf.metric_tpfront([[1, 1]], [[1, 0]], ["IDG", "inverted_generational_distance"]),
                         {"IDG": 1, "inverted_generational_distance": 1})


class HypervolumeTests(unittest.TestCase):
    def test_custom_margin_on_inferred_point(self):
        # Componentwise worst point [2, 2] plus a margin of one.
        a = [[1, 2], [2, 1]]
        self.assertEqual(Volume(a).HV(all_fronts=a, hv_slide=1), 3)

    def test_explicit_point_and_stored_reference(self):
        a, r = [[1, 2], [2, 1]], [[1, 1]]
        self.assertEqual(pf.metric_volume(a, r, ["HV", "HAR"], [3, 3]), {"HV": 3, "HAR": 0.75})
        self.assertEqual(Volume(a, r).HAR(hv_point=[3, 3]), 0.75)
        self.assertEqual(pf.metric_volume(a, None, ["HV"], [3, 3]), {"HV": 3})
        self.assertEqual(Volume(a).HV(all_fronts=a), 10200)

    def test_boundary_and_invalid_points(self):
        obj = Volume([[1, 1]], [[2, 2]])
        self.assertEqual(obj.HV(hv_point=[1, 1]), 0)
        for point in (None, [1], [1, np.nan], [0, 2]):
            with self.assertRaises(ValueError):
                obj.HV(hv_point=point)
        with self.assertRaises(ValueError):
            obj.HAR(hv_point=[2, 2])


class CrossChecks(unittest.TestCase):
    def test_random_fronts_against_pairwise_definition(self):
        # Build a small dense all-pairs oracle. Production paths use row-wise
        # reductions and must agree even for ties and dominated duplicates.
        rng = np.random.default_rng(312)
        for dimensions in (2, 3, 5, 8):
            for _ in range(50):
                a = rng.integers(-4, 5, size=(25, dimensions)).astype(float)
                r = rng.integers(-4, 5, size=(11, dimensions)).astype(float)
                diffs = a[:, None] - a[None, :]
                dominance = (diffs <= 0).all(axis=2) & (diffs < 0).any(axis=2)
                keep = ~dominance.any(axis=0)
                expected = list(dict.fromkeys(map(tuple, a[keep])))
                np.testing.assert_array_equal(pf.find_reference_front(a), expected)
                self.assertAlmostEqual(pf.metric_front(a, ["RNI"])["RNI"], keep.mean())
                delta = a[:, None] - r[None, :]
                result = pf.metric_tpfront(a, r, ["EPS", "IGD+"])
                self.assertAlmostEqual(result["EPS"], delta.max(axis=2).min(axis=0).max())
                positive = np.sqrt((np.maximum(delta, 0) ** 2).sum(axis=2))
                self.assertAlmostEqual(result["IGD+"], positive.min(axis=0).mean())
