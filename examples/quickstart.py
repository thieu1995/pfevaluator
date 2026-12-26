"""Start here. Run python -m examples.quickstart from the repository root."""

from pfevaluator import ParetoEvaluator, find_reference_front


def main():
    # Both cost and latency should decrease. Each row represents one solution.
    population = [[1, 4], [2, 2], [4, 1], [4, 4]]
    reference = [[1, 3], [2, 2], [3, 1]]

    # Measure individuals BEFORE filtering. The last solution is dominated.
    print("Non-dominated fraction:", ParetoEvaluator(population).RNI())  # 0.75
    obtained = find_reference_front(population)
    evaluator = ParetoEvaluator(obtained, reference)

    # These three calls return the same scalar. Lower GD means a closer front.
    print("GD:", evaluator.GD())
    print("Long name:", evaluator.generational_distance())
    print("Lookup:", evaluator.get_metric_by_name("GD"))

    # Select metrics by name. One of three vectors matches the reference exactly.
    print("Reference matches:", evaluator.evaluate(["OTNVG", "ER"]))
    print("Distances:", evaluator.get_metrics_by_list_names(["GD", "IGD", "IGD+"]))

    # Each metric can use different options. A radius is in objective units.
    options = {"NDC": {"bins": 5}, "UD": {"radius": 2.5}}
    print("Distribution:", evaluator.get_metrics_by_dict(options))

    # Only metrics with the required inputs are selected automatically.
    print("Available without an HV point:", evaluator.available_metrics)


if __name__ == "__main__":
    main()
