"""Analytic checks of dominated volume and its independent inclusion-exclusion formula."""

import unittest

import numpy as np

from pfevaluator.volume import Metric


class HypervolumeTests(unittest.TestCase):
    def test_intervals(self):
        self.assertEqual(Metric([[2], [-3], [0]]).HV(hv_point=[4]), 7)

    def test_overlapping_boxes(self):
        # Two boxes of volume 4 overlap in a box of volume 2. A duplicate,
        # a dominated point and a zero-width box must leave the union unchanged.
        a = [[0, 1, 0], [1, 0, 0], [1, 1, 1], [0, 1, 0], [0, 0, 2]]
        self.assertEqual(Metric(a).HV(hv_point=[2, 2, 2]), 6)

    def test_many_objectives(self):
        # Only the unit cube in the lower corner is uncovered.
        for dimensions in range(2, 9):
            volume = Metric(np.eye(dimensions)).HV(hv_point=[2] * dimensions)
            self.assertEqual(volume, 2**dimensions - 1)

    def test_against_inclusion_exclusion(self):
        # The intersection of any subset of boxes starts at its componentwise
        # maximum. Alternate signs by subset cardinality to get the union.
        rng = np.random.default_rng(42)
        masks = np.arange(1, 256)[:, None] & (1 << np.arange(8))
        signs = np.where(np.count_nonzero(masks, axis=1) % 2, 1, -1)
        for dimensions in range(2, 8):
            ref = np.ones(dimensions)
            for _ in range(10):
                a = rng.uniform(-1, 1, size=(8, dimensions))
                corners = np.where(masks[:, :, None], a, -np.inf).max(axis=1)
                expected = np.prod(ref - corners, axis=1) @ signs
                self.assertAlmostEqual(Metric(a).HV(hv_point=ref), expected)
