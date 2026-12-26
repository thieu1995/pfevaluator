"""Compare four algorithms over ten trials each. Run with python -m examples.full."""

import csv
from pathlib import Path

import numpy as np

import pfevaluator as pf


HERE = Path(__file__).resolve().parent
MODELS = ["NSGA-II", "NSGA-III", "MO-ALO", "MO-SSA"]


def load_trials():
    for model in MODELS:
        for trial in range(10):
            path = HERE / "support_data" / model / str(trial) / "100_50_100-results.csv"
            data = np.genfromtxt(path, delimiter=",", names=True)
            points = np.column_stack([data[name] for name in ("Power", "Latency", "Cost")])
            yield model, trial, points


def evaluate(trials):
    pooled = np.vstack([points for _, _, points in trials])
    reference = pf.find_reference_front(pooled)
    bounds = pooled.min(axis=0), pooled.max(axis=0)
    # Use one common point, 10% beyond the observed ranges, for every trial.
    hv_point = bounds[1] + 0.1 * np.ptp(pooled, axis=0)
    for model, trial, population in trials:
        obtained = pf.find_reference_front(population)
        row = {"Model": model, "Trial": trial}
        row.update(pf.metric_front(population, ["RNI", "PDI"], reference))
        row.update(pf.metric_pfront(obtained, ["UD", "NDC", "ONVG", "S", "STE"], bounds=bounds))
        row.update(pf.metric_tpfront(obtained, reference, [
            "ER", "OTNVG", "ONVGR", "MS", "GD", "IGD", "MPFE", "GD+", "IGD+", "EPS", "C"
        ]))
        row.update(pf.metric_volume(obtained, reference, ["HV", "HAR"], hv_point))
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
