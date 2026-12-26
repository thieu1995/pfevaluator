"""Check the alternative conventions and opt-in analyses on small hand-worked fronts."""

import math
import unittest

import numpy as np

from pfevaluator import ParetoEvaluator, metric_pfront, metric_tpfront, metric_volume


class DistanceTests(unittest.TestCase):
    def test_distance_conventions(self):
        # Distances A -> R are [3, 4]. Distances R -> A are [3].
        ev = ParetoEvaluator([[0, 3], [4, 0]], [[0, 0]])
        expected = {"GD": 2.5, "GD_MEAN": 3.5, "IGD_MEAN": 3, "STD_GD": 0.5,
                    "STD_IGD": 0, "STD_IGD+": 0, "HD": 4, "AHD": 3.5}
        for name, result in ev.evaluate(expected.keys()).items():
            self.assertAlmostEqual(result, expected[name], msg=name)
        self.assertAlmostEqual(ev.AHD(p=2), math.sqrt(12.5))
        self.assertEqual(ParetoEvaluator([[1]], [[1]]).AHD(), 0)
        self.assertEqual(ParetoEvaluator([[0, 0]], [[0, 3], [4, 0]]).HD(), 4)
        with self.assertRaises(ValueError):
            ev.AHD(p=0)

    def test_legacy_and_long_names(self):
        a, r = [[0, 3], [4, 0]], [[0, 0]]
        obj = ParetoEvaluator(a, r)
        self.assertEqual(obj.get_metrics_by_list_names("HD"), {"HD": 4})
        self.assertEqual(metric_tpfront(a, r, "HD"), {"HD": 4})
        self.assertEqual(metric_tpfront(a, r, ["HD", "AHD", "STD_IGD+"]),
                         obj.evaluate(["HD", "AHD", "STD_IGD+"]))
        self.assertEqual(obj.evaluate("mean_generational_distance")["mean_generational_distance"], 3.5)
        with self.assertRaises(ValueError):
            obj.get_metric_by_name("HD", 3)

    def test_strict_coverage_and_ratio(self):
        # A tie counts only in weak coverage. [1, 2] strictly dominates [2, 2].
        obj = ParetoEvaluator([[1, 2], [4, 1]], [[1, 2], [2, 2], [3, 1]])
        self.assertAlmostEqual(obj.C(), 2 / 3)
        self.assertAlmostEqual(obj.C(strict=True), 1 / 3)
        self.assertAlmostEqual(obj.CR(), 2 / 3)
        self.assertAlmostEqual(obj.CR(strict=True), 2 / 3)
        with self.assertRaises(ValueError):
            ParetoEvaluator([[1, 1]], [[2, 2]]).evaluate("CR")

    def test_multiplicative_epsilon_uses_original_units(self):
        # Cost ratio is 2/4. The maximized quality ratio is 12/4.
        for normalize in (False, True):
            ev = ParetoEvaluator([[2, 4]], [[4, 12]], directions=["min", "max"], normalize=normalize)
            self.assertEqual(ev.evaluate("EPS_MULT"), {"EPS_MULT": 3})
        self.assertEqual(metric_tpfront([[1, 2]], [[4, 4]], ["EPS_MULT"]), {"EPS_MULT": 0.5})
        for invalid in (0, -1):
            with self.assertRaises(ValueError):
                ParetoEvaluator([[invalid]], [[1]]).EPS_MULT()


