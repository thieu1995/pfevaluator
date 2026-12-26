pfevaluator: A library for evaluating performance metrics of Pareto fronts in multiple/many objective optimization problems
===========================================================================================================================

.. container:: project-badges

   |release| |pypi| |downloads| |ci| |python| |license| |doi|

.. |release| image:: https://img.shields.io/github/v/release/thieu1995/pfevaluator?logo=github&color=036a74
   :target: https://github.com/thieu1995/pfevaluator/releases
   :alt: Latest GitHub release
.. |pypi| image:: https://img.shields.io/pypi/v/pfevaluator?logo=pypi&logoColor=white&color=1e649d
   :target: https://pypi.org/project/pfevaluator/
   :alt: Published version on PyPI
.. |downloads| image:: https://img.shields.io/pypi/dm/pfevaluator?color=036a74
   :target: https://pypi.org/project/pfevaluator/#files
   :alt: Monthly downloads
.. |ci| image:: https://img.shields.io/github/actions/workflow/status/thieu1995/pfevaluator/ci.yml?branch=main&logo=githubactions&logoColor=white
   :target: https://github.com/thieu1995/pfevaluator/actions/workflows/ci.yml
   :alt: Continuous integration
.. |python| image:: https://img.shields.io/badge/python-3.10%2B-1e649d?logo=python&logoColor=white
   :target: quickstart.html
   :alt: Python 3.10 or later
.. |license| image:: https://img.shields.io/badge/license-MIT-036a74
   :target: https://opensource.org/license/mit
   :alt: MIT license
.. |doi| image:: https://zenodo.org/badge/DOI/10.5281/zenodo.25666669.svg
   :target: https://doi.org/10.5281/zenodo.25666669
   :alt: DOI for pfevaluator v1.2.0

Measure convergence, diversity, coverage and dominated volume with **NumPy**.
Give each objective its own direction and compare trials on a shared
scale. This guide covers pfevaluator |version|. The release badges
show the currently published versions.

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

.. rubric:: Cite pfevaluator

For experiments using version 1.2.0, cite the
`archived source code <https://doi.org/10.5281/zenodo.25666669>`_.
Use the `project DOI <https://doi.org/10.5281/zenodo.25666668>`_ for all versions.

.. rubric:: Related publications

* `A Novel Nature-Inspired Algorithm for Optimal Task Scheduling in Fog–Cloud Blockchain System <https://doi.org/10.1109/JIOT.2023.3292872>`_.
  *IEEE Internet of Things Journal*, 11(2), 2043–2057 (2024).
* `Multi-objective Sparrow Search Optimization for Task Scheduling in Fog-Cloud-Blockchain Systems <https://doi.org/10.1109/SCC53864.2021.00065>`_.
  *2021 IEEE International Conference on Services Computing (SCC)*, 450–455 (2021).

`Source code <https://github.com/thieu1995/pfevaluator>`_ ·
:doc:`Change log <changelog>` ·
`Report an issue <https://github.com/thieu1995/pfevaluator/issues>`_
