API reference
=============

Import the evaluator and reference builder from ``pfevaluator``. Short
names such as ``GD`` and ``HV`` are aliases of the methods listed below.
See :doc:`indicators` for the correspondence and formulas.

Reference front
---------------

.. autofunction:: pfevaluator.find_reference_front

Evaluator
---------

.. autoclass:: pfevaluator.ParetoEvaluator
   :members:
   :exclude-members: RNI, PDI, ONVG, UD, NDC, S, STE, UNIFORMITY, AD, AND, ACD, RANK_KS, ER, OTNVG, ONVGR, MS, GD, IGD, GD_MEAN, IGD_MEAN, STD_GD, STD_IGD, STD_IGD_PLUS, HD, AHD, MPFE, GD_PLUS, IGD_PLUS, EPS, EPS_MULT, C, CR, HV, HAR, HV_MC

Histories and budgets
---------------------

.. automodule:: pfevaluator.history
   :members:

.. _functional-api:

Functional API
--------------

These functions use minimization with raw values. See :doc:`migration`
for equivalent object-oriented calls.

.. autofunction:: pfevaluator.metric_front

.. autofunction:: pfevaluator.metric_pfront

.. autofunction:: pfevaluator.metric_tpfront

.. autofunction:: pfevaluator.metric_volume
