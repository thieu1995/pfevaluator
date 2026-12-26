Example: comparing compression algorithms
==========================================

Which settings should you keep?
-------------------------------

This example answers `issue #1 <https://github.com/thieu1995/pfevaluator/issues/1>`_.
Suppose two lossless codecs process the same file on one machine.
Each row represents a setting with **compressed size in KiB** and **encode time
in ms**. Both objectives are minimized. These are illustrative inputs, not
measurements of real codecs.

.. code-block:: text

   A   (2, 9)  (4, 6)  (6, 4)  (9, 2)
   B   (2, 8)  (4, 6)  (5, 5)  (7, 3)  (9, 1)

Use the six distinct non-dominated vectors of their union as the reference.
Keep raw units and use the same HV corner (10, 10). From the repository root,
run ``python -m examples.comparison``. It needs only the normal installation.

.. list-table::
   :header-rows: 1

   * - Codec
     - HV ↑
     - HAR ↑
     - IGD+ ↓
     - EPS ↓
     - PDI ↑
   * - A
     - 36
     - 0.857143
     - 0.666667
     - 1
     - 0.333333
   * - B
     - 41
     - 0.976190
     - 0.166667
     - 1
     - 0.833333

**B covers more of the trade-off surface.** Both codecs have the same
worst additive gap. But A still offers (6, 4), which B cannot match within
both a 6 KiB limit and a 4 ms deadline. Keep that setting if those are
hard requirements. The shared setting (4, 6) counts towards both PDIs.

For actual measurements, fix the corpus and hardware, verify lossless
round trips and repeat timings. Use a single scale for all codecs on each
file. Changing the time unit changes raw distances and additive epsilon.

Reproduce the numerical comparison
------------------------------------

.. code-block:: console

   $ python -m pip install -e .
   $ python -m pip install -r examples/comparison/requirements.txt
   $ python -m examples.comparison --check

The optional check uses Python 3.12, pymoo 0.6.2 and moocore 0.3.2.
Each numeric comparison is asserted by the example. The additional seeded
checks exercise 200 pairs of fronts and 60 hypervolumes. Several pymoo
indicators call moocore internally, so these checks are not independent
implementations of every formula.

.. list-table:: Codec A against the pooled reference
   :header-rows: 1
   :widths: 34 22 22 22

   * - pfevaluator call
     - pfevaluator
     - pymoo
     - Pareto C++
   * - ``GD_MEAN()``
     - 0.500000
     - 0.500000
     - 0.500000
   * - ``IGD_MEAN()``
     - 0.804738
     - 0.804738
     - 0.804738
   * - ``GD_PLUS()``
     - 0.500000
     - 0.500000
     - —
   * - ``IGD_PLUS()``
     - 0.666667
     - 0.666667
     - 0.666667
   * - ``EPS()``
     - 1
     - 1
     - —
   * - ``EPS_MULT()``
     - 2
     - 2
     - —
   * - ``S(ddof=0)``
     - 0.500000
     - 0.500000
     - —
   * - ``HV()``
     - 36
     - 36
     - 36
   * - ``AHD()``
     - 0.804738
     - —
     - 0.804738
   * - ``ACD()``
     - 11.5
     - —
     - 11.5

A dash means no value was compared. At target (5, 5), region width 0.2
and local HV corner (7, 7), ``evaluate_region`` and pymoo's RMetric both
returned R-IGD = 1.414214 and R-HV = 1.

Why defaults differ
~~~~~~~~~~~~~~~~~~~

* **GD and IGD.** pfevaluator defaults to the original Euclidean norm
  divided by the row count, giving 0.353553 and 0.408248. The two
  ``_MEAN`` calls match the arithmetic means used in the comparison.
* **Spacing.** A's nearest Manhattan distances are 5, 4, 4, 5. Sample
  spacing is 0.577350. Population spacing is 0.5.
* **Dominance.** ``C()`` includes exact matches and gives 2/6. Pareto's
  coverage requires an improvement and matches ``C(strict=True)`` at zero.
* **Dispersion.** ``STD_GD()`` is the population standard deviation,
  0.5. Pareto's ``std_gd`` divides the centered norm by the row count
  and gives 0.25 here.
* **Hausdorff.** Pareto's ``hausdorff`` takes the maximum of two means.
  Use ``AHD()`` for that convention. Classical ``HD()`` is 1.414214.

