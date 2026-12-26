Getting started
===============

Installation
------------

Use Python 3.10 or later. Install the release from PyPI.

.. code-block:: console

   $ python -m pip install pfevaluator==1.2.0

The runnable tutorials include data from the source repository.
To run them, check out the matching release and install it locally.

.. code-block:: console

   $ git clone --branch v1.2.0 --depth 1 https://github.com/thieu1995/pfevaluator.git
   $ cd pfevaluator
   $ python -m pip install -e .
   $ python -m examples.quickstart

Prepare a front
---------------

Each row holds the objective values of one candidate. Suppose both cost
and delivery time should decrease. The fourth row loses to the second
on both objectives. Count individuals before extracting the front.

>>> from pfevaluator import ParetoEvaluator, find_reference_front
>>> population = [[1, 4], [2, 2], [4, 1], [4, 4]]
>>> ParetoEvaluator(population).RNI()
0.75
>>> a = find_reference_front(population)
>>> a.tolist()
[[1.0, 4.0], [2.0, 2.0], [4.0, 1.0]]

Use a known reference if you have one. Otherwise, pool all trials and
extract their non-dominated vectors. The pooled reference changes if you
add a run, so recompute the scores for every run after doing so.

>>> r = [[1, 3], [2, 2], [3, 1]]
>>> ev = ParetoEvaluator(a, r, hv_point=[5, 5])
>>> ev.OTNVG()
1
>>> ev.evaluate(["ONVG", "OTNVG", "HV"])
{'ONVG': 3, 'OTNVG': 1, 'HV': 11.0}

Select metrics
--------------

Use a method for one number and ``evaluate`` for a dictionary. Abbreviations
and full method names work in lookups. Use underscores for plus signs in
Python method names, such as ``ev.IGD_PLUS()``.

>>> ev.GD() == ev.generational_distance()
True
>>> ev.get_metric_by_name("ONVG")
3
>>> ev.get_metrics_by_list_names(["ONVG", "NDC"], [{}, {"bins": 1}])
{'ONVG': 3, 'NDC': 1}
>>> ev.evaluate({"NDC": {"bins": 3}, "OTNVG": {}})
{'NDC': 3, 'OTNVG': 1}
>>> len(ev.evaluate())
32

With no reference or HV point, ``evaluate()`` selects ten indicators.
Requesting a metric explicitly without its required inputs raises
``ValueError``. A zero reference volume makes HAR undefined.

>>> len(ParetoEvaluator(a).available_metrics)
10
