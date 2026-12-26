Migrating from 1.1.0
====================

Version 1.2.0 requires Python 3.10+ and NumPy. Neither PyGMO nor moocore is
required for normal use. Packaging metadata and optional dependencies live
in ``pyproject.toml``. The project is distributed under the MIT license.

Equivalent calls
----------------

The four functions remain available for minimization problems. The following
examples use the same raw coordinates in both APIs.

>>> import pfevaluator as pf
>>> a, r = [[1, 2], [2, 1]], [[1, 1]]
>>> ev = pf.ParetoEvaluator(a, r, hv_point=[3, 3])
>>> pf.metric_front(a, ["RNI"]) == ev.evaluate(["RNI"])
True
>>> pf.metric_pfront(a, ["S"]) == ev.evaluate(["S"])
True
>>> pf.metric_tpfront(a, r, ["GD", "IGD"]) == ev.evaluate(["GD", "IGD"])
True
>>> pf.metric_volume(a, r, ["HV", "HAR"], [3, 3]) == ev.evaluate(["HV", "HAR"])
True

Use ``UD(radius=...)`` on the evaluator in place of the older
``xichma_shared`` keyword. For NDC, supply fixed bounds for consistent
results. The evaluator derives them from both supplied fronts by default,
whereas ``metric_pfront`` sees only the obtained one.

Reproducing historical experiments
----------------------------------

* Rebuild empirical references. Duplicate non-dominated rows now keep one
  representative. RNI retains the individual multiplicities.
* ER uses the obtained population size. OTNVG counts distinct matches,
  while ONVG counts distinct non-dominated solutions.
* S and STE now use neighbours in the obtained front. MPFE measures
  distances from that front to the reference. MS handles disjoint ranges.
* Explicit HV points are used unchanged. To reproduce the old offset
  on a minimization problem, add 100 to each coordinate before evaluation.
  The legacy ``all_fronts`` fallback retains the offset.
* Unsupported names and invalid inputs raise ``ValueError``. Use ``IGD``
  for inverted generational distance. The functional API accepts the
  previous example spelling ``IDG``.
* Examples are in the Git repository under ``examples/``. Their CSV
  files are excluded from both distribution archives.
