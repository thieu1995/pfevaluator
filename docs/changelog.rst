Changelog
=========

👨‍💻 `Thieu Nguyen <https://github.com/thieu1995>`_ ·
`Full change log <https://github.com/thieu1995/pfevaluator/blob/v1.2.0/ChangeLog.md>`_ ·
`Release downloads <https://github.com/thieu1995/pfevaluator/releases>`_

1.2.0 · 2026-12-26
------------------

.. container:: release-notes

   **Python 3.10+** · **NumPy 1.23+** · **MIT** ·
   `DOI 10.5281/zenodo.25666669 <https://doi.org/10.5281/zenodo.25666669>`_

   ✨ **Compare runs on a shared scale**

   Use :class:`~pfevaluator.ParetoEvaluator` to mix minimization and
   maximization. Specify :doc:`common bounds and an HV point <objectives>`
   to keep the units consistent across runs.

   📊 **Choose a score for your question**

   The :doc:`indicator guide <indicators>` covers 32 default scores when
   both fronts and an HV point are available. Request multiplicative epsilon,
   coverage ratio and approximate hypervolume separately. The
   :doc:`compression example <comparison>` shows how to interpret a tie.

   🔧 **Revisit saved results**

   Rebuild pooled references with duplicate solutions and recompute
   affected scores. Check the :doc:`migration guide <migration>` before
   combining older results with new runs.

   🧑‍💻 **Reproduce the checks**

   Follow the `development guide <https://github.com/thieu1995/pfevaluator/blob/v1.2.0/README.md#development>`_
   to run the test suite, check coverage and benchmark the indicators.

1.1.0 · 2021-02-06
------------------

.. container:: release-notes

   🧩 **Functional API**

   Grouped indicators by their inputs and added examples for evaluating
   multiple metrics in a single call. The :ref:`functional-api` remains
   available in 1.2.0.

1.0.0 · Initial release
-----------------------

.. container:: release-notes

   🚀 **First release**

   Introduced Pareto dominance checks, reference extraction and indicators
   for convergence, spread and hypervolume.
