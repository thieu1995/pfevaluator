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

Distances and epsilon
---------------------

For each obtained vector let :math:`d_a=\min_{r\in R}\|a-r\|_2`.
For each reference vector let :math:`d_r=\min_{a\in A}\|a-r\|_2`.

.. math::

   \mathrm{GD} = \frac{\sqrt{\sum_a d_a^2}}{|A|}, \qquad
   \mathrm{IGD} = \frac{\sqrt{\sum_r d_r^2}}{|R|}, \qquad
   \mathrm{MPFE} = \max_a d_a.

These GD and IGD definitions keep the cardinality outside the square root.
Other packages may use an arithmetic mean or root mean square.

**GD+** and **IGD+** take the arithmetic mean of the corresponding nearest
distances, replacing Euclidean distance with
:math:`\|\max(a-r,0)\|_2`. Keep this subtraction order in both directions
so an improvement contributes zero penalty.

**EPS** is the additive epsilon indicator

.. math::

   \max_{r\in R}\min_{a\in A}\max_j(a_j-r_j).

Negative values are possible when every reference vector is strictly
improved in every objective by an obtained vector.

Distribution and range
----------------------

**S** is the sample standard deviation of nearest-neighbour Manhattan
distances within A. **STE** divides the sample variance of nearest-neighbour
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

Further reading
---------------

* `Distance conventions and IGD+ <https://mlopez-ibanez.github.io/eaf/reference/igd.html>`_
* `Cardinality and error metrics <https://informs-sim.org/wsc23papers/188.pdf#page=9>`_
* `NDC and Schott spacing <https://www.mii.lt/files/doc/lt/doktorantura/apgintos_disertacijos/mii_dis_2016_jancauskas.pdf#page=110>`_
* `Spacing-to-extent <https://link.springer.com/article/10.1007/s44196-025-00972-8>`_
* `Quality evaluation of solution sets <https://pure-oai.bham.ac.uk/ws/portalfiles/portal/57367911/Quality_evaluation.pdf>`_
* `The hypervolume indicator <https://arxiv.org/abs/2005.00515>`_
