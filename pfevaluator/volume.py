"""Hypervolume metrics with a shared reference point for minimisation."""

import numpy as np

from pfevaluator.root import Root


def _hypervolume(points, ref):
    if np.any(points > ref):
        raise ValueError("The HV point must be at least as large as every objective value")
    # A box touching the reference point along any axis has zero volume.
    interior = points[np.all(points < ref, axis=1)]
    return float(_sweep(interior, ref)) if len(interior) else 0.0


def _sweep(points, ref):
    """Exact union of axis-aligned boxes with a common upper corner."""
    if len(points) == 1:
        return np.prod(ref - points[0])
    if len(ref) == 1:
        return ref[0] - points.min()
    if len(ref) == 2:
        # Sweep from left to right. The lowest y seen so far determines
        # the height of each strip, including ties and dominated points.
        ordered = points[points[:, 0].argsort()]
        widths = np.diff(ordered[:, 0], append=ref[0])
        heights = ref[1] - np.minimum.accumulate(ordered[:, 1])
        return widths @ heights

    # Drop redundant boxes before recursing on high-dimensional projections.
    if len(ref) > 3:
        points = Root().find_reference_front(points)
    ordered = points[points[:, -1].argsort()]
    volume = 0.0
    for end, width in enumerate(np.diff(ordered[:, -1], append=ref[-1]), 1):
        if width > 0:
            # The active boxes have a constant cross-section up to the next event.
            volume += width * _sweep(ordered[:end, :-1], ref[:-1])
    return volume


class Metric(Root):
    hv_slide = 100

    def _point(self, dimensions, hv_point=None, all_fronts=None, hv_slide=None):
        if hv_point is None:
            if all_fronts is None:
                raise ValueError("Provide hv_point or all_fronts to compute hypervolume")
            hv_point = self.find_reference_point(all_fronts)
            if hv_slide is None:
                hv_slide = self.hv_slide
        point = self.vector(hv_point, dimensions, "HV")
        if hv_slide is not None:
            point = self.vector(point + hv_slide, dimensions, "HV")
        return point

    def hyper_volume(self, pareto_front=None, reference_front=None, hv_point=None, **kwargs):
        """Volume dominated by the obtained front and bounded by hv_point."""
        a = self._front(pareto_front)
        return _hypervolume(a, self._point(a.shape[1], hv_point, **kwargs))

    def hyper_area_ratio(self, pareto_front=None, reference_front=None, hv_point=None, **kwargs):
        """HV(A) / HV(R), evaluated with exactly the same reference point."""
        a, r = self.get_pareto_front_reference_front(pareto_front, reference_front, "HAR")
        point = self._point(a.shape[1], hv_point, **kwargs)
        denominator = _hypervolume(r, point)
        if denominator == 0:
            raise ValueError("HAR is undefined for a reference front with zero hypervolume")
        return _hypervolume(a, point) / denominator

    def hypervolume_contributions(self, pareto_front=None, hv_point=None):
        """Exclusive volume lost when removing each row, in input order."""
        a = self._front(pareto_front)
        ref = self._point(a.shape[1], hv_point)
        total = _hypervolume(a, ref)
        return np.array([max(0.0, total - _hypervolume(np.delete(a, i, axis=0), ref))
                         for i in range(len(a))])

    def approximate_hypervolume(self, pareto_front=None, reference_front=None, hv_point=None,
                                samples=10000, seed=0, **kwargs):
        """Estimate dominated volume by uniform Monte Carlo sampling in batches."""
        if isinstance(samples, bool) or not isinstance(samples, (int, np.integer)) or samples < 1:
            raise ValueError("samples must be a positive integer")
        a = self._front(pareto_front)
        ref = self._point(a.shape[1], hv_point, **kwargs)
        if np.any(a > ref):
            raise ValueError("HV point must be at least as large as every objective value")
        lower = a.min(axis=0)
        rng = np.random.default_rng(seed)
        hits = 0
        for start in range(0, samples, 4096):
            size = min(4096, samples - start)
            batch = rng.uniform(lower, ref, size=(size, a.shape[1]))
            dominated = np.zeros(size, dtype=bool)
            for point in a:
                dominated |= np.all(point <= batch, axis=1)
            hits += np.count_nonzero(dominated)
        return float(np.prod(ref - lower) * (hits / samples))

    HV = hyper_volume
    HAR = hyper_area_ratio
    HV_MC = approximate_hypervolume
