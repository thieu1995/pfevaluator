"""Optional checks against reviewed source snapshots. See the example guide."""

import argparse
import subprocess
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

from pfevaluator import ParetoEvaluator

from . import POINT, REFERENCE, A, B


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapter", type=Path, help="Local executable built from native.cpp")
    parser.add_argument("sorter", type=Path, help="ParetoBench non_dominated_sort.py")
    parser.add_argument("enumerator", type=Path, help="ParetoFrontEnumerationAlgorithm pareto_enumerator.py")
    args = parser.parse_args()

    # Supply the exact same input and reference arrays to the C++ and C routines.
    data = np.r_[len(A), len(REFERENCE), A.ravel(), REFERENCE.ravel()]
    text = " ".join(f"{value:g}" for value in data)
    output = subprocess.run([str(args.adapter.resolve())], input=text, capture_output=True,
                            text=True, check=True).stdout.splitlines()
    cpp, c, *prefixes = [np.fromstring(line, sep=" ") for line in output]
    ev = ParetoEvaluator(A, REFERENCE, hv_point=POINT)
    keys = ["GD_MEAN", "IGD_MEAN", "AHD", "HV", "UNIFORMITY", "AD", "AND", "ACD"]
    expected = [ev.get_metric_by_name(name) for name in keys] + [ev.C(strict=True)]
    expected += [ev.objective_conflict(0, 1, method, normalized=False)
                 for method in ("direct", "maxmin", "rank")]
    expected += [ev.IGD_PLUS(), ev.STD_GD() / np.sqrt(len(A))]
    np.testing.assert_allclose(cpp, expected)
    print("Pareto (C++):", cpp)
    np.testing.assert_allclose(c, [ev.GD_MEAN(), ev.IGD_MEAN(), ev.EPS()])
    np.testing.assert_allclose(prefixes, list(ev.evaluate_prefixes().values()))
    print("multi-obj-opt-python-util (C):", c, "and all prefixes agree")

    # The sorting routine attaches zero-based ranks to candidates in-place.
    pooled = np.vstack((A, B))
    candidates = [SimpleNamespace(fitness=tuple(row)) for row in pooled]
    run_path(str(args.sorter))["non_dominated_sort"](candidates)
    ranks = [item.non_dominated_rank for item in candidates]
    np.testing.assert_array_equal(ranks, ParetoEvaluator(pooled).pareto_ranks())
    print("ParetoBench:", ranks)

    # Check only the front filter on these sampled points, not oracle enumeration.
    clean = run_path(str(args.enumerator))["cleanParetoSet"]
    result = sorted(clean(list(map(tuple, pooled))))
    np.testing.assert_array_equal(result, REFERENCE)
    print("ParetoFrontEnumerationAlgorithm:", len(result), "reference vectors")


if __name__ == "__main__":
    main()
