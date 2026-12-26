# pfevaluator: A library for evaluating performance metrics of Pareto fronts in multiple/many objective optimization problems

[![Release](https://img.shields.io/github/v/release/thieu1995/pfevaluator?logo=github&color=036a74)](https://github.com/thieu1995/pfevaluator/releases)
[![PyPI](https://img.shields.io/pypi/v/pfevaluator?logo=pypi&logoColor=white&color=1e649d)](https://pypi.org/project/pfevaluator/)
[![Downloads](https://img.shields.io/pypi/dm/pfevaluator?color=036a74)](https://pypi.org/project/pfevaluator/#files)
[![CI](https://img.shields.io/github/actions/workflow/status/thieu1995/pfevaluator/ci.yml?branch=main&logo=githubactions&logoColor=white)](https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml)
[![Documentation](https://readthedocs.org/projects/pfevaluator/badge/?version=stable)](https://pfevaluator.readthedocs.io/en/stable/)
[![DOI for v1.2.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25666669.svg)](https://doi.org/10.5281/zenodo.25666669)
[![Python](https://img.shields.io/badge/python-3.10%2B-1e649d?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-036a74)](https://opensource.org/license/mit)

Compare how closely different algorithms approach a reference front and
how evenly their solutions cover it. Measure convergence, diversity,
coverage and dominated volume with **NumPy as the only runtime dependency**.
You can minimize some objectives, maximize others and use a shared scale
across runs.

[User guide](https://pfevaluator.readthedocs.io/en/stable/) · [Examples](https://github.com/thieu1995/pfevaluator/tree/v1.2.0/examples) · [Change log](https://github.com/thieu1995/pfevaluator/blob/v1.2.0/ChangeLog.md) · [Issues](https://github.com/thieu1995/pfevaluator/issues)

## Installation

Version 1.2.0 requires Python 3.10+ and NumPy 1.23+. Install from
[PyPI](https://pypi.org/project/pfevaluator/) with
`python -m pip install -U pfevaluator`. To reproduce the examples for
this release, use `python -m pip install pfevaluator==1.2.0`.

## Quick start

Each row holds one solution. Supply objectives, bounds and the reference
point in their original units. The example minimizes cost and maximizes quality.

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
to compare runs.

Use a known Pareto front when available. Otherwise, pool all runs and call
`find_reference_front` on the combined 2D matrix to obtain an empirical reference.
The function keeps the first copy of each non-dominated vector. For NumPy arrays,
pool runs with `np.vstack`. A pooled reference depends on the runs included.

## Which indicator should I use?

| Question | Indicator | Interpretation |
| --- | --- | --- |
| How many solutions survive? | `RNI`, `ONVG` | Fraction of non-dominated individuals and number of unique non-dominated vectors. |
| How close are my solutions to the reference? | `GD`, `GD+`, `MPFE` | Lower means closer. MPFE reports the worst nearest distance. |
| How much of the reference did I miss? | `IGD`, `IGD+`, `EPS` | Lower is better. IGD+ penalizes only worse objectives. |
| Do I cover another algorithm's solutions? | `C`, `PDI`, `OTNVG`, `ER` | C checks dominance. The others measure exact matches or misses. |
| How evenly are the solutions spaced? | `S`, `STE`, `UD` | Lower S and STE or higher UD suggest more uniform spacing. |
| How much of objective space is covered? | `NDC`, `MS`, `HV`, `HAR` | Measure grid occupancy, reference range coverage or dominated volume. |

With a reference front and HV point, `evaluate()` returns **32 default
scores**. Three additional scores are opt-in. `EPS_MULT` requires positive
original values. `CR` requires nonzero reverse coverage. `HV_MC` estimates
volume with a configurable sample count and seed. See the
[indicator guide](https://pfevaluator.readthedocs.io/en/stable/indicators.html)
for all definitions, per-row contributions, preferences and histories.

### Conventions

- Use `RNI` **before** filtering a population. Duplicate individuals count
  separately. `find_reference_front` keeps one copy per non-dominated vector.
- GD and IGD default to `sqrt(sum(d**2)) / n`. For arithmetic means use
  `GD_MEAN` and `IGD_MEAN`. GD+ and IGD+ average one-sided distances.
- `S()` uses the sample standard deviation. `S(ddof=0)` uses the population
  convention. Specify the neighbour radius for UD in the evaluation units.
- Use one shared HV point at least as bad as all rows on each objective.
  The evaluator uses it unchanged. Exact HV can be expensive in many dimensions.
- The four functional APIs still assume minimization and raw units.
  Check the [migration guide](https://pfevaluator.readthedocs.io/en/stable/migration.html)
  before comparing with historical results.

## Examples and documentation

Run the tutorials from the repository root.

| Command | Topic |
| --- | --- |
| `python -m examples.quickstart` | Single indicators and batches |
| `python -m examples.mixed_objectives` | Comparing runs with shared bounds |
| `python -m examples.hypervolume` | A worked two-dimensional hypervolume |
| `python -m examples.comparison` | [Compare two compression algorithms](https://pfevaluator.readthedocs.io/en/stable/comparison.html) |
| `python -m examples.full` | Analyze 40 trials and regenerate `examples/results/full_trials.csv` |

Examples and input CSV files live in the source repository and are excluded
from release archives. To build the documentation locally, run

```bash
python -m pip install -e ".[docs]"
python -m sphinx -W -b html docs docs/_build/html
python -m sphinx -W -b doctest docs docs/_build/doctest
```

Open `docs/_build/html/index.html` in a browser.

## Development

[GitHub Actions](https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml)
tests the installed package on Python 3.10 through 3.15 with the latest compatible
NumPy, plus Python 3.10 with NumPy 1.23.0. CI also checks the documentation,
example comparisons and distribution archives.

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

### Formula references

* [Averaged Hausdorff distance](https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2015/GECCO/companion/p1427.pdf)
* [Cardinality metrics and error ratio](https://informs-sim.org/wsc23papers/188.pdf#page=9)
* [NDC and Schott spacing, sections 3.3.6 and 3.3.8](https://www.mii.lt/files/doc/lt/doktorantura/apgintos_disertacijos/mii_dis_2016_jancauskas.pdf#page=110)
* [Uniform distribution](https://wwwp.uniriotec.br/cristinabicharra/wp-content/uploads/sites/16/2019/10/2017-Daniel-Cinalli.pdf#page=73)
* [Spacing-to-extent ratio](https://link.springer.com/article/10.1007/s44196-025-00972-8)
* [Dominance and contribution indicators](https://pure-oai.bham.ac.uk/ws/portalfiles/portal/57367911/Quality_evaluation.pdf#page=8)
* [Additive epsilon](https://www.sop.tik.ee.ethz.ch/publicationListFiles/zk2004a.pdf#page=3)

## Citation

For reproducible experiments with pfevaluator 1.2.0, cite the
[archived release](https://doi.org/10.5281/zenodo.25666669).
Use [10.5281/zenodo.25666668](https://doi.org/10.5281/zenodo.25666668)
to refer to the project across all versions.

```bibtex
@software{nguyen2026pfevaluator,
  author    = {Nguyen, Van Thieu},
  title     = {pfevaluator: A library for evaluating performance metrics of Pareto fronts in multiple/many objective optimization problems},
  version   = {v1.2.0},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25666669},
  url       = {https://doi.org/10.5281/zenodo.25666669}
}
```

### Related publications

1. [A Novel Nature-Inspired Algorithm for Optimal Task Scheduling in Fog–Cloud Blockchain System](https://doi.org/10.1109/JIOT.2023.3292872). *IEEE Internet of Things Journal*, 11(2), 2043–2057 (2024).
2. [Multi-objective Sparrow Search Optimization for Task Scheduling in Fog-Cloud-Blockchain Systems](https://doi.org/10.1109/SCC53864.2021.00065). *2021 IEEE International Conference on Services Computing (SCC)*, 450–455 (2021).

<details>
<summary>BibTeX for both publications</summary>

```bibtex
@article{nguyen2024novel,
  author  = {Nguyen, Binh Minh and Nguyen, Thieu and Vu, Quoc-Hien and
             Tran, Huy Hung and Vo, Hiep and Do, Bao Son and
             Huynh, Thi Thanh Binh and Yu, Shui and Wu, Zongda},
  title   = {A Novel Nature-Inspired Algorithm for Optimal Task Scheduling in {Fog--Cloud} Blockchain System},
  journal = {IEEE Internet of Things Journal},
  year    = {2024},
  volume  = {11},
  number  = {2},
  pages   = {2043--2057},
  doi     = {10.1109/JIOT.2023.3292872}
}

@inproceedings{nguyen2021sparrow,
  author    = {Nguyen, Thieu and Nguyen, Thang and Vu, Quoc-Hien and
               Huynh, Thi Thanh Binh and Nguyen, Binh Minh},
  title     = {Multi-objective Sparrow Search Optimization for Task Scheduling in {Fog-Cloud-Blockchain} Systems},
  booktitle = {2021 IEEE International Conference on Services Computing (SCC)},
  publisher = {IEEE},
  year      = {2021},
  pages     = {450--455},
  doi       = {10.1109/SCC53864.2021.00065}
}
```

</details>

> "Knowledge is power, sharing it is the premise of progress in life. It seems like a burden to someone, but it is the only way to achieve immortality."
>  --- [Thieu Nguyen](https://www.researchgate.net/profile/Thieu_Nguyen6)
