API reference
=============

Import these objects directly from ``pfevaluator``. Short names such as
``GD`` and ``HV`` are aliases of the methods listed below. See
:doc:`indicators` for the correspondence and formulas.

Reference front
---------------

.. autofunction:: pfevaluator.find_reference_front

Evaluator
---------

.. autoclass:: pfevaluator.ParetoEvaluator
   :members: available_metrics, evaluate, get_metric_by_name, get_metrics_by_dict, get_metrics_by_list_names, ratio_of_non_dominated_individuals, pareto_dominance_indicator, overall_non_dominated_vector_generation, uniform_distribution, number_of_distinct_choices, spacing, spacing_to_extent, error_ratio, overall_true_non_dominated_vector_generation, overall_non_dominated_vector_generation_ratio, maximum_spread, generational_distance, inverted_generational_distance, maximum_pareto_front_error, generational_distance_plus, inverted_generational_distance_plus, additive_epsilon, set_coverage, hyper_volume, hyper_area_ratio

Functional API
--------------

These functions use minimization with raw values. See :doc:`migration`
for equivalent object-oriented calls.

.. autofunction:: pfevaluator.metric_front

.. autofunction:: pfevaluator.metric_pfront

.. autofunction:: pfevaluator.metric_tpfront

.. autofunction:: pfevaluator.metric_volume
