"""Check an exact 2D hypervolume by hand. Run python -m examples.hypervolume."""

from pfevaluator import ParetoEvaluator


def main():
    # Minimize both objectives. Choose a single point worse than every solution.
    obtained = [[1, 2], [2, 1]]
    reference = [[1, 1]]
    point = [3, 3]

    # HV needs only the observed front and the common worst point.
    # Each rectangle has area 2 and their overlap has area 1.
    evaluator = ParetoEvaluator(obtained, hv_point=point)
    print("HV:", evaluator.HV())  # 2 + 2 - 1 = 3

    # HAR additionally needs the reference front. Its rectangle has area 4.
    comparison = ParetoEvaluator(obtained, reference, hv_point=point)
    print("HAR:", comparison.HAR())  # 3 / 4 = 0.75


if __name__ == "__main__":
    main()
