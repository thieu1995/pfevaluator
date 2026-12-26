"""Compare four algorithms over ten trials each. Run with python -m examples.full."""

import csv
from pathlib import Path

import numpy as np

import pfevaluator as pf


HERE = Path(__file__).resolve().parent
MODELS = ["NSGA-II", "NSGA-III", "MO-ALO", "MO-SSA"]


def load_trials():
    # Select columns by name so an ID column never becomes an objective.
    # All three objectives in this dataset are minimized.
    for model in MODELS:
        for trial in range(10):
            path = HERE / "support_data" / model / str(trial) / "100_50_100-results.csv"
            data = np.genfromtxt(path, delimiter=",", names=True)
            points = np.column_stack([data[name] for name in ("Power", "Latency", "Cost")])
            yield model, trial, points


def evaluate(trials):
    # Derive the reference and NDC grid once for all 40 trials.
    pooled = np.vstack([points for _, _, points in trials])
    reference = pf.find_reference_front(pooled)
    bounds = pooled.min(axis=0), pooled.max(axis=0)
    # Use one common point, 10% beyond the observed ranges, for every trial.
    hv_point = bounds[1] + 0.1 * np.ptp(pooled, axis=0)
    for model, trial, population in trials:
        # RNI measures the original population. Computing it after filtering
        # would always give 1. Use distinct Pareto vectors for the other metrics.
        rni = pf.ParetoEvaluator(population).RNI()
        obtained = pf.find_reference_front(population)
        evaluator = pf.ParetoEvaluator(obtained, reference, bounds=bounds, hv_point=hv_point)
        row = {"Model": model, "Trial": trial, "RNI": rni}

        # Keep raw units here to reproduce historical comparisons. To report
        # normalized distances, set normalize=True for every trial above.
        row.update(evaluator.evaluate([
            "PDI", "UD", "NDC", "ONVG", "S", "STE", "ER", "OTNVG", "ONVGR",
            "MS", "GD", "IGD", "MPFE", "GD+", "IGD+", "EPS", "C", "HV", "HAR",
        ]))
        yield row


def main():
    rows = list(evaluate(list(load_trials())))
    path = HERE / "results" / "full_trials.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
