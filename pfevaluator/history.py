"""Compare the evolution of front quality using recorded solutions or snapshots."""

import numpy as np

from .root import _real_array
from .volume import _hypervolume


def _prefixes(a, r, point, metrics):
    if isinstance(metrics, str):
        metrics = [metrics]
    names = dict.fromkeys(metrics)
    supported = {"GD", "GD_MEAN", "IGD", "IGD_MEAN", "EPS", "HV"}
    if not names or names.keys() - supported:
        raise ValueError(f"Choose one or more prefix metrics from {sorted(supported)}")
    if "HV" in names and point is None:
        raise ValueError("HV requires an HV point")
    # A growing front can only improve the best match for each reference row.
    # Retain those minima, avoiding a distance matrix for every prefix.
    if names.keys() - {"HV"}:
        if r is None:
            raise ValueError("Distance and epsilon histories require a reference front")
        for name in names.keys() & {"IGD", "IGD_MEAN", "EPS"}:
            names[name] = np.empty(len(a))
        use_distances = names.keys() - {"EPS", "HV"}
        best = np.full(len(r), np.inf)
        shifts = np.full(len(r), np.inf)
        nearest = np.empty(len(a))
        for i, row in enumerate(a):
            delta = row - r
            if use_distances:
                distances = np.linalg.norm(delta, axis=1)
                nearest[i] = distances.min()
                np.minimum(best, distances, out=best)
                if "IGD" in names:
                    names["IGD"][i] = np.linalg.norm(best) / len(r)
                if "IGD_MEAN" in names:
                    names["IGD_MEAN"][i] = best.mean()
            if "EPS" in names:
                np.minimum(shifts, delta.max(axis=1), out=shifts)
                names["EPS"][i] = shifts.max()
        if "GD" in names:
            names["GD"] = np.sqrt(np.cumsum(nearest**2)) / np.arange(1, len(a) + 1)
        if "GD_MEAN" in names:
            names["GD_MEAN"] = np.cumsum(nearest) / np.arange(1, len(a) + 1)
    if "HV" in names:
        names["HV"] = np.array([_hypervolume(a[:i], point) for i in range(1, len(a) + 1)])
    return names


def mean_igd_over_time(fronts, references, *, directions="min", bounds=None):
    """Mean of the arithmetic IGDs for paired snapshots, optionally using fixed bounds."""
    from .evaluator import ParetoEvaluator

    scores = []
    for a, r in zip(fronts, references, strict=True):
        ev = ParetoEvaluator(a, r, directions=directions, normalize=bounds is not None, bounds=bounds)
        scores.append(ev.IGD_MEAN())
    if not scores:
        raise ValueError("Expected at least one pair of snapshots")
    return float(np.mean(scores))


def _series(values, name):
    values = _real_array(values)
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        raise ValueError(f"{name} must be a non-empty finite vector")
    return values


def attainment_curve(values, *, direction="min"):
    """Best indicator reached at or before each evaluation."""
    scores = _series(values, "values")
    if direction not in ("min", "max"):
        raise ValueError("direction must be 'min' or 'max'")
    return (np.minimum if direction == "min" else np.maximum).accumulate(scores)


def first_hitting_time(evaluations, values, target, *, direction="min"):
    """Return evaluation budget at the first hit, or infinity if never attained."""
    counts = _series(evaluations, "evaluations")
    curve = attainment_curve(values, direction=direction)
    if len(counts) != len(curve) or (counts < 0).any() or (np.diff(counts) < 0).any():
        raise ValueError("Use one nonnegative, nondecreasing evaluation count per observation")
    if not np.isfinite(target):
        raise ValueError("Expected a finite target")
    hits = np.flatnonzero(curve <= target if direction == "min" else curve >= target)
    return float(counts[hits[0]]) if hits.size else float("inf")


def _times(runtimes):
    times = _real_array(runtimes)
    if times.ndim != 1 or not times.size or np.isnan(times).any() or (times < 0).any():
        raise ValueError("Use nonnegative hitting times and positive infinity for misses")
    return times


def expected_running_time(runtimes, budget):
    """Evaluations spent per success. Each unsuccessful run consumes its budget."""
    times = _times(runtimes)
    if not np.isfinite(budget) or budget < 0:
        raise ValueError("budget must be finite and nonnegative")
    successes = np.count_nonzero(times <= budget)
    return float(np.minimum(times, budget).sum() / successes) if successes else float("inf")


def ecdf(runtimes, budgets):
    """Fraction of hits by each evaluation budget. Misses remain in the denominator."""
    times = np.sort(_times(runtimes))
    limits = _series(budgets, "budgets")
    if (limits < 0).any():
        raise ValueError("budgets must be nonnegative")
    return np.searchsorted(times, limits, side="right") / len(times)


def data_profile(curves, targets, budgets, *, direction="min"):
    """Fraction of (run, target) pairs solved by each budget.

    Each run is a pair of aligned vectors (evaluation counts, indicator values).
    """
    goals = _series(targets, "targets")
    hits = [first_hitting_time(counts, scores, goal, direction=direction)
            for counts, scores in curves for goal in goals]
    return ecdf(hits, budgets)
