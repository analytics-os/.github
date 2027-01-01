"""Run from the repo root: python3 .github/scripts/tests/test_check_issue_forms.py"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "check-issue-forms.py")
ROOT = os.path.join(HERE, "..", "..", "..")
CONFIG_FIXTURES = os.path.join(HERE, "fixtures", "config")


def run(folder):
    return subprocess.run([sys.executable, SCRIPT, folder], capture_output=True, text=True)


class ConfigCheckTest(unittest.TestCase):
    def test_each_broken_config_fixture_exits_1(self):
        cases = sorted(os.listdir(CONFIG_FIXTURES))
        self.assertGreaterEqual(len(cases), 5)
        for case in cases:
            with self.subTest(case=case):
                result = run(os.path.join(CONFIG_FIXTURES, case))
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("::error", result.stdout)

    def test_real_issue_template_folder_passes(self):
        result = run(os.path.join(ROOT, ".github", "ISSUE_TEMPLATE"))
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
