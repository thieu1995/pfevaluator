Indicator guide
===============

Let :math:`A` denote the obtained front and :math:`R` the reference.
All formulas below use objectives oriented toward minimization. A front
is a finite, non-empty matrix. Repeated rows affect distances unless
you remove them with ``find_reference_front``.

Which metric should I use?
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 50 30 20

   * - Question
     - Suggested metrics
     - Preferred
   * - Are my solutions close to the reference?
     - GD, GD+, MPFE
     - Lower
   * - Which part of the reference did I miss?
     - IGD, IGD+, EPS
     - Lower
   * - How uniformly are solutions spaced?
     - S, STE
     - Lower
   * - How much space do my solutions dominate?
     - HV, HAR
     - Higher
   * - Does my set cover a competitor's solutions?
     - C
     - Higher
   * - How many distinct trade-offs did I find?
     - ONVG, NDC
     - Higher

Use complementary measures. A single exact match can have zero GD and
still miss most of the reference. Comparing IGD+ and ONVG alongside GD
helps reveal this case.

Default and opt-in scores
-------------------------

With a front, reference and HV corner, ``evaluate()`` computes 32
deterministic scalar scores. Without the reference and corner it selects
ten. Use ``available_metrics`` to inspect the defaults. Three other
scores are available by name only.

.. list-table::
   :header-rows: 1

   * - Name
     - When to request it
   * - ``EPS_MULT``
     - All supplied coordinates are strictly positive in physical units.
   * - ``CR``
     - The reverse coverage is nonzero.
   * - ``HV_MC``
     - You want a seeded volume estimate instead of an exact sweep.

Counts and dominance
--------------------

**RNI** divides the number of non-dominated individuals by population size.
Use the original population. All other examples use a filtered front.

**ONVG** counts unique non-dominated vectors. **ONVGR** divides ONVG(A)
by ONVG(R). It can exceed one. Equal sizes tell you nothing about overlap.

**OTNVG** counts distinct vectors in the intersection of A and R.
**PDI** divides that count by the number of distinct vectors in a pooled
non-dominated reference. Each run gets credit for every shared solution.

**ER** is the fraction of obtained rows absent from R. Membership tests
are exact. Prefer distances for continuously sampled reference curves.

**C** is the fraction of reference rows weakly dominated by at least one
obtained row. A tie counts. In general C(A, R) and C(R, A) do not sum to one.

**CR** is :math:`C(A,R)/C(R,A)`. Set ``strict=True`` on either
``C`` or ``CR`` to require improvement in at least one objective.
The ratio is undefined if reverse coverage is zero.

**RANK_KS** pools the two input sets, assigns successive Pareto layers
and returns the maximum absolute difference between the two cumulative
rank distributions. Zero means equal distributions. This is a descriptive
statistic without a significance test. To see the individual layers
of a population, use ``pareto_ranks()``. Layer zero is non-dominated.
``pareto_ranks(normalize=True)`` divides ranks by the largest rank,
leaving an all-zero result unchanged.

Distances and epsilon
---------------------

For each obtained vector let :math:`d_a=\min_{r\in R}\|a-r\|_2`.
For each reference vector let :math:`d_r=\min_{a\in A}\|a-r\|_2`.

.. math::

   \mathrm{GD} = \frac{\sqrt{\sum_a d_a^2}}{|A|}, \qquad
   \mathrm{IGD} = \frac{\sqrt{\sum_r d_r^2}}{|R|}, \qquad
   \mathrm{MPFE} = \max_a d_a.

These GD and IGD definitions keep the cardinality outside the square root.

**GD+** and **IGD+** take the arithmetic mean of the corresponding nearest
distances, replacing Euclidean distance with
:math:`\|\max(a-r,0)\|_2`. Keep this subtraction order in both directions
so an improvement contributes zero penalty.

**EPS** is the additive epsilon indicator

.. math::

   \max_{r\in R}\min_{a\in A}\max_j(a_j-r_j).

Negative values are possible when every reference vector is strictly
improved in every objective by an obtained vector.

