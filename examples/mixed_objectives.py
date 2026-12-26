"""Compare two runs on common scales. Run python -m examples.mixed_objectives."""

import numpy as np

from pfevaluator import ParetoEvaluator, find_reference_front


def main():
    # Each row holds latency in milliseconds (lower is better) and accuracy
    # in percent (higher is better). Leave the accuracy column positive.
    directions = ["min", "max"]
    runs = {"A": [[10, 70], [20, 90], [30, 60]], "B": [[10, 80], [20, 90]]}

    # Use all runs to approximate the unknown true front. The reference stays
    # in the original units. Here it contains [20, 90] and [10, 80].
    pooled = np.vstack(list(runs.values()))
    reference = find_reference_front(pooled, directions=directions)

    # Freeze these limits across both runs. Fitting each run independently
    # would give a different meaning to one unit of normalized distance.
    bounds = (pooled.min(axis=0), pooled.max(axis=0))
    for label, population in runs.items():
        obtained = find_reference_front(population, directions=directions)
        evaluator = ParetoEvaluator(
            obtained, reference, directions=directions, normalize=True,
            bounds=bounds, hv_point=[40, 50],  # slower AND less accurate
        )
        scores = evaluator.evaluate(["PDI", "IGD+", "HV", "HAR"])
        print(label, {name: round(float(value), 4) for name, value in scores.items()})
        # B recovers the complete reference, so IGD+ is 0 and HAR is 1.


if __name__ == "__main__":
    main()
