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


def _coverage(a, r, strict):
    covered = 0
    for point in r:
        mask = np.all(a <= point, axis=1)
        if strict:
            mask &= np.any(a < point, axis=1)
        covered += int(mask.any())
    return covered / len(r)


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

    def mean_generational_distance(self, pareto_front=None, reference_front=None):
        """Arithmetic mean of the distances from A to R."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "GD_MEAN")
        return _nearest(a, r).mean()

    def mean_inverted_generational_distance(self, pareto_front=None, reference_front=None):
        """Arithmetic mean of the distances from R to A."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "IGD_MEAN")
        return _nearest(a, r, inverted=True).mean()

    def std_gd(self, pareto_front=None, reference_front=None):
        """Population standard deviation of distances from A to R."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "STD_GD")
        return _nearest(a, r).std()

    def std_igd(self, pareto_front=None, reference_front=None):
        """Population standard deviation of distances from R to A."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "STD_IGD")
        return _nearest(a, r, inverted=True).std()

    def std_igd_plus(self, pareto_front=None, reference_front=None):
        """Population standard deviation of the one-sided IGD+ distances."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "STD_IGD+")
        return _nearest(a, r, inverted=True, positive=True).std()

    def hausdorff_distance(self, pareto_front=None, reference_front=None):
        """Largest nearest-neighbour distance in either direction."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "HD")
        return max(_nearest(a, r).max(), _nearest(r, a).max())

    def averaged_hausdorff_distance(self, pareto_front=None, reference_front=None, p=1):
        """Maximum of the two directional power means, with p >= 1."""
        if not np.isfinite(p) or p < 1:
            raise ValueError("p must be finite and at least one")
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "AHD")

        def power_mean(distances):
            scale = distances.max()
            if scale == 0:
                return 0.0
            return scale * np.mean((distances / scale) ** p) ** (1 / p)

        return max(power_mean(_nearest(a, r)), power_mean(_nearest(r, a)))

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

    def multiplicative_epsilon(self, pareto_front=None, reference_front=None, signs=None):
        """Worst best objective ratio for positive data in original units."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "EPS_MULT")
        if signs is None:
            signs = np.ones(a.shape[1])
        # Undo orientation. Maximizing objectives require the reciprocal ratio.
        a, r = a * signs, r * signs
        if np.any(a <= 0) or np.any(r <= 0):
            raise ValueError("EPS_MULT requires strictly positive original coordinates")
        return max(np.where(signs > 0, a / point, point / a).max(axis=1).min() for point in r)

    def set_coverage(self, pareto_front=None, reference_front=None, strict=False):
        """Fraction of R covered by A. Strict dominance excludes exact ties."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "C")
        return _coverage(a, r, strict)

    def coverage_ratio(self, pareto_front=None, reference_front=None, strict=False):
        """Directional coverage divided by reverse coverage."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "CR")
        reverse = _coverage(r, a, strict)
        if reverse == 0:
            raise ValueError("CR is undefined when reverse coverage is zero")
        return _coverage(a, r, strict) / reverse

    def rank_distance(self, pareto_front=None, reference_front=None):
        """Two-sample KS statistic comparing non-dominated layers of A and R."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "RANK_KS")
        ranks = self.pareto_ranks(np.vstack((a, r)))
        n = ranks.max() + 1
        cdf_a = np.bincount(ranks[:len(a)], minlength=n).cumsum() / len(a)
        cdf_r = np.bincount(ranks[len(a):], minlength=n).cumsum() / len(r)
        return np.abs(cdf_a - cdf_r).max()

    ER = error_ratio
    OTNVG = overall_true_non_dominated_vector_generation
    ONVGR = overall_non_dominated_vector_generation_ratio
    MS = maximum_spread
    GD = generational_distance
    IGD = inverted_generational_distance
    GD_MEAN = mean_generational_distance
    IGD_MEAN = mean_inverted_generational_distance
    STD_GD = std_gd
    STD_IGD = std_igd
    STD_IGD_PLUS = std_igd_plus
    HD = hausdorff_distance
    AHD = averaged_hausdorff_distance
    MPFE = maximum_pareto_front_error
    GD_PLUS = generational_distance_plus
    IGD_PLUS = inverted_generational_distance_plus
    EPS = additive_epsilon
    EPS_MULT = multiplicative_epsilon
    C = set_coverage
    CR = coverage_ratio
    RANK_KS = rank_distance
