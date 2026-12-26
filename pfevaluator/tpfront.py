"""Metrics comparing an obtained front A with a reference front R."""

import numpy as np

from pfevaluator import front, pfront


def _nearest(a, r, inverted=False, positive=False):
    """Minimum distances for each source row, without building an |A| x |R| tensor."""
    source = r if inverted else a
    distances = np.empty(len(source))
    for i, point in enumerate(source):
        # Even for IGD+, only the amount by which A is worse than R counts.
        delta = a - point if inverted else point - r
        if positive:
            np.maximum(delta, 0, out=delta)
        distances[i] = np.linalg.norm(delta, axis=1).min()
    return distances


class Metric(pfront.Metric, front.Metric):
    def error_ratio(self, pareto_front=None, reference_front=None):
        """Fraction of obtained rows absent from the reference front."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "ER")
        reference = set(map(tuple, r))
        return sum(tuple(point) not in reference for point in a) / len(a)

    def overall_true_non_dominated_vector_generation(self, pareto_front=None, reference_front=None):
        """Number of distinct obtained vectors also present in the reference front."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "OTNVG")
        return len(set(map(tuple, r)).intersection(map(tuple, a)))

    def overall_non_dominated_vector_generation_ratio(self, pareto_front=None, reference_front=None):
        """Ratio of non-dominated front cardinalities, which can exceed one."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "ONVGR")
        return self.ONVG(a) / self.ONVG(r)

    def maximum_spread(self, pareto_front=None, reference_front=None):
        """RMS fraction of the reference range covered in each objective."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "MS")
        lower, upper = r.min(axis=0), r.max(axis=0)
        overlap = np.minimum(a.max(axis=0), upper) - np.maximum(a.min(axis=0), lower)
        # A constant objective is covered iff its value is inside A's range.
        fractions = (overlap >= 0).astype(float)
        np.divide(np.maximum(overlap, 0), upper - lower, out=fractions, where=upper > lower)
        return np.sqrt(np.mean(fractions ** 2))

    def generational_distance(self, pareto_front=None, reference_front=None):
        """Original p=2 GD, with front cardinality outside the square root."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "GD")
        return np.linalg.norm(_nearest(a, r)) / len(a)

    def inverted_generational_distance(self, pareto_front=None, reference_front=None):
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "IGD")
        return np.linalg.norm(_nearest(a, r, inverted=True)) / len(r)

    def maximum_pareto_front_error(self, pareto_front=None, reference_front=None):
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "MPFE")
        return _nearest(a, r).max()

    def generational_distance_plus(self, pareto_front=None, reference_front=None):
        """Mean distance to R ignoring objectives improved by A."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "GD+")
        return _nearest(a, r, positive=True).mean()

    def inverted_generational_distance_plus(self, pareto_front=None, reference_front=None):
        """Mean distance from R to A ignoring objectives improved by A."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "IGD+")
        return _nearest(a, r, inverted=True, positive=True).mean()

    def additive_epsilon(self, pareto_front=None, reference_front=None):
        """Smallest additive shift of R for which A weakly dominates R."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "EPS")
        return max((a - point).max(axis=1).min() for point in r)

    def set_coverage(self, pareto_front=None, reference_front=None):
        """Fraction of R weakly dominated by at least one member of A."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "C")
        return sum(np.any(np.all(a <= point, axis=1)) for point in r) / len(r)

    ER = error_ratio
    OTNVG = overall_true_non_dominated_vector_generation
    ONVGR = overall_non_dominated_vector_generation_ratio
    MS = maximum_spread
    GD = generational_distance
    IGD = inverted_generational_distance
    MPFE = maximum_pareto_front_error
    GD_PLUS = generational_distance_plus
    IGD_PLUS = inverted_generational_distance_plus
    EPS = additive_epsilon
    C = set_coverage
