"""Public object-oriented API. Inputs are always in the original objective units."""

from collections.abc import Mapping, Sequence

import numpy as np
from numpy.typing import ArrayLike

from .root import Root
from .tpfront import Metric as Indicators
from .volume import Metric as Volume


def _signs(directions, size):
    if isinstance(directions, str):
        directions = [directions] * size
    labels = np.asarray(directions)
    if labels.shape != (size,) or not np.isin(labels, ["min", "max"]).all():
        raise ValueError("Provide 'min' or 'max' for each objective")
    return np.where(labels == "min", 1.0, -1.0)


def find_reference_front(all_possible_fronts: ArrayLike, *, directions="min") -> np.ndarray:
    """Return unique non-dominated rows in original units and first-occurrence order.

    Pass one direction for all objectives or one per column. Pool trials vertically
    before calling this function to build a common empirical reference.
    """
    points = Root()._front(all_possible_fronts)
    signs = _signs(directions, points.shape[1])
    return Root().find_reference_front(points * signs) * signs


class ParetoEvaluator:
    """Evaluate one population or front, optionally against a reference front.

    Parameters
    ----------
    pareto_front : array-like
        Rows are solutions, columns are objectives. Duplicates are retained.
    reference_front : array-like, optional
        Known Pareto front or empirical reference in the same objective order.
    directions : str or sequence of str
        One of "min" or "max" for all objectives, or one per column.
    normalize : bool
        Scale both fronts and the HV point with the same min-max transformation.
    bounds : pair of vectors, optional
        Physical lower and upper limits for normalization and NDC. Defaults to
        the joint extrema of the supplied fronts. Bounds must contain both fronts.
    hv_point : vector, optional
        Common worst corner in original units. Required for HV and HAR.
    """

    _single = ("RNI", "ONVG", "S", "STE", "UD", "NDC")
    _paired = ("PDI", "ER", "OTNVG", "ONVGR", "MS", "GD", "IGD", "MPFE",
               "GD+", "IGD+", "EPS", "C")

    def __init__(self, pareto_front: ArrayLike, reference_front: ArrayLike | None = None, *,
                 directions: str | Sequence[str] = "min", normalize: bool = False,
                 bounds: ArrayLike | None = None, hv_point: ArrayLike | None = None):
        a = Root()._front(pareto_front)
        r = Root.check_convert_front(reference_front)
        size = a.shape[1]
        if r is not None and r.shape[1] != size:
            raise ValueError("Fronts must have the same number of objectives")
        if not isinstance(normalize, (bool, np.bool_)):
            raise ValueError("normalize must be a boolean")
        signs = _signs(directions, size)
        lower, upper = a.min(axis=0), a.max(axis=0)
        if r is not None:
            lower = np.minimum(lower, r.min(axis=0))
            upper = np.maximum(upper, r.max(axis=0))
        if bounds is not None:
            limits = Root.check_convert_front(bounds)
            if limits.shape != (2, size) or np.any(limits[0] > lower) or np.any(limits[1] < upper):
                raise ValueError("bounds must contain both fronts in every objective")
            lower, upper = limits

        # Orient the best corner towards zero. Constant columns have unit scale
        # so a worse HV point still defines a meaningful positive width.
        origin = np.where(signs > 0, lower, upper)
        scale = np.where(upper > lower, upper - lower, 1.0)

        def transform(values):
            if values is None:
                return None
            return signs * ((values - origin) / scale if normalize else values)

        # Preserve exact equality and dominance even when scaling rounds nearby values.
        self._raw = Indicators(a * signs, None if r is None else r * signs)
        self._scaled = Indicators(transform(a), transform(r)) if normalize else self._raw
        self._grid = np.sort(transform(np.stack((lower, upper))), axis=0)
        self._radius = 0.1 if normalize else 100.0
        self._volume = Volume(self._scaled.pareto_front, self._scaled.reference_front)
        self._point = None
        if hv_point is not None:
            point = np.asarray(hv_point, dtype=float)
            if point.shape != (size,) or not np.isfinite(point).all():
                raise ValueError("Expected one finite HV coordinate per objective")
            self._point = transform(point)

    @property
    def available_metrics(self) -> tuple[str, ...]:
        """Canonical names supported by the inputs provided at construction."""
        names = self._single
        paired = self._raw.reference_front is not None
        if paired:
            names += self._paired
        if self._point is not None:
            names += ("HV", "HAR") if paired else ("HV",)
        return names

    def get_metric_by_name(self, metric_name: str, paras: dict | None = None):
        """Return one scalar given an abbreviation or a full method name."""
        for code in self._single + self._paired + ("HV", "HAR"):
            alias = code.replace("+", "_PLUS")
            method = getattr(self, alias)
            if metric_name in (code, alias, method.__name__):
                return method(**(paras or {}))
        raise ValueError(f"Unknown metric {metric_name!r}")

    def get_metrics_by_dict(self, metrics_dict: Mapping) -> dict:
        """Map metric names to their results using individual parameter dictionaries."""
        return {key: self.get_metric_by_name(key, params) for key, params in metrics_dict.items()}

    def get_metrics_by_list_names(self, list_metric_names, list_paras=None) -> dict:
        """Evaluate a list of names with an optional matching list of parameters."""
        names = list(list_metric_names)
        params = [None] * len(names) if list_paras is None else list_paras
        if len(names) != len(params):
            raise ValueError("Expected one parameter dictionary per metric")
        return {key: self.get_metric_by_name(key, p) for key, p in zip(names, params)}

    def evaluate(self, metrics=None) -> dict:
        """Evaluate a name, sequence or parameter mapping. Default to all available metrics."""
        if metrics is None:
            metrics = self.available_metrics
        if isinstance(metrics, Mapping):
            return self.get_metrics_by_dict(metrics)
        if isinstance(metrics, str):
            metrics = [metrics]
        return self.get_metrics_by_list_names(metrics)

    def ratio_of_non_dominated_individuals(self):
        """Fraction of non-dominated individuals, counting duplicates."""
        return self._raw.RNI()

    def pareto_dominance_indicator(self):
        """Fraction of the pooled reference contributed by this run."""
        return self._raw.PDI()

    def overall_non_dominated_vector_generation(self):
        """Number of distinct non-dominated vectors."""
        return self._raw.ONVG()

    def uniform_distribution(self, radius=None):
        """Uniformity of neighbour counts. Radius defaults to 0.1 normalized or 100 raw."""
        return float(self._scaled.UD(xichma_shared=self._radius if radius is None else radius))

    def number_of_distinct_choices(self, bins=10):
        """Count occupied cells with the same number of bins along each axis."""
        return self._scaled.NDC(bins=bins, bounds=self._grid)

    def spacing(self):
        """Sample deviation of nearest Manhattan distances."""
        return float(self._scaled.S())

    def spacing_to_extent(self):
        """Variance of nearest Euclidean distances divided by total extent."""
        return float(self._scaled.STE())

    def error_ratio(self):
        """Fraction of obtained rows absent from the reference."""
        return self._raw.ER()

    def overall_true_non_dominated_vector_generation(self):
        """Number of distinct reference matches."""
        return self._raw.OTNVG()

    def overall_non_dominated_vector_generation_ratio(self):
        """Ratio of non-dominated cardinalities."""
        return self._raw.ONVGR()

    def maximum_spread(self):
        """Root mean square of covered reference ranges."""
        return float(self._scaled.MS())

    def generational_distance(self):
        """Euclidean nearest distances from the obtained front to the reference."""
        return float(self._scaled.GD())

    def inverted_generational_distance(self):
        """Euclidean nearest distances from the reference to the obtained front."""
        return float(self._scaled.IGD())

    def maximum_pareto_front_error(self):
        """Largest distance to the nearest reference vector."""
        return float(self._scaled.MPFE())

    def generational_distance_plus(self):
        """Mean distance to the reference counting only inferior objectives."""
        return float(self._scaled.GD_PLUS())

    def inverted_generational_distance_plus(self):
        """Mean distance from the reference counting only inferior objectives."""
        return float(self._scaled.IGD_PLUS())

    def additive_epsilon(self):
        """Minimum common additive shift of the oriented reference."""
        return float(self._scaled.EPS())

    def set_coverage(self):
        """Fraction of reference rows weakly dominated by the obtained front."""
        return float(self._raw.C())

    def hyper_volume(self):
        """Exact dominated volume in the configured units."""
        return self._volume.HV(hv_point=self._point)

    def hyper_area_ratio(self):
        """Ratio of obtained to reference hypervolume using one common point."""
        return self._volume.HAR(hv_point=self._point)

    RNI = ratio_of_non_dominated_individuals
    PDI = pareto_dominance_indicator
    ONVG = overall_non_dominated_vector_generation
    UD = uniform_distribution
    NDC = number_of_distinct_choices
    S = spacing
    STE = spacing_to_extent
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
    HV = hyper_volume
    HAR = hyper_area_ratio
