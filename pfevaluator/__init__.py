"""pfevaluator: A library for evaluating performance metrics of Pareto fronts in multiple/many objective optimization problems

Use ParetoEvaluator for mixed objective directions and shared normalization.
The functional API defaults to minimization.
"""

from pfevaluator import front as _front
from pfevaluator import pfront as _pfront
from pfevaluator import tpfront as _tpfront
from pfevaluator import volume as _volume
from pfevaluator.evaluator import ParetoEvaluator, find_reference_front

__version__ = "1.2.0"

__all__ = ["ParetoEvaluator", "find_reference_front", "metric_front", "metric_pfront",
           "metric_tpfront", "metric_volume"]


def metric_front(list_fronts, metrics: list, reference_front=None) -> dict:
    """Evaluate individuals. PDI requires the pooled non-dominated reference front."""
    return _front.Metric(list_fronts, reference_front)._evaluate(metrics)


def metric_pfront(front, metrics: list, *, bins=10, bounds=None, xichma_shared=100) -> dict:
    """Evaluate one front with optional NDC grid settings and UD radius."""
    obj = _pfront.Metric(front)
    return obj._evaluate(
        metrics, options={
            "number_of_distinct_choices": {"bins": bins, "bounds": bounds},
            "uniform_distribution": {"xichma_shared": xichma_shared},
        }
    )


def metric_tpfront(pareto_front, reference_front, metrics: list) -> dict:
    """Compare the obtained front with a reference front."""
    return _tpfront.Metric(pareto_front, reference_front)._evaluate(metrics)


def metric_volume(pareto_front, reference_front, metrics: list, hv_point=None, all_fronts=None) -> dict:
    """Evaluate HV and HAR. An explicit reference point is used unchanged."""
    obj = _volume.Metric(pareto_front, reference_front)
    return obj._evaluate(metrics, hv_point=hv_point, all_fronts=all_fronts)