class DistributionTests(unittest.TestCase):
    def test_neighbours(self):
        # Pair distances are 1, 2 and 3. Nearest distances are 1, 1 and 2.
        ev = ParetoEvaluator([[0], [1], [3]])
        self.assertEqual(ev.UNIFORMITY(), 1)
        self.assertEqual(ev.AD(), 2)
        self.assertAlmostEqual(ev.AND(), 4 / 3)
        self.assertEqual(ev.AND(k=2), 2)
        self.assertEqual(ev.AND(k=99), 2)
        self.assertAlmostEqual(ev.S(ddof=0), math.sqrt(2) / 3)
        self.assertAlmostEqual(ev.S(), math.sqrt(1 / 3))
        self.assertEqual(metric_pfront([[0], [0], [1]], ["UNIFORMITY"]), {"UNIFORMITY": 0})
        for options in ({"AND": {"k": 0}}, {"S": {"ddof": 2}}):
            with self.assertRaises(ValueError):
                ev.evaluate(options)

    def test_projected_crowding(self):
        # In 2D each projection drops one coordinate. With three points
        # the two remaining neighbours contribute their full L1 distances.
        ev = ParetoEvaluator([[0, 3], [1, 2], [3, 0]])
        np.testing.assert_array_equal(ev.crowding_distance(), [8, 6, 10])
        self.assertEqual(ev.ACD(), 8)
        singleton = ParetoEvaluator([[2, 3]])
        self.assertEqual(singleton.evaluate(["AD", "AND", "ACD", "UNIFORMITY"]),
                         {"AD": 0, "AND": 0, "ACD": 0, "UNIFORMITY": 0})

    def test_ranks_and_pooled_distance(self):
        a = [[3, 4], [1, 3], [1, 3], [3, 3], [4, 1]]
        obj = ParetoEvaluator(a, [[1, 1]])
        np.testing.assert_array_equal(obj.pareto_ranks(), [2, 0, 0, 1, 0])
        np.testing.assert_array_equal(obj.pareto_ranks(normalize=True), [1, 0, 0, 0.5, 0])
        self.assertEqual(obj.RANK_KS(), 1)
        self.assertEqual(ParetoEvaluator(a, a).RANK_KS(), 0)
        np.testing.assert_array_equal(ParetoEvaluator([[1], [5]], directions="max").pareto_ranks(), [1, 0])

    def test_conflict(self):
        # Opposite ranks 0,1,2 versus 2,1,0 give a rank distance of 4.
        ev = ParetoEvaluator([[1, 6], [2, 4], [3, 2]])
        self.assertEqual(ev.objective_conflict(0, 1, normalized=False), 4)
        self.assertEqual(ev.objective_conflict(0, 1), 1)
        self.assertAlmostEqual(ev.objective_conflict(0, 1, "direct"), 7 / 12)
        self.assertAlmostEqual(ev.objective_conflict(0, 1, "maxmin"), 2 / 3)
        mixed = ParetoEvaluator([[1, 6], [2, 4], [3, 2]], directions=["min", "max"])
        self.assertEqual(mixed.objective_conflict(0, 1), 0)
        self.assertEqual(ParetoEvaluator([[0, 1]]).objective_conflict(0, 1), 0)
        for args in ((0, 2), (0, 1, "unknown")):
            with self.assertRaises(ValueError):
                ev.objective_conflict(*args)


class PreferenceTests(unittest.TestCase):
    def test_selection_and_balance(self):
        ev = ParetoEvaluator([[0, 0], [1, 1], [0, 2], [2, 0]])
        np.testing.assert_allclose(ev.preference_loss([1, 1]), [0, 0, math.log(2), math.log(2)])
        mixed = ParetoEvaluator([[10, 70], [20, 90]], directions=["min", "max"], normalize=True)
        self.assertEqual(mixed.best_index([1, 3]), 1)
        self.assertEqual(mixed.best_index([1, 1]), 0)
        with self.assertRaises(ValueError):
            ev.best_index([0, 0])
        with self.assertRaises(ValueError):
            ev.preference_loss([0, 1])

    def test_region_translation(self):
        # Pivot [2, 1] moves onto the diagonal at [2, 2]. The second point
        # lies outside the region, leaving distance 1 and a 2 by 2 box.
        ev = ParetoEvaluator([[2, 1], [3, 0]], [[1, 2]], hv_point=[4, 4])
        self.assertEqual(ev.evaluate_region([0, 0]), {"R-IGD": 1, "R-HV": 4})
        mixed = ParetoEvaluator([[2, 9]], [[1, 8]], directions=["min", "max"],
                                normalize=True, bounds=([0, 0], [10, 10]))
        self.assertAlmostEqual(mixed.evaluate_region([0, 10], weights=[1, 1])["R-IGD"], 0.1)
        with self.assertRaises(ValueError):
            ev.evaluate_region([1, 1], delta=0)


class VolumeTests(unittest.TestCase):
    def test_contributions(self):
        # Removing either duplicate alone leaves the same union.
        ev = ParetoEvaluator([[1, 2], [1, 2], [2, 1], [2, 2]], hv_point=[3, 3])
        np.testing.assert_array_equal(ev.hypervolume_contributions(), [0, 0, 1, 0])
        np.testing.assert_array_equal(ParetoEvaluator([[1]], hv_point=[3]).hypervolume_contributions(), [2])

    def test_sampling(self):
        a = [[1, 2], [2, 1]]
        ev = ParetoEvaluator(a, hv_point=[3, 3])
        value = ev.HV_MC(samples=30000, seed=7)
        self.assertEqual(value, ev.evaluate({"HV_MC": {"seed": 7, "samples": 30000}})["HV_MC"])
        self.assertAlmostEqual(value, ev.HV(), delta=0.05)
        self.assertEqual(metric_volume([[1]], None, ["HV_MC"], [3]), {"HV_MC": 2})
        for point, samples in (([1, 2], 100), ([3, 3], 0)):
            with self.assertRaises(ValueError):
                ParetoEvaluator(a, hv_point=point).HV_MC(samples=samples)
