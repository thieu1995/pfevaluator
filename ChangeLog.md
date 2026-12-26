# pfevaluator changelog

👨‍💻 [Thieu Nguyen](https://github.com/thieu1995) · 🏷️ [Releases](https://github.com/thieu1995/pfevaluator/releases) · 📦 [PyPI](https://pypi.org/project/pfevaluator/) · 🐛 [Issues](https://github.com/thieu1995/pfevaluator/issues)

## [1.2.0](https://github.com/thieu1995/pfevaluator/releases/tag/v1.2.0) · 2026-12-26

**Python 3.10+** · **NumPy ≥ 1.23** · **MIT** · [DOI 10.5281/zenodo.25666669](https://doi.org/10.5281/zenodo.25666669)

### ✨ New API

- Use `ParetoEvaluator` to evaluate one front, compare two fronts or run a named batch with individual metric options.
- Mix minimization and maximization with `directions`. Apply the same optional min–max scaling to solutions, references and the hypervolume corner.
- Pass shared `bounds` when comparing multiple trials. Extract unique non-dominated vectors in their original units with `find_reference_front`.

### 📊 Indicators and analyses

| Area | Changes |
| --- | --- |
| Convergence | Added arithmetic GD and IGD, directional standard deviations, GD+, IGD+, classical and averaged Hausdorff distances. |
| Dominance | Implemented PDI, OTNVG, ONVGR, set coverage, coverage ratio, additive and multiplicative epsilon, Pareto ranks and rank distribution distance. |
| Distribution | Implemented NDC, minimum separation, average pairwise, nearest-neighbour and projected crowding distances. |
| Volume | Added an exact NumPy implementation, exclusive contributions and an opt-in seeded Monte Carlo estimate. |
| Preferences | Added objective conflict, weighted selection, preference loss and region-based evaluation. |
| Progress | Added prefix metrics, dynamic IGD, attainment curves, first hitting times, expected running time and data profiles. |

### 🔧 Migration from 1.1.0

| Before | In 1.2.0 |
| --- | --- |
| Duplicate solutions could disappear from the pooled reference. | RNI keeps equal individuals. The reference keeps one copy of each unique non-dominated vector. |
| ER used reference size as its denominator. | ER divides by the number of obtained rows. |
| ONVG counted reference matches. | ONVG counts distinct non-dominated vectors. Use OTNVG for distinct reference matches. |
| S and STE used neighbours from another front. | Both use the obtained front. S defaults to sample spacing. Set `ddof=0` for population spacing. |
| MPFE could index the wrong front. | It finds the largest nearest distance from the obtained front to the reference. |
| MS could exceed one for disjoint ranges. | Overlap is bounded. Constant reference objectives have an explicit coverage rule. |
| Explicit HV points received an offset of 100. | Explicit points are used unchanged. The legacy inferred point retains the offset. |
| Invalid inputs could print diagnostics, return `None` or exit. | Invalid fronts and unknown metric names raise `ValueError`. |

**Recompute historical comparisons** if they used any of the corrected indicators.
The four functional APIs remain available. GD and IGD retain their original
normalization. Use `GD_MEAN` and `IGD_MEAN` for arithmetic means.

### 🧑‍💻 Packaging and developer tools

- Moved metadata to `pyproject.toml`, adopted MIT and made NumPy the sole runtime dependency.
- Moved 40 trial files to `examples/support_data` and excluded examples from distribution archives.
- Added a [user guide](https://pfevaluator.readthedocs.io/en/stable/), formula reference, annotated tutorials and a [compression example](https://github.com/thieu1995/pfevaluator/tree/v1.2.0/examples/comparison) for [issue #1](https://github.com/thieu1995/pfevaluator/issues/1).
- Added CI for Python 3.10–3.15, a minimum-version job, branch-aware coverage, reproducible benchmarks and release archive checks.

---

## 1.1.0 · 2021-02-06

### 🧩 API organization

- Grouped indicators by input type in `front`, `pfront`, `tpfront` and `volume`.
- Added batch examples, sample data, README and release notes.
- Reserved names for NDC and PDI. Their implementations arrived in 1.2.0.

## 1.0.0 · Initial release

### 🚀 First release

- Introduced common front validation, dominance checks and reference extraction.
- Added GD, IGD, MPFE, HV, HAR, UD, S, STE, RNI, ER, ONVG and MS.
