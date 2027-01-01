"""Tests for check-issue-forms.py. Run: python3 .github/scripts/test_check_issue_forms.py"""
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-issue-forms.py")
REPO = os.path.dirname(os.path.dirname(HERE))

HEAD = """\
name: Test
description: A test form
body:
"""


def run(form_body):
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "form.yml"), "w", encoding="utf-8") as f:
            f.write(HEAD + textwrap.dedent(form_body))
        return subprocess.run([sys.executable, SCRIPT, folder], capture_output=True, text=True)


class BadOptions(unittest.TestCase):
    def assertRejected(self, form_body, words):
        result = run(form_body)
        self.assertEqual(result.returncode, 1, result.stdout)
        errors = [line for line in result.stdout.splitlines() if line.startswith("::error")]
        self.assertTrue(any(words in line for line in errors), result.stdout)

    def test_dropdown_repeated_option(self):
        self.assertRejected("""\
            - type: dropdown
              attributes:
                label: Quarter
                options: ["2020 Q1", "2020 Q1"]
            """, "is repeated")

    def test_dropdown_number_option(self):
        self.assertRejected("""\
            - type: dropdown
              attributes:
                label: Quarter
                options: ["2020 Q1", 3]
            """, "is not a non-empty string")

    def test_checkboxes_plain_string_option(self):
        self.assertRejected("""\
            - type: checkboxes
              attributes:
                label: Checks
                options: ["just a string"]
            """, "is not a mapping with a label")

    def test_good_options_pass(self):
        result = run("""\
            - type: dropdown
              attributes:
                label: Quarter
                options: ["2020 Q1", "2020 Q2"]
            - type: checkboxes
              attributes:
                label: Checks
                options:
                  - label: Done
            """)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_repo_forms_pass(self):
        folder = os.path.join(REPO, ".github", "ISSUE_TEMPLATE")
        result = subprocess.run([sys.executable, SCRIPT, folder], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