What each project does
----------------------

The eight projects linked in the issue serve different stages of an
experiment. The checks below use their evaluation routines on the fixed
inputs above. They do not compare training speed or solver performance.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Project
     - Scope and observed result
   * - `pymoo <https://github.com/anyoptimization/pymoo>`_
     - Optimization framework. Ten indicator comparisons passed, including
       the two region scores. See the table and conventions above.
   * - `Pareto <https://github.com/alandefreitas/pareto/tree/47f491eeaead1b5a95e27ee3d6bc4c591b0e4462>`_
     - C++ containers and indicators. Minimum, average and nearest distances
       were 2.828427, 5.457546 and 3.216989. Direct, max-min and rank
       conflict without normalization were 18, 2.571429 and 8.
   * - `multi-obj-opt-python-util <https://github.com/ash-aldujaili/multi-obj-opt-python-util/tree/db9b4b1b267fb091b5a61a669700005957d314a0>`_
     - Its C routines agreed on arithmetic GD, IGD and additive epsilon
       for all four prefixes of A. The epsilon sequence was 8, 5, 3, 1.
       Its implementation floors negative shifts at zero.
   * - `ParetoBench <https://github.com/ghar1821/ParetoBench/tree/2f14466648320d74b1bef27b9a0cf77bf865e944>`_
     - Clustering benchmarks. Its non-dominated sorter returned ranks
       [1, 0, 0, 1, 0, 0, 0, 0, 0] on A followed by B, matching
       ``pareto_ranks()``. Rank zero retains both copies of (4, 6).
   * - `ParetoFrontEnumerationAlgorithm <https://github.com/progirep/ParetoFrontEnumerationAlgorithm/tree/c954dffd9c97d08b68ebb6de84fddb497ec87a93>`_
     - Enumerates finite search spaces. Its ``cleanParetoSet`` filter
       returned the same six unique reference vectors.
   * - `Multi Objective Optimisation <https://github.com/elzurdo/multi_objective_optimisation/blob/6e0210c8e1715ca7d919f5bff475ad9ce0fe1460/py/01_knapsack_2D_exhaustive.py#L540-L562>`_
     - Knapsack tutorial. Its loop, configured to minimize both columns,
       retained all nine rows because it requires an improvement in both
       columns. Standard Pareto dominance removes (2, 9) and (9, 2).
   * - `AutoGeneS <https://github.com/theislab/AutoGeneS/blob/22bde0d5eba013e90edb85341e0bd9c28b82e7fd/autogenes/core.py#L255-L267>`_
     - Domain-specific optimization. Its weighted selection routine on A
       with weights (−1, −1) chose index 1. The normalized evaluator with
       ``best_index([1, 1])`` chose the same first tied row. The scaling
       rules differ in general.
   * - `EPOSearch <https://github.com/dbmptr/EPOSearch/blob/19f14dd61e1d137fe157d8abada68cba8ae04f83/mtc/epo_lp.py#L69-L77>`_
     - Preference-guided search. Its ``mu`` function on A matched
       ``preference_loss([1, 1])`` with values 0.219008, 0.020136,
       0.020136 and 0.219008.

For the last three projects only the linked calculation blocks were
evaluated in isolation on the example data. No domain models, optimizers
or datasets were run. The matching results are specific to these inputs.

Optional source checks
~~~~~~~~~~~~~~~~~~~~~~

For the four native and source-based checks, use local, reviewed checkouts
of the linked commits. Set ``PARETO``, ``UTIL``, ``BENCH`` and ``ENUM`` to
the four respective repository roots. Run from the pfevaluator checkout
on a system with C and C++17 compilers. The script runs the local
executable and imports the two supplied Python files.

.. code-block:: bash

   out=$(mktemp -d)
   src="$UTIL/multi-obj-opt-python-util/src"
   cc -std=c11 -c "$src/igd.c" -o "$out/igd.o"
   cc -std=c11 -c "$src/eps.c" -o "$out/eps.o"
   c++ -std=c++17 -I"$PARETO/source" examples/comparison/native.cpp \
       "$out/igd.o" "$out/eps.o" -o "$out/adapter"
   python -m examples.comparison.sources "$out/adapter" \
       "$BENCH/unsga3/non_dominated_sort.py" "$ENUM/python/pareto_enumerator.py"
