"""Exercise the examples embedded in the user guide from a source checkout."""

import math
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@unittest.skipUnless((EXAMPLES / "full.py").exists(),
                     "Example data is distributed in the repository only")
class ExampleTests(unittest.TestCase):
    def test_tutorial_outputs(self):
        # Resolve scripts by file so the same tests work outside the repository
        # against an installed wheel, which intentionally excludes examples.
        for script, expected in [("quickstart.py", "Non-dominated fraction: 0.75"),
                                 ("mixed_objectives.py", "'HAR': 1.0"), ("hypervolume.py", "HAR: 0.75")]:
            with self.subTest(script=script), redirect_stdout(StringIO()) as output:
                run_path(str(EXAMPLES / script), run_name="__main__")
                self.assertIn(expected, output.getvalue())

    def test_all_trials_without_writing_files(self):
        full = run_path(str(EXAMPLES / "full.py"))
        rows = list(full["evaluate"](list(full["load_trials"]())))
        self.assertEqual(len({(r["Model"], r["Trial"]) for r in rows}), 40)
        for row in rows:
            # There are two identifiers in addition to the 32 default indicators.
            self.assertEqual(len(row), 34)
            self.assertTrue(all(math.isfinite(v) for k, v in row.items() if k != "Model"))
            self.assertLessEqual(row["HAR"], 1 + 1e-12)
