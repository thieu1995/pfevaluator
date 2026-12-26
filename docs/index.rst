pfevaluator |version|
=====================

How close is your Pareto front to the reference? Which run covers more of
the trade-off surface? **pfevaluator** provides 20 indicators for evaluating
multi-objective optimization runs, using Python and NumPy.

.. code-block:: python

   from pfevaluator import ParetoEvaluator

   # Minimize latency and maximize accuracy.
   score = ParetoEvaluator(
       [[10, 70], [20, 90]], [[10, 80], [20, 90]],
       directions=["min", "max"], normalize=True,
   )
   print(score.evaluate(["GD", "IGD+", "C"]))

* Start with :doc:`quickstart` to evaluate your first run.
* See :doc:`objectives` before comparing algorithms in different units.
* Use :doc:`indicators` to check each formula and interpretation.
* Run the :doc:`examples` for a complete experiment with four algorithms.

.. toctree::
   :maxdepth: 2
   :caption: User guide

   quickstart
   objectives
   indicators
   examples

.. toctree::
   :maxdepth: 2
   :caption: Reference

   api
   migration

`Source code <https://github.com/thieu1995/pfevaluator>`_ ·
`Issues <https://github.com/thieu1995/pfevaluator/issues>`_ ·
`MIT license <https://opensource.org/license/mit>`_
