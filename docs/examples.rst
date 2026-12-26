Runnable examples
=================

Install the source checkout as described in :doc:`quickstart`. Run these
commands from the repository root. The code below is included directly
from the example files tested with the library.

See :doc:`comparison` for a compression case study, a comparison of scoring
conventions and instructions for reproducing the results.

One front and named metrics
---------------------------

Run ``python -m examples.quickstart``. Check how the population ratio changes
when the dominated row is removed.

.. literalinclude:: ../examples/quickstart.py
   :language: python
   :lines: 3-

Compare two runs on common bounds
----------------------------------

Run ``python -m examples.mixed_objectives``. Run B recovers both reference
solutions, while run A contributes one. Their PDI values sum to 1.5 because
they share a solution.

.. literalinclude:: ../examples/mixed_objectives.py
   :language: python
   :lines: 3-

Verify hypervolume by hand
--------------------------

Run ``python -m examples.hypervolume``. The overlapping unit square should
be counted only once.

.. literalinclude:: ../examples/hypervolume.py
   :language: python
   :lines: 3-

Compare four algorithms over ten trials
----------------------------------------

Run ``python -m examples.full``. This reads the bundled research examples
in ``examples/support_data`` and rewrites ``examples/results/full_trials.csv``.
Each row has two identifiers and 32 scores. The example uses raw units.
If power, latency and cost should carry comparable numerical weight,
normalize every trial against the same pooled limits.

.. literalinclude:: ../examples/full.py
   :language: python
   :lines: 3-
