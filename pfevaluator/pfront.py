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
        if not isinstance(bins, (int, np.integer)) or bins < 1:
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

    def spacing(self, pareto_front=None, reference_front=None):
        """Schott spacing, the sample deviation of nearest Manhattan distances."""
        points = self._front(pareto_front)
        if len(points) == 1:
            return 0.0
        return np.std(_neighbour_distances(points, 1), ddof=1)

    def spacing_to_extend(self, pareto_front=None, reference_front=None):
        """Sample variance of nearest Euclidean distances divided by total extent."""
        points = self._front(pareto_front)
        extent = np.ptp(points, axis=0).sum()
        if extent == 0:
            return 0.0
        return np.var(_neighbour_distances(points, 2), ddof=1) / extent

    UD = uniform_distribution
    NDC = number_of_distinct_choices
    ONVG = overall_non_dominated_vector_generation
    S = spacing
    STE = spacing_to_extend
