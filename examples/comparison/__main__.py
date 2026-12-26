"""Run python -m examples.comparison. Add --check for optional numerical comparisons."""

import argparse

import numpy as np

from pfevaluator import ParetoEvaluator, find_reference_front

from . import POINT, REFERENCE, A, B


def compare(evaluator):
    # Only the optional comparison needs these imports.
    import pymoo
    from pymoo.indicators.epsilon import Epsilon, EpsilonMultiplicative
    from pymoo.indicators.gd import GD
    from pymoo.indicators.gd_plus import GDPlus
    from pymoo.indicators.hv import HV
    from pymoo.indicators.igd import IGD
    from pymoo.indicators.igd_plus import IGDPlus
    from pymoo.indicators.rmetric import RMetric
    from pymoo.indicators.spacing import SpacingIndicator

    print(f"\nChecking A against pymoo {pymoo.__version__}")
    indicators = {
        "GD_MEAN": GD(REFERENCE),
        "IGD_MEAN": IGD(REFERENCE),
        "GD+": GDPlus(REFERENCE),
        "IGD+": IGDPlus(REFERENCE),
        "EPS": Epsilon(REFERENCE),
        "EPS_MULT": EpsilonMultiplicative(REFERENCE),
        "HV": HV(ref_point=POINT),
        # Population spacing divides by n. The default S divides by n - 1.
        "S": SpacingIndicator(REFERENCE),
    }
    for name, indicator in indicators.items():
        ours = evaluator.get_metric_by_name(name, {"ddof": 0} if name == "S" else {})
        theirs = indicator(A)
        np.testing.assert_allclose(ours, theirs, rtol=1e-10, atol=1e-12)
        print(f"{name:10} {ours:.9f}  {theirs:.9f}")

    # This separate region experiment uses a local HV corner two units
    # beyond the target, matching the reference-ray convention.
    target = np.array([5.0, 5.0])
    local = ParetoEvaluator(A, REFERENCE, hv_point=target + 2)
    region = local.evaluate_region(target, delta=0.2)
    pair = RMetric(None, target[None, :], delta=0.2, pf=REFERENCE).do(A)
    for name, other in zip(("R-IGD", "R-HV"), pair, strict=True):
        np.testing.assert_allclose(region[name], other)
        print(f"{name:10} {region[name]:.9f}  {other:.9f}")


def randomized_checks():
    """Supplement the hand-worked case with independent numerical checks."""
    import moocore

    rng = np.random.default_rng(312)
    for dimensions in (2, 3, 5, 8):
        for _ in range(50):
            a = rng.integers(-4, 5, size=(25, dimensions)).astype(float)
            r = rng.integers(-4, 5, size=(11, dimensions)).astype(float)
            ev = ParetoEvaluator(a, r)
            np.testing.assert_array_equal(find_reference_front(a), moocore.filter_dominated(a))
            np.testing.assert_allclose(ev.RNI(), moocore.is_nondominated(a, keep_weakly=True).mean())
            np.testing.assert_allclose(ev.EPS(), moocore.epsilon_additive(a, ref=r))
            np.testing.assert_allclose(ev.IGD_PLUS(), moocore.igd_plus(a, ref=r))
    for dimensions in range(2, 8):
        ref = np.ones(dimensions)
        for _ in range(10):
            points = rng.uniform(-1, 1, size=(8, dimensions))
            hv = ParetoEvaluator(points, hv_point=ref).HV()
            np.testing.assert_allclose(hv, moocore.hypervolume(points, ref=ref), atol=1e-10)
    print(f"moocore {moocore.__version__}: 200 front comparisons and 60 volumes agree")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run the optional comparison")
    args = parser.parse_args()
    for label, front in (("A", A), ("B", B)):
        # Evaluate both codecs against the same pooled front and worst corner.
        ev = ParetoEvaluator(front, REFERENCE, hv_point=POINT)
        print(label, ev.evaluate(["HV", "HAR", "IGD+", "EPS", "PDI"]))

    # Look at the full curve when the budget limits the number of settings tested.
    ev = ParetoEvaluator(A, REFERENCE, hv_point=POINT)
    print("A, successive prefixes:", ev.evaluate_prefixes())
    print("Default distance conventions:", ev.evaluate(["GD", "IGD", "S"]))
    print("Pooled Pareto ranks:", ParetoEvaluator(np.vstack((A, B))).pareto_ranks())
    if args.check:
        compare(ev)
        randomized_checks()


if __name__ == "__main__":
    main()
