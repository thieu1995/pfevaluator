"""Population metrics."""

import numpy as np

from pfevaluator.root import Root


class Metric(Root):
    def pareto_ranks(self, fronts=None, normalize=False):
        """Return the zero-based non-dominated layer of every input row."""
        points = self._front(fronts)
        ranks = np.zeros(len(points), dtype=int)
        # A dominator always precedes the dominated row in lexicographic order.
        # Equal rows have the same rank and never dominate each other.
        order = np.lexsort(points.T[::-1])
        for i, index in enumerate(order):
            earlier = order[:i]
            candidates = points[earlier]
            better = np.all(candidates <= points[index], axis=1) & np.any(candidates < points[index], axis=1)
            if better.any():
                ranks[index] = ranks[earlier[better]].max() + 1
        if normalize:
            return ranks / max(1, ranks.max())
        return ranks

    def ratio_of_non_dominated_individuals(self, fronts=None):
        """Fraction of individuals that are non-dominated, retaining multiplicities."""
        return float(np.mean(~self.find_dominates_list(fronts)))

    def pareto_dominance_indicator(self, pareto_front=None, reference_front=None):
        """Share of the pooled non-dominated front contributed by this run."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "PDI")
        pooled = set(map(tuple, r))
        return len(pooled.intersection(map(tuple, a))) / len(pooled)

    RNI = ratio_of_non_dominated_individuals
    PDI = pareto_dominance_indicator
