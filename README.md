# pfevaluator: A library for evaluating performance metrics of Pareto fronts in multiple/many objective optimization problems


[![CI](https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml/badge.svg?branch=dev%2F1.2.0)](https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/thieu1995/pfevaluator)](https://github.com/thieu1995/pfevaluator/releases)
[![Wheel](https://img.shields.io/pypi/wheel/pfevaluator.svg)](https://pypi.python.org/pypi/pfevaluator)
[![PyPI version](https://badge.fury.io/py/pfevaluator.svg)](https://badge.fury.io/py/pfevaluator)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/pfevaluator.svg)
![PyPI - Status](https://img.shields.io/pypi/status/pfevaluator.svg)
![PyPI - Downloads](https://img.shields.io/pypi/dm/pfevaluator.svg)
[![Downloads](https://static.pepy.tech/badge/pfevaluator)](https://pepy.tech/project/pfevaluator)
![GitHub Release Date](https://img.shields.io/github/release-date/thieu1995/pfevaluator.svg)
[![Documentation Status](https://readthedocs.org/projects/pfevaluator/badge/?version=latest)](https://pfevaluator.readthedocs.io/en/latest/?badge=latest)
[![Chat](https://img.shields.io/badge/Chat-on%20Telegram-blue)](https://t.me/+fRVCJGuGJg1mNDg1)
![GitHub contributors](https://img.shields.io/github/contributors/thieu1995/pfevaluator.svg)
[![GitTutorial](https://img.shields.io/badge/PR-Welcome-%23FF8300.svg?)](https://git-scm.com/book/en/v2/GitHub-Contributing-to-a-Project)
[![DOI](https://zenodo.org/badge/280617738.svg)](https://zenodo.org/badge/latestdoi/280617738)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/license/mit)


---
> "Knowledge is power, sharing it is the premise of progress in life. It seems like a burden to someone, but it is the only way to achieve immortality."
>  --- [Thieu Nguyen](https://www.researchgate.net/profile/Thieu_Nguyen6)
---

## Quick start

pfevaluator compares solutions from multi-objective optimisation runs. Each row is
an objective vector. Use `ParetoEvaluator` to specify which objectives
to minimize or maximize. All inputs, including the hypervolume point and bounds,
are in the original objective units.

Install the [published release](https://pypi.org/project/pfevaluator/) with
`pip install pfevaluator`. To use the metrics in this checkout, run
`python -m pip install -e .` from the repository root. Python 3.10+ and NumPy are required.
Hypervolume is computed exactly using NumPy. Install the optional `test` extra
to cross-check against moocore.

```python
from pfevaluator import ParetoEvaluator, find_reference_front

# Cost should decrease, quality should increase.
directions = ["min", "max"]
run_a = [[10, 70], [20, 90], [30, 60]]
run_b = [[10, 80], [20, 90]]
reference = find_reference_front(run_a + run_b, directions=directions)
obtained = find_reference_front(run_a, directions=directions)

evaluator = ParetoEvaluator(
    obtained, reference, directions=directions, normalize=True,
    bounds=([10, 60], [30, 90]), hv_point=[40, 50],
)
print(evaluator.GD())                              # One scalar
print(evaluator.evaluate(["IGD+", "EPS", "HV"]))  # Named results
print(evaluator.evaluate({"NDC": {"bins": 5}, "UD": {"radius": 0.2}}))
print(evaluator.evaluate())                        # All available metrics
```

With `normalize=True`, every objective is scaled by its range. A constant
objective uses a divisor of one. Without explicit bounds the two supplied
fronts determine the range together. Use shared bounds and a common HV point
to compare runs. The four functional APIs below retain minimization semantics.

Use a known Pareto front when available. Otherwise, pool all runs and call
`find_reference_front` on the combined 2D matrix to obtain an empirical reference.
The function keeps the first copy of each non-dominated vector. For NumPy arrays,
pool runs with `np.vstack`. A pooled reference depends on the runs included.

## Choosing an indicator

In the table, A is the obtained front and R is the reference front. Pass
non-empty finite matrices with the same objective order. Use `find_reference_front`
to remove dominated and duplicate vectors before evaluating a front. Distance metrics
use the rows supplied, including duplicates. Membership tests use exact equality.

| API | Indicator | Interpretation |
| --- | --- | --- |
| `metric_front` | RNI | Fraction of the population that is non-dominated. Equal individuals are counted separately. |
| | PDI | Fraction of the distinct pooled reference vectors contributed by this run. Pass the pooled front as `reference_front`. Shared vectors count for each contributing run. |
| `metric_pfront` | ONVG | Number of distinct non-dominated vectors in A. |
| | UD | 1 divided by 1 plus the sample deviation of neighbour counts within a Euclidean radius (`xichma_shared=100`). Higher means more uniform counts. |
| | NDC | Number of occupied grid cells. Each objective has `bins=10` intervals by default. Supply common `bounds=(lower, upper)` across runs or each front uses its own range. Upper endpoints belong to the last cell. |
| | S | Schott spacing, the sample standard deviation of nearest-neighbour Manhattan distances within A. Lower means more uniform spacing. |
| | STE | Sample variance of nearest-neighbour Euclidean distances within A divided by the sum of objective ranges. Lower is better. |
| `metric_tpfront` | ER | Fraction of rows of A missing from R. Lower is better. |
| | OTNVG | Number of distinct vectors in both A and R. |
| | ONVGR | ONVG(A) divided by ONVG(R). This can exceed 1 and does not measure overlap. |
| | MS | Root mean square of the fractions of each reference range covered by A. Disjoint ranges contribute zero. A constant reference objective contributes one if covered and zero otherwise. |
| | GD, IGD | Euclidean nearest distances from A to R and R to A respectively. Lower is better. |
| | MPFE | Largest Euclidean distance from a point in A to its nearest point in R. Lower is better. |
| | GD+, IGD+ | Mean nearest distances in the same directions, penalising only objectives on which A is worse. Lower is better. |
| | EPS | Additive epsilon, the maximum over r in R of the minimum over a in A of max(a − r). Lower is better and negative values are possible. |
| | C | Set coverage, the fraction of R weakly dominated by A, including ties. Higher is better. Swapping the arguments changes the question. |
| `metric_volume` | HV | Dominated hypervolume bounded by a common point. Higher is better. Pass `None` for the reference front if only HV is needed. |
| | HAR | HV(A) divided by HV(R) at the same point. Requires a nonzero HV(R). |

### Conventions and compatibility

* GD and IGD retain the original normalisation `sqrt(sum(d**2)) / n`, where
  n is the size of the source front. GD+ and IGD+ use the arithmetic mean
  of the nearest distances computed with `norm(max(a - r, 0))` componentwise.
  The class aliases are `GD_PLUS` and `IGD_PLUS`. The old example spelling
  `IDG` is accepted as an alias for `IGD`.
* S, STE and ONVG still work through `metric_tpfront`. A singleton has
  S = STE = 0 and UD = 1 by convention. STE is also zero for zero extent.
  Interpret these values alongside ONVG.
* An explicit `hv_point` is used as given. It must be at least as large as
  every evaluated vector in each objective. When only `all_fronts` is given,
  the legacy default is the componentwise maximum plus 100. Prefer an
  explicit, shared point chosen for the scale of the problem.
* Invalid fronts, unsupported metric names and missing required inputs raise
  `ValueError` through the public functions. See [the change log](ChangeLog.md)
  before comparing results with version 1.1.0.

### Documentation and examples

The [user guide](docs/index.rst) includes [metric definitions](docs/indicators.rst),
[API reference](docs/api.rst) and [migration notes](docs/migration.rst).
To build the same documentation as Read the Docs, run these commands from the repository root.

```bash
python -m pip install -e ".[docs]"
python -m sphinx -W -b html docs docs/_build/html
python -m sphinx -W -b doctest docs docs/_build/doctest
```

Open `docs/_build/html/index.html` in a browser. Try the annotated scripts with
`python -m examples.quickstart`, `python -m examples.mixed_objectives`
and `python -m examples.hypervolume`.

### CI, coverage and performance

[GitHub Actions](https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml)
tests the installed package on Python 3.10 through 3.15 with the latest compatible
NumPy, plus Python 3.10 with NumPy 1.23.0. These runtime-only jobs skip two
optional cross-checks. The Python 3.12 quality job runs the complete suite
with moocore and builds both the documentation and distributions.

Run these commands from a checkout to reproduce the reports locally.

```bash
python -m pip install -e ".[test]"
python -m coverage run -m unittest discover -s tests
python -m coverage report
python -m coverage html
python -m benchmarks --seed 2026 --repeats 7 --json benchmark-results.json
```

Open `htmlcov/index.html` to inspect missed lines and branches. The combined
coverage threshold for `pfevaluator` is 95%. The CI job summary shows coverage
and timings. Download the `coverage` and `benchmarks` artifacts for the full reports.

Benchmarks time front extraction, GD, IGD+, spacing and exact HV in 2–6 dimensions.
Input creation and evaluator construction happen before timing. Each workload
warms up, calibrates a batch size and reports per-call times in milliseconds.
The JSON includes the raw samples, seed, platform and versions. Compare medians
on the same machine with matching dependencies, inputs and repeat counts.
Hosted runner timings are informational and have no pass/fail threshold.

### Development

Run `python -m unittest discover -s tests` for the metric tests and
`python -m examples.full` for the [40-run comparison](examples/full.py).
The script reads `examples/support_data` and regenerates
`examples/results/full_trials.csv`. The example files are available in the
source repository and excluded from the installation archives.

`root.py` handles validation, dominance and metric lookup. Each public
`metric_*` function wraps the corresponding module's `Metric` class.
To add a metric, implement its method and uppercase alias on the class
with the required inputs, then add an analytic test and document its convention.

### Formula references

* [Distance conventions and IGD+](https://mlopez-ibanez.github.io/eaf/reference/igd.html)
* [Cardinality metrics and error ratio](https://informs-sim.org/wsc23papers/188.pdf#page=9)
* [NDC and Schott spacing, sections 3.3.6 and 3.3.8](https://www.mii.lt/files/doc/lt/doktorantura/apgintos_disertacijos/mii_dis_2016_jancauskas.pdf#page=110)
* [Uniform distribution](https://wwwp.uniriotec.br/cristinabicharra/wp-content/uploads/sites/16/2019/10/2017-Daniel-Cinalli.pdf#page=73)
* [Spacing-to-extent ratio](https://link.springer.com/article/10.1007/s44196-025-00972-8)
* [Dominance and contribution indicators](https://pure-oai.bham.ac.uk/ws/portalfiles/portal/57367911/Quality_evaluation.pdf#page=8)
* [Additive epsilon](https://www.sop.tik.ee.ethz.ch/publicationListFiles/zk2004a.pdf#page=3)

### Important links

* Official source code repo: https://github.com/thieu1995/pfevaluator
* Download releases: https://pypi.org/project/pfevaluator/
* Issue tracker: https://github.com/thieu1995/pfevaluator/issues
* Change log: https://github.com/thieu1995/pfevaluator/blob/master/ChangeLog.md

* This project also related to my another projects which are "meta-heuristics" and "neural-network", check it here
    * https://github.com/thieu1995/opfunu
    * https://github.com/thieu1995/metaheuristics
    * https://github.com/thieu1995/mealpy
    * https://github.com/thieu1995/permetrics
    * https://github.com/chasebk
   
## Contributions 

### Citation
+ If you use pfevaluator in your project, please cite my works: 
```code 
@article{nguyen2019efficient,
  title={Efficient Time-Series Forecasting Using Neural Network and Opposition-Based Coral Reefs Optimization},
  author={Nguyen, Thieu and Nguyen, Tu and Nguyen, Binh Minh and Nguyen, Giang},
  journal={International Journal of Computational Intelligence Systems},
  volume={12},
  number={2},
  pages={1144--1161},
  year={2019},
  publisher={Atlantis Press}
}
```

### Documents:

1. Yen, G. G., & He, Z. (2013). Performance metric ensemble for multiobjective evolutionary algorithms. IEEE Transactions on Evolutionary Computation, 18(1), 131-144.
2. Panagant, N., Pholdee, N., Bureerat, S., Yildiz, A. R., & Mirjalili, S. (2021). A Comparative Study of Recent Multi-objective Metaheuristics for Solving Constrained Truss Optimisation Problems. Archives of Computational Methods in Engineering, 1-17.
3. Knowles, J., & Corne, D. (2002, May). On metrics for comparing nondominated sets. In Proceedings of the 2002 Congress on Evolutionary Computation. CEC'02 (Cat. No. 02TH8600) (Vol. 1, pp. 711-716). IEEE.
4. Yen, G. G., & He, Z. (2013). Performance metric ensemble for multiobjective evolutionary algorithms. IEEE Transactions on Evolutionary Computation, 18(1), 131-144.
5. Guerreiro, A. P., Fonseca, C. M., & Paquete, L. (2020). The hypervolume indicator: Problems and algorithms. arXiv preprint arXiv:2005.00515.



