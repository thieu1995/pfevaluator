"""Common validation and Pareto dominance for minimisation problems."""

import numpy as np


def _real_array(values, dtype="float64"):
    """Validate before casting, including complex scalars nested in Python lists."""
    # Object conversion for sequences also lets us reject ragged input without
    # triggering NumPy 1.23's implicit ragged array warning.
    raw = np.asarray(values, dtype=object if isinstance(values, (list, tuple)) else None)
    if np.iscomplexobj(raw) or (
        raw.dtype.kind == "O" and any(isinstance(v, (complex, np.complexfloating)) for v in raw.flat)
    ):
        raise ValueError("Expected real objective values")
    return raw.astype(dtype, copy=False)


class Root:
    """Store optional default fronts. Explicit method arguments take precedence."""

    def __init__(self, pareto_front=None, reference_front=None, *, pareto_fronts=None, reference_fronts=None):
        # Older pfront and tpfront constructors used plural keyword arguments.
        if pareto_front is None:
            pareto_front = pareto_fronts
        if reference_front is None:
            reference_front = reference_fronts
        self.pareto_front = self.check_convert_front(pareto_front)
        self.reference_front = self.check_convert_front(reference_front)

    @staticmethod
    def check_convert_front(front=None, converted_type="float64"):
        if front is None:
            return None
        try:
            values = _real_array(front, converted_type)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("Expected a rectangular matrix of objective values") from exc
        if values.ndim != 2 or not values.size or not np.isfinite(values).all():
            raise ValueError("Expected a non-empty, finite 2D front")
        return values

    @staticmethod
    def vector(values, size, name):
        """Validate a vector without silently discarding imaginary coordinates."""
        try:
            vector = _real_array(values)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{name} must be a real vector") from exc
        if vector.shape != (size,) or not np.isfinite(vector).all():
            raise ValueError(f"Expected one finite {name} coordinate per objective")
        return vector

    def _front(self, front=None):
        values = self.pareto_front if front is None else self.check_convert_front(front)
        if values is None:
            raise ValueError("An obtained front is required")
        return values

    def get_pareto_front_reference_front(self, pareto_front=None, reference_front=None, metric=None):
        obtained = self._front(pareto_front)
        reference = self.reference_front if reference_front is None else self.check_convert_front(reference_front)
        if reference is None:
            raise ValueError(f"{metric or 'This metric'} requires a reference front")
        if obtained.shape[1] != reference.shape[1]:
            raise ValueError("Fronts must have the same number of objectives")
        return obtained, reference

    @staticmethod
    def dominates(fit_a, fit_b):
        a, b = np.asarray(fit_a), np.asarray(fit_b)
        return np.all(a <= b) and np.any(a < b)

    def find_dominates_list(self, fit_matrix=None):
        """Mark strictly dominated rows. Equal individuals do not dominate each other."""
        points = self._front(fit_matrix)
        dominated = np.zeros(len(points), dtype=bool)
        for i, point in enumerate(points):
            if not dominated[i]:
                dominated |= np.all(point <= points, axis=1) & np.any(point < points, axis=1)
        return dominated

    def find_reference_front(self, solutions=None):
        """Keep one copy of each non-dominated vector in first occurrence order."""
        points = self._front(solutions)
        front = points[~self.find_dominates_list(points)]
        _, indices = np.unique(front, axis=0, return_index=True)
        return front[np.sort(indices)]

    def find_reference_point(self, solutions=None):
        return self._front(solutions).max(axis=0)

    def _metric_methods(self, names):
        """Map public abbreviations and long names to the same bound methods."""
        if isinstance(names, str):
            names = [names]
        methods = {}
        for alias in dir(type(self)):
            if alias.isupper():
                method = getattr(self, alias)
                if callable(method):
                    methods[alias] = methods[method.__name__] = method
        for alias, name in (("GD+", "GD_PLUS"), ("IGD+", "IGD_PLUS"), ("STD_IGD+", "STD_IGD_PLUS"), ("IDG", "IGD")):
            if name in methods:
                methods[alias] = methods[name]
        for name in names:
            if name not in methods:
                raise ValueError(f"Unknown metric {name!r} for {type(self).__module__}")
            yield name, methods[name]

    def _evaluate(self, metrics, options=None, **common):
        results = {}
        for name, method in self._metric_methods(metrics):
            params = options.get(method.__name__, {}) if options else {}
            results[name] = method(**common, **params)
        return results

    def get_metrics_by_name(self, *func_names):
        return self.get_metrics_by_list(func_names)

    def get_metrics_by_list(self, func_name_list=None, func_para_list=None):
        if func_para_list is None:
            func_para_list = [{} for _ in func_name_list]
        if len(func_name_list) != len(func_para_list):
            raise ValueError("Different numbers of metrics and parameter dictionaries")
        methods = self._metric_methods(func_name_list)
        return [method(**kwargs) for (_, method), kwargs in zip(methods, func_para_list)]
