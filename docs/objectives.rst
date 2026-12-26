Directions and normalization
============================

Choose the direction of each column
-----------------------------------

A solution dominates another if it is at least as good in every objective
and strictly better in at least one. Equal vectors are distinct individuals
for RNI. The reference builder keeps only the first copy of each vector.

Use ``directions="min"`` (default), ``directions="max"``, or one direction
per column. Supply the same directions when extracting and evaluating
the front. All data enter in the original units.

>>> from pfevaluator import ParetoEvaluator, find_reference_front
>>> directions = ["min", "max"]  # cost, accuracy
>>> a = find_reference_front([[10, 70], [20, 90], [30, 60]], directions=directions)
>>> a.tolist()
[[10.0, 70.0], [20.0, 90.0]]

Choose one scale for the experiment
-----------------------------------

Without normalization, the evaluator negates maximized objectives internally.
With ``normalize=True``, it converts each coordinate to a loss using

.. math::

   z_j(x) =
   \begin{cases}
     (x_j-L_j)/s_j & \text{minimize}, \\
     (U_j-x_j)/s_j & \text{maximize}.
   \end{cases}

Here :math:`s_j = U_j-L_j` for a varying column and one for a constant
column. The best bound maps to zero. A constant column contributes zero
distance between solutions. Its HV width still depends on the chosen point.

For one comparison, the default bounds come from both fronts together.
To rank several algorithms, choose fixed physical limits or compute extrema
across **all** runs and the reference. Supply them as ``bounds=(lower, upper)``
in numerical order regardless of direction. Both fronts must fit inside.

>>> r = [[10, 80], [20, 90]]
>>> ev = ParetoEvaluator(a, r, directions=directions, normalize=True,
...                      bounds=([10, 70], [20, 90]), hv_point=[30, 50])
>>> float(ev.GD())
0.25
>>> ev.HV()
3.0

Choose the HV point
-------------------

Here the worst corner costs 30 and has accuracy 50. It maps to (2, 2).
The evaluator applies the same transformation to this point without clipping
it or using it to fit the bounds. Consequently normalized HV can exceed 1.
For comparability, use the same point, units and bounds for every trial.
A point equal to the corner along any coordinate contributes zero volume.

The evaluator converts inputs to real, finite float64 values. Membership,
counts, ranks and dominance use the values before normalization. NDC bins
use physical bounds, so reversing an objective preserves grid membership.
Distances and volumes use the configured objective space.
Choose the UD radius in that space. If all neighbour counts are zero,
UD is 1 even when solutions are far apart.
