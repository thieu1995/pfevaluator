"""Metrics requiring only the obtained front."""

import numpy as np

from pfevaluator.root import Root


def _neighbour_distances(points, order):
    """Exclude the current row, retaining any other copy at distance zero."""
    nearest = np.empty(len(points))
    for i, point in enumerate(points):
        distances = np.linalg.norm(points - point, ord=order, axis=1)
        distances[i] = np.inf
        nearest[i] = distances.min()
    return nearest


class Metric(Root):
    def uniform_distribution(self, pareto_front=None, xichma_shared=100):
        """Uniformity of neighbour counts within a fixed Euclidean radius."""
        points = self._front(pareto_front)
        if not np.isfinite(xichma_shared) or xichma_shared <= 0:
            raise ValueError("The sharing radius must be positive and finite")
        if len(points) == 1:
            return 1.0
        counts = [np.count_nonzero(np.linalg.norm(points - p, axis=1) < xichma_shared) - 1
                  for p in points]
        return 1.0 / (1.0 + np.std(counts, ddof=1))

    def number_of_distinct_choices(self, pareto_front=None, bins=10, bounds=None):
        """Count occupied grid cells. Use shared (lower, upper) bounds across runs."""
        points = self._front(pareto_front)
        if isinstance(bins, bool) or not isinstance(bins, (int, np.integer)) or bins < 1:
            raise ValueError("bins must be a positive integer")
        if bounds is None:
            lower, upper = points.min(axis=0), points.max(axis=0)
        else:
            limits = self.check_convert_front(bounds)
            if limits.shape != (2, points.shape[1]):
                raise ValueError("Expected lower and upper bounds for each objective")
            lower, upper = limits
            if np.any(points < lower) or np.any(points > upper):
                raise ValueError("All points must lie within the grid bounds")
        width = upper - lower
        scaled = (points - lower) / np.where(width > 0, width, 1)
        cells = np.minimum(np.floor(scaled * bins), bins - 1)
        return len(np.unique(cells, axis=0))

    def overall_non_dominated_vector_generation(self, pareto_front=None, reference_front=None):
        """Number of distinct non-dominated objective vectors found."""
        return len(self.find_reference_front(pareto_front))

    def spacing(self, pareto_front=None, reference_front=None, ddof=1):
        """Deviation of nearest Manhattan distances, sample (1) or population (0)."""
        if ddof not in (0, 1):
            raise ValueError("ddof must be 0 or 1")
        points = self._front(pareto_front)
        if len(points) == 1:
            return 0.0
        return np.std(_neighbour_distances(points, 1), ddof=ddof)

    def spacing_to_extend(self, pareto_front=None, reference_front=None):
        """Sample variance of nearest Euclidean distances divided by total extent."""
        points = self._front(pareto_front)
        extent = np.ptp(points, axis=0).sum()
        if extent == 0:
            return 0.0
        return np.var(_neighbour_distances(points, 2), ddof=1) / extent

    def uniformity(self, pareto_front=None):
        """Minimum Euclidean separation, including zero for duplicate points."""
        points = self._front(pareto_front)
        return _neighbour_distances(points, 2).min() if len(points) > 1 else 0.0

    def average_distance(self, pareto_front=None):
        """Mean Euclidean distance over unordered pairs of different rows."""
        points = self._front(pareto_front)
        n = len(points)
        if n == 1:
            return 0.0
        total = sum(np.linalg.norm(points[:i] - points[i], axis=1).sum() for i in range(1, n))
        return total / (n * (n - 1) / 2)

    def average_nearest_distance(self, pareto_front=None, k=1):
        """Average distance to the k nearest other rows, using all if fewer exist."""
        if isinstance(k, bool) or not isinstance(k, (int, np.integer)) or k < 1:
            raise ValueError("k must be a positive integer")
        points = self._front(pareto_front)
        if len(points) == 1:
            return 0.0
        k = min(k, len(points) - 1)
        total = 0.0
        for i, point in enumerate(points):
            distances = np.linalg.norm(points - point, axis=1)
            distances[i] = np.inf
            total += np.partition(distances, k - 1)[:k].mean()
        return total / len(points)

    def crowding_distance(self, pareto_front=None):
        """Per-row sum of distances to two neighbours in each axis projection."""
        points = self._front(pareto_front)
        result = np.zeros(len(points))
        # Project onto the hyperplane perpendicular to each objective. The
        # point itself is one zero among the three smallest distances.
        k = min(len(points), 3)
        for axis in range(points.shape[1]):
            projected = np.delete(points, axis, axis=1)
            for i, point in enumerate(projected):
                distances = np.linalg.norm(projected - point, axis=1)
                result[i] += np.partition(distances, k - 1)[:k].sum()
        return result

    def average_crowding_distance(self, pareto_front=None):
        """Mean projected crowding distance."""
        return self.crowding_distance(pareto_front).mean()

    def objective_conflict(self, a, b, method="rank", normalized=True):
        """Pairwise L1 disagreement between oriented losses or their ranks."""
        points = self._front()
        for index in (a, b):
            if isinstance(index, bool) or not isinstance(index, (int, np.integer)) or not 0 <= index < points.shape[1]:
                raise ValueError("Choose valid objective column indices")
        values = points[:, [a, b]]
        n = len(values)
        if method == "rank":
            # Average the positions of tied values. The maximum possible
            # rank distance is attained by two opposite permutations.
            for j in (0, 1):
                x = values[:, j]
                ordered = np.sort(x)
                values[:, j] = (ordered.searchsorted(x) + ordered.searchsorted(x, side="right")) / 2
            denominator = n * n // 2
        elif method in ("direct", "maxmin"):
            values -= values.min(axis=0)
            ranges = values.max(axis=0)
            denominator = n * ranges.max()
            if method == "maxmin":
                values /= np.where(ranges > 0, ranges, 1)
                denominator = n
        else:
            raise ValueError("method must be 'rank', 'direct' or 'maxmin'")
        conflict = np.abs(values[:, 0] - values[:, 1]).sum()
        return float(conflict / denominator if normalized and denominator else conflict)

    UNIFORMITY = uniformity
    AD = average_distance
    AND = average_nearest_distance
    ACD = average_crowding_distance
    UD = uniform_distribution
    NDC = number_of_distinct_choices
    ONVG = overall_non_dominated_vector_generation
    S = spacing
    STE = spacing_to_extend
