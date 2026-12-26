"""Public object-oriented API. Inputs are always in the original objective units."""

from collections.abc import Mapping, Sequence

import numpy as np
from numpy.typing import ArrayLike

from .history import _prefixes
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

    _single = ("RNI", "ONVG", "S", "STE", "UD", "NDC", "UNIFORMITY", "AD", "AND", "ACD")
    _paired = ("PDI", "ER", "OTNVG", "ONVGR", "MS", "GD", "IGD", "MPFE",
               "GD+", "IGD+", "EPS", "C", "GD_MEAN", "IGD_MEAN", "STD_GD",
               "STD_IGD", "STD_IGD+", "HD", "AHD", "RANK_KS")
    _opt_in = ("EPS_MULT", "CR", "HV_MC")

    def __init__(self, pareto_front: ArrayLike, reference_front: ArrayLike | None = None, *,
                 directions: str | Sequence[str] = "min", normalize: bool = False,
                 bounds: ArrayLike | None = None, hv_point: ArrayLike | None = None):
        a = Root()._front(pareto_front)
        r = Root.check_convert_front(reference_front)
        size = a.shape[1]
        if r is not None and r.shape[1] != size:
            raise ValueError("Fronts must have the same number of objectives")
        if not isinstance(normalize, (bool, np.bool_)):
            # Keep the same public exception as the other invalid evaluator options.
            raise ValueError("normalize must be a boolean")  # noqa: TRY004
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

        # Preserve exact equality and dominance even when scaling rounds nearby values.
        self._signs = signs
        self._origin = origin if normalize else 0.0
        self._scale = scale if normalize else 1.0
        self._raw = Indicators(a * signs, None if r is None else r * signs)
        self._scaled = Indicators(self._transform(a), self._transform(r)) if normalize else self._raw
        # Grid boundaries belong to the bin on their right in physical units.
        # Reflecting a maximized axis would reverse that convention at ties.
        self._grid = np.stack((lower, upper))
        self._radius = 0.1 if normalize else 100.0
        self._volume = Volume(self._scaled.pareto_front, self._scaled.reference_front)
        self._point = None
        if hv_point is not None:
            point = Root.vector(hv_point, size, "HV")
            self._point = self._transform(point)

    def _transform(self, values):
        if values is None:
            return None
        return self._signs * ((values - self._origin) / self._scale)

    @property
    def available_metrics(self) -> tuple[str, ...]:
        """Default scalar indicators for the supplied inputs, excluding opt-in metrics."""
        names = self._single
        paired = self._raw.reference_front is not None
        if paired:
            names += self._paired
        if self._point is not None:
            names += ("HV", "HAR") if paired else ("HV",)
        return names

    def get_metric_by_name(self, metric_name: str, paras: dict | None = None):
        """Return one scalar given an abbreviation or a full method name."""
        if paras is not None and not isinstance(paras, Mapping):
            raise ValueError("Metric options must be a mapping")
        for code in self._single + self._paired + self._opt_in + ("HV", "HAR"):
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
        names = [list_metric_names] if isinstance(list_metric_names, str) else list(list_metric_names)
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

    def evaluate_prefixes(self, metrics=("GD_MEAN", "IGD_MEAN", "EPS")):
        """Evaluate successive prefixes in input order on the same fixed scale.

        Accepts GD, IGD, GD_MEAN, IGD_MEAN, EPS and HV. Entry i includes rows
        through index i. Exact HV is recomputed for each prefix.
        """
        return _prefixes(self._scaled.pareto_front, self._scaled.reference_front, self._point, metrics)

    def best_index(self, weights):
        """First row minimizing a nonnegative weighted sum in the configured space."""
        weights = Root.vector(weights, len(self._signs), "weight")
        if np.any(weights < 0) or not weights.any():
            raise ValueError("Provide nonnegative weights with at least one positive entry")
        return int(np.argmin(self._scaled.pareto_front @ weights))

    def preference_loss(self, weights):
        """KL divergence from equal shares of each row's weighted losses.

        Use nonnegative losses or enable normalization. Lower values mean
        better balance. A row of all zeros has zero loss by convention.
        """
        weights = Root.vector(weights, len(self._signs), "weight")
        losses = self._scaled.pareto_front
        if (weights <= 0).any() or (losses < 0).any():
            raise ValueError("Use positive weights and nonnegative losses. Try normalize=True")
        weighted = losses * weights
        totals = weighted.sum(axis=1, keepdims=True)
        shares = weighted / np.where(totals > 0, totals, 1)
        return (shares * np.log(np.where(shares > 0, shares * len(weights), 1))).sum(axis=1)

    def evaluate_region(self, target, delta=0.2, weights=None):
        """Evaluate R-IGD and optionally R-HV near one aspiration point.

        Supply the target in original units and the box width delta in the
        configured evaluation space. Positive weights define the reference ray.
        R-HV uses the evaluator's explicit HV point after translation.
        """
        a, r = self._scaled.get_pareto_front_reference_front(metric="R-IGD")
        target = self._transform(Root.vector(target, a.shape[1], "target"))
        ray = np.ones(a.shape[1]) if weights is None else Root.vector(weights, a.shape[1], "weight")
        if (ray <= 0).any() or not np.isfinite(delta) or delta <= 0:
            raise ValueError("Use a positive region width and positive weights")

        def trim(points):
            scores = ((points - target) / ray).max(axis=1)
            pivot = scores.argmin()
            keep = np.abs(points - points[pivot]).max(axis=1) < delta / 2
            shift = target + scores[pivot] * ray - points[pivot]
            return points[keep], shift

        # Translate the observed pivot onto the preference ray, retaining
        # the reference region at its actual position.
        region, shift = trim(a)
        reference, _ = trim(r)
        translated = region + shift
        scores = {"R-IGD": float(Indicators(translated, reference).IGD_MEAN())}
        if self._point is not None:
            scores["R-HV"] = Volume(translated).HV(hv_point=self._point)
        return scores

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
        return self._raw.NDC(self._raw.pareto_front * self._signs, bins=bins, bounds=self._grid)

    def spacing(self, ddof=1):
        """Nearest Manhattan distance deviation. Set ddof=0 for population spacing."""
        return float(self._scaled.S(ddof=ddof))

    def spacing_to_extent(self):
        """Variance of nearest Euclidean distances divided by total extent."""
        return float(self._scaled.STE())

    def uniformity(self):
        """Minimum separation between two rows, or zero for a singleton."""
        return float(self._scaled.UNIFORMITY())

    def average_distance(self):
        """Mean Euclidean distance across all distinct row pairs."""
        return float(self._scaled.AD())

    def average_nearest_distance(self, k=1):
        """Mean distance to up to k nearest neighbours per row."""
        return float(self._scaled.AND(k=k))

    def crowding_distance(self):
        """Projected crowding distance per row, retaining the original order."""
        return self._scaled.crowding_distance()

    def average_crowding_distance(self):
        """Mean projected crowding distance."""
        return float(self._scaled.ACD())

    def objective_conflict(self, a, b, method="rank", normalized=True):
        """Compare columns a and b by rank, direct or maxmin disagreement."""
        obj = self._raw if method == "rank" else self._scaled
        return obj.objective_conflict(a, b, method, normalized)

    def pareto_ranks(self, normalize=False):
        """Return the non-dominated layer of each row. The first layer is zero."""
        return self._raw.pareto_ranks(normalize=normalize)

    def rank_distance(self):
        """Largest difference between empirical CDFs of jointly assigned Pareto ranks."""
        return float(self._raw.RANK_KS())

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

    def mean_generational_distance(self):
        """Arithmetic mean of nearest distances to the reference."""
        return float(self._scaled.GD_MEAN())

    def mean_inverted_generational_distance(self):
        """Arithmetic mean of nearest distances from the reference."""
        return float(self._scaled.IGD_MEAN())

    def std_gd(self):
        """Population standard deviation of nearest distances to the reference."""
        return float(self._scaled.STD_GD())

    def std_igd(self):
        """Population standard deviation of nearest distances from the reference."""
        return float(self._scaled.STD_IGD())

    def std_igd_plus(self):
        """Population standard deviation of one-sided distances from the reference."""
        return float(self._scaled.STD_IGD_PLUS())

    def hausdorff_distance(self):
        """Largest nearest distance across both directions."""
        return float(self._scaled.HD())

    def averaged_hausdorff_distance(self, p=1):
        """Larger of the two directional power means, with exponent p >= 1."""
        return float(self._scaled.AHD(p=p))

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

    def multiplicative_epsilon(self):
        """Worst best ratio on positive original values, reversing maximized ratios."""
        return float(self._raw.EPS_MULT(signs=self._signs))

    def set_coverage(self, strict=False):
        """Fraction of reference rows dominated by the front. By default ties count."""
        return self._raw.C(strict=strict)

    def coverage_ratio(self, strict=False):
        """Coverage divided by reverse coverage. Reverse coverage must be nonzero."""
        return self._raw.CR(strict=strict)

    def hyper_volume(self):
        """Exact dominated volume in the configured units."""
        return self._volume.HV(hv_point=self._point)

    def hyper_area_ratio(self):
        """Ratio of obtained to reference hypervolume using one common point."""
        return self._volume.HAR(hv_point=self._point)

    def approximate_hypervolume(self, samples=10000, seed=0):
        """Seeded Monte Carlo estimate of dominated volume."""
        return self._volume.HV_MC(hv_point=self._point, samples=samples, seed=seed)

    def hypervolume_contributions(self):
        """Exact exclusive hypervolume of each row, in input order."""
        return self._volume.hypervolume_contributions(hv_point=self._point)

    RNI = ratio_of_non_dominated_individuals
    PDI = pareto_dominance_indicator
    ONVG = overall_non_dominated_vector_generation
    UD = uniform_distribution
    NDC = number_of_distinct_choices
    S = spacing
    STE = spacing_to_extent
    UNIFORMITY = uniformity
    AD = average_distance
    AND = average_nearest_distance
    ACD = average_crowding_distance
    RANK_KS = rank_distance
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
    HV = hyper_volume
    HAR = hyper_area_ratio
    HV_MC = approximate_hypervolume
