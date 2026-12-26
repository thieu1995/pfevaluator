pfevaluator |version|
=====================

.. container:: project-badges

   |release| |pypi| |downloads| |ci| |python| |license|

.. |release| image:: https://img.shields.io/github/v/release/thieu1995/pfevaluator?logo=github&color=036a74
   :target: https://github.com/thieu1995/pfevaluator/releases
   :alt: Latest GitHub release
.. |pypi| image:: https://img.shields.io/pypi/v/pfevaluator?logo=pypi&logoColor=white&color=1e649d
   :target: https://pypi.org/project/pfevaluator/
   :alt: Published version on PyPI
.. |downloads| image:: https://img.shields.io/pypi/dm/pfevaluator?color=036a74
   :target: https://pypi.org/project/pfevaluator/#files
   :alt: Monthly downloads
.. |ci| image:: https://img.shields.io/github/actions/workflow/status/thieu1995/pfevaluator/ci.yml?branch=dev%2F1.2.0&logo=githubactions&logoColor=white
   :target: https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml
   :alt: Continuous integration
.. |python| image:: https://img.shields.io/badge/python-3.10%2B-1e649d?logo=python&logoColor=white
   :target: quickstart.html
   :alt: Python 3.10 or later
.. |license| image:: https://img.shields.io/badge/license-MIT-036a74
   :target: https://opensource.org/license/mit
   :alt: MIT license

.. rubric:: Compare Pareto fronts across optimization runs

Measure convergence, diversity and dominated volume with **NumPy**.
Give each objective its own direction and compare trials on a shared
scale. The release badges show published versions, which may differ
from this documentation.

.. container:: guide-links

   :doc:`Getting started <quickstart>`
   :doc:`Choose a metric <indicators>`
   :doc:`API reference <api>`

One evaluation, three questions
-------------------------------

A faster model can be less accurate. Minimize latency, maximize accuracy
and use both columns to evaluate these two solutions.

>>> from pfevaluator import ParetoEvaluator
>>> score = ParetoEvaluator(
...     [[10, 70], [20, 90]], [[10, 80], [20, 90]],
...     directions=["min", "max"], normalize=True,
... )
>>> score.evaluate(["GD", "IGD+", "C"])
{'GD': 0.25, 'IGD+': 0.25, 'C': 0.5}

**GD** measures the distance to the reference. **IGD+** measures gaps
from the reference, counting only worse objectives. **C** shows that
one of the two reference solutions is matched or improved.

.. seealso::

   :doc:`Compare compression algorithms <comparison>` to see how two
   codecs can tie on one score and differ on another.

.. toctree::
   :maxdepth: 1
   :caption: User guide

   quickstart
   objectives
   indicators
   examples
   comparison

.. toctree::
   :maxdepth: 1
   :caption: Reference

   api
   migration
   changelog

`Source code <https://github.com/thieu1995/pfevaluator>`_ ·
:doc:`Change log <changelog>` ·
`Report an issue <https://github.com/thieu1995/pfevaluator/issues>`_
