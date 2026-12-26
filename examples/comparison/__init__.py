"""Illustrative lossless compression settings, not measured codec benchmarks."""

import numpy as np

from pfevaluator import find_reference_front

# One input file, one machine. Minimize compressed size (KiB) and encode time (ms).
A = np.array([[2, 9], [4, 6], [6, 4], [9, 2]], dtype=float)
B = np.array([[2, 8], [4, 6], [5, 5], [7, 3], [9, 1]], dtype=float)
POINT = np.array([10.0, 10.0])
# Use a canonical order so that every implementation receives identical rows.
REFERENCE = np.array(sorted(map(tuple, find_reference_front(np.vstack((A, B))))))
