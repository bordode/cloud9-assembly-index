"""Every tests/test_*.py file must contribute at least one collected test.

The CI runner is: python -m unittest discover -s tests -v.
Bare module-level test functions import successfully but are invisible to
unittest discovery. This guard checks that every test file contributes
at least one collected case. Import failures are separately reported by
the test run as _FailedTest cases.
"""

import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent


class EveryTestFileIsCollectedTests(unittest.TestCase):
    def test_each_test_file_contributes_at_least_one_test(self):
        loader = unittest.TestLoader()
        silent = []
        for path in sorted(TESTS.glob("test_*.py")):
            suite = loader.discover(
                str(TESTS),
                pattern=path.name,
                top_level_dir=str(TESTS),
            )
            if suite.countTestCases() == 0:
                silent.append(path.name)
        self.assertEqual(
            silent,
            [],
            "test files unittest collects nothing from: " + ", ".join(silent),
        )


if __name__ == "__main__":
    unittest.main()
