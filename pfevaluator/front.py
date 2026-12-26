"""Population metrics."""

import numpy as np

from pfevaluator.root import Root


class Metric(Root):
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