**GD_MEAN** and **IGD_MEAN** take the arithmetic means of the nearest
distances above. **STD_GD**, **STD_IGD** and **STD_IGD+** give the
population standard deviations of the corresponding distances. They
are dispersion measures within a front, not error bars across runs.

**HD** is the classical Hausdorff distance, the larger of the two maximum
nearest distances. **AHD** uses the larger of two power means

.. math::

   \Delta_p(A,R) = \max\left\{
       \left(\frac{1}{|A|}\sum_a d_a^p\right)^{1/p},
       \left(\frac{1}{|R|}\sum_r d_r^p\right)^{1/p}
   \right\}.

The default ``p=1`` gives the maximum of GD_MEAN and IGD_MEAN.
The exponent must be finite and at least one.

**EPS_MULT** replaces the additive differences in EPS with raw ratios
:math:`a_j/r_j` for minimized objectives and :math:`r_j/a_j` for
maximized ones. This uses strictly positive original coordinates even
if normalization is on. A factor at most one means every reference
row is weakly dominated.

>>> from pfevaluator import ParetoEvaluator
>>> ev = ParetoEvaluator([[0, 3], [4, 0]], [[0, 0]])
>>> ev.evaluate(["GD", "GD_MEAN", "HD", "AHD"])
{'GD': 2.5, 'GD_MEAN': 3.5, 'HD': 4.0, 'AHD': 3.5}
>>> round(ev.evaluate({"AHD": {"p": 2}})["AHD"], 4)
3.5355

Distribution and range
----------------------

**S** is the sample standard deviation of nearest-neighbour Manhattan
distances within A. Set ``S(ddof=0)`` for population spacing. **STE** divides the sample variance of nearest-neighbour
Euclidean distances by the sum of objective ranges. For one point both
return zero. Zero extent also gives STE zero.

**UD** counts other neighbours strictly within a Euclidean radius for
each row and returns :math:`1/(1+s)`, where :math:`s` is the sample
standard deviation of the counts. A singleton returns one.
Use ``ev.UD(radius=0.2)`` to specify the radius in normalized units when
normalization is enabled. Defaults are 0.1 normalized and 100 raw.

**NDC** counts occupied grid cells. Each objective has ten equal bins
by default. Use ``ev.NDC(bins=5)`` to change this. Bins include their
lower edge. The final bin also includes the upper endpoint. A constant
objective occupies one bin.

**UNIFORMITY** is the minimum Euclidean distance between different rows,
**AD** is the mean over unordered pairs and **AND** averages distances
to the nearest ``k`` other rows per point. The default ``k=1`` uses the
closest neighbour. A larger k is capped at the number of neighbours.
These three scores are zero for one row.

**ACD** averages the vector returned by ``crowding_distance()``. For
each point, drop each objective in turn, find the two closest other rows
in the projected space and sum their Euclidean distances across all
projections. Use all available neighbours if there are fewer than two.
This projected definition assigns finite values at the boundaries.

**MS** is the root mean square of the fractions of each reference interval
covered by A. Disjoint intervals score zero. A constant reference objective
scores one if covered and zero otherwise.

Volume
------

**HV** is the volume of the union of boxes between the solutions and a
common worst corner. **HAR** divides HV(A) by HV(R). HAR may exceed one
when the reference is an imperfect approximation. Zero HV(R) raises an error.

The exact NumPy implementation sorts 2D strips and tracks their running
minimum. In higher dimensions it integrates lower-dimensional cross-sections
between successive coordinates. Runtime can increase sharply for large
many-objective fronts. Evaluate a representative subset of runs to estimate
the time needed for a full experiment.

**HV_MC** estimates HV by sampling uniformly between the componentwise
best observed values and the specified HV corner. It multiplies the box
volume by the fraction of samples covered. Specify ``samples`` and ``seed``
for reproducible results. With very sparse coverage the estimate can be
zero even when exact HV is positive.

``hypervolume_contributions()`` reports the loss in exact volume from
removing each row individually. Duplicates contribute zero. This removes
one row at a time and can be costly.

