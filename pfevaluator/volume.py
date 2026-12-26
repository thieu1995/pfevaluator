"""Hypervolume metrics with a shared reference point for minimisation."""

import numpy as np

from pfevaluator.root import Root


def _hypervolume(points, ref):
    if np.any(points > ref):
        raise ValueError("The HV point must be at least as large as every objective value")
    # Boundary points enclose zero volume and may be rejected by PyGMO.
    interior = points[np.all(points < ref, axis=1)]
    if not len(interior):
        return 0.0
    if points.shape[1] == 1:
        return float(ref[0] - interior.min())
    try:
        from moocore import hypervolume
    except ImportError:
        from pygmo import hypervolume
        return hypervolume(interior).compute(ref)
    return hypervolume(interior, ref=ref)


class Metric(Root):
    hv_slide = 100

    def _point(self, dimensions, hv_point=None, all_fronts=None, hv_slide=None):
        if hv_point is None:
            if all_fronts is None:
                raise ValueError("Provide hv_point or all_fronts to compute hypervolume")
            hv_point = self.find_reference_point(all_fronts)
            if hv_slide is None:
                hv_slide = self.hv_slide
        point = np.asarray(hv_point, dtype=float)
        if hv_slide is not None:
            point = point + hv_slide
        if point.shape != (dimensions,) or not np.isfinite(point).all():
            raise ValueError("Expected one finite HV coordinate per objective")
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

    HV = hyper_volume
    HAR = hyper_area_ratio
