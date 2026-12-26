"""Run with python -m benchmarks from the repository root."""

import argparse
import json
import platform
from pathlib import Path
from statistics import median
from timeit import Timer

import numpy as np

from pfevaluator import ParetoEvaluator, __version__, find_reference_front


def workloads(seed):
    rng = np.random.default_rng(seed)
    # A general population has dominated rows. Dirichlet draws, in contrast,
    # lie on the unit simplex and model mutually non-dominated trade-offs.
    population = rng.random((1000, 3))
    yield "Reference extraction", population, lambda: find_reference_front(population)

    a = rng.dirichlet(np.ones(3), size=200)
    r = rng.dirichlet(np.ones(3), size=500)
    evaluator = ParetoEvaluator(a, r)
    yield "GD (500 reference rows)", a, evaluator.GD
    yield "IGD+ (500 reference rows)", a, evaluator.IGD_PLUS
    yield "Spacing", a, evaluator.S

    # Use smaller fronts as dimension increases to keep exact HV practical in CI.
    for size, dimensions in [(1000, 2), (100, 3), (50, 4), (20, 5), (12, 6)]:
        points = rng.dirichlet(np.ones(dimensions), size=size)
        yield "HV", points, ParetoEvaluator(points, hv_point=np.ones(dimensions)).HV


def measure(operation, repeats):
    # Warm up and verify the result before timing. Batch short calls to
    # reduce the influence of timer resolution, then report per-call times.
    if not np.isfinite(operation()).all():
        raise ValueError("Non-finite benchmark result")
    timer = Timer(operation)
    loops = 1
    while timer.timeit(number=loops) < 0.02:
        loops *= 2
    samples = [seconds * 1000 / loops for seconds in timer.repeat(repeat=repeats, number=loops)]
    return {"loops": loops, "samples_ms": samples, "median_ms": median(samples), "min_ms": min(samples)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--json", type=Path, help="Save environment and unrounded timing samples")
    args = parser.parse_args()
    if args.repeats < 1 or args.seed < 0:
        parser.error("repeats must be positive and seed must be non-negative")

    results = []
    report = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pfevaluator": __version__,
        "platform": platform.platform(),
        "seed": args.seed,
        "repeats": args.repeats,
        "results": results,
    }
    print(f"Python {report['python']}, NumPy {np.__version__}, seed {args.seed}, {args.repeats} samples\n")
    print("| Operation | Rows | Objectives | Median (ms) | Minimum (ms) |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name, points, operation in workloads(args.seed):
        rows, dimensions = points.shape
        timing = measure(operation, args.repeats)
        results.append({"operation": name, "rows": rows, "objectives": dimensions, **timing})
        print(f"| {name} | {rows} | {dimensions} | {timing['median_ms']:.4f} | {timing['min_ms']:.4f} |")
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