>>> ev = ParetoEvaluator([[1, 2], [2, 1]], hv_point=[3, 3])
>>> ev.hypervolume_contributions().tolist()
[1.0, 1.0]
>>> ev.HV_MC(samples=10000, seed=7) == ev.HV_MC(samples=10000, seed=7)
True

Preference and conflict
-----------------------

``objective_conflict(a, b)`` compares two zero-based objective columns.
It sums the absolute differences between their values after one of three
transformations. Set ``normalized=False`` to keep the sum unscaled.

* ``rank`` uses average ranks for ties. The normalization divisor is
  :math:`\lfloor n^2/2\rfloor` for :math:`n` rows.
* ``direct`` subtracts the best observed value in each oriented column.
  The divisor is n times the larger range.
* ``maxmin`` maps each column to [0, 1] using its observed extrema.
  Constant columns become zero. The divisor is n.

A zero divisor gives zero conflict. For a chosen weight vector,
``best_index(weights)`` returns the first row with minimum weighted loss.
Use common normalized units when objectives have different scales.

``preference_loss(weights)`` measures the balance of a row's weighted
nonnegative losses. With normalized shares :math:`s_j` and m objectives,
it returns :math:`\sum_{s_j>0} s_j\log(m s_j)` per row. An all-zero row
has zero loss by convention. A balanced row can still have poor objective
values, so consider the front's quality as well.

``evaluate_region(target, delta, weights)`` evaluates a single region of
interest. Pass the target in physical units. In each front the pivot
minimizes the largest oriented difference to the target divided by
the corresponding positive weight. Keep rows strictly within half
the box width ``delta`` of the pivot in every evaluation coordinate.
Translate the obtained pivot and its neighbours together onto the target
ray defined by the weights. R-IGD is arithmetic IGD against the trimmed
reference. R-HV is computed only if a supplied HV point bounds the
translated region.

>>> local = ParetoEvaluator([[2, 1], [3, 0]], [[1, 2]], hv_point=[4, 4])
>>> local.evaluate_region([0, 0], delta=0.2)
{'R-IGD': 1.0, 'R-HV': 4.0}

Progress over time
------------------

Use ``evaluate_prefixes`` when rows arrive in order. Entry i evaluates
all rows up to and including i, with one reference and a fixed scale.
The supported scores are GD, IGD, GD_MEAN, IGD_MEAN, EPS and HV.
For different reference fronts at different times,
``mean_igd_over_time`` averages arithmetic IGDs across paired snapshots.

>>> from pfevaluator.history import first_hitting_time, expected_running_time
>>> ev = ParetoEvaluator([[1, 3], [2, 2], [3, 1]], hv_point=[4, 4])
>>> values = ev.evaluate_prefixes("HV")["HV"]
>>> values.tolist()
[3.0, 5.0, 6.0]
>>> first_hitting_time([10, 20, 30], values, 5, direction="max")
20.0
>>> expected_running_time([20, float("inf")], budget=30)
50.0

Unreached targets have infinite hitting times. Here one success costs 20
evaluations and one failure spends its entire budget of 30, giving 50
evaluations per success. See :doc:`api` for the full set of history
and budget functions.

Further reading
---------------

* `Averaged Hausdorff distance <https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2015/GECCO/companion/p1427.pdf>`_
* `R-metric and regions of interest <https://colalab.ai/publications/rmetric.pdf>`_
* `Cardinality and error metrics <https://informs-sim.org/wsc23papers/188.pdf#page=9>`_
* `NDC and Schott spacing <https://www.mii.lt/files/doc/lt/doktorantura/apgintos_disertacijos/mii_dis_2016_jancauskas.pdf#page=110>`_
* `Spacing-to-extent <https://link.springer.com/article/10.1007/s44196-025-00972-8>`_
* `Quality evaluation of solution sets <https://pure-oai.bham.ac.uk/ws/portalfiles/portal/57367911/Quality_evaluation.pdf>`_
* `The hypervolume indicator <https://arxiv.org/abs/2005.00515>`_
