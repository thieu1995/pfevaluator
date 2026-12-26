"""Exercise the examples embedded in the user guide from a source checkout."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import math
import unittest


@unittest.skipUnless((Path(__file__).resolve().parents[1] / "examples/full.py").exists(),
                     "Example data is distributed in the repository only")
class ExampleTests(unittest.TestCase):
    def test_tutorial_outputs(self):
        from examples import hypervolume, mixed_objectives, quickstart

        for example, expected in [(quickstart, "Non-dominated fraction: 0.75"),
                                  (mixed_objectives, "'HAR': 1.0"), (hypervolume, "HAR: 0.75")]:
            with self.subTest(example=example.__name__), redirect_stdout(StringIO()) as output:
                example.main()
                self.assertIn(expected, output.getvalue())

    def test_all_trials_without_writing_files(self):
        from examples.full import load_trials, evaluate

        rows = list(evaluate(list(load_trials())))
        self.assertEqual(len({(r["Model"], r["Trial"]) for r in rows}), 40)
        for row in rows:
            # There are two identifiers in addition to the 20 indicators.
            self.assertEqual(len(row), 22)
            self.assertTrue(all(math.isfinite(v) for k, v in row.items() if k != "Model"))
            self.assertLessEqual(row["HAR"], 1 + 1e-12)
