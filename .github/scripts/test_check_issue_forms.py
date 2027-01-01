#!/usr/bin/env python3
"""Tests for check-issue-forms.py. Run: python3 .github/scripts/test_check_issue_forms.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-issue-forms.py")
TEMPLATES = os.path.join(HERE, "..", "ISSUE_TEMPLATE")


def run(folder):
    return subprocess.run([sys.executable, SCRIPT, folder], capture_output=True, text=True)


class MarkdownFrontMatter(unittest.TestCase):
    def check_fixture(self, text):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "bug.md"), "w", encoding="utf-8") as f:
                f.write(text)
            return run(d)

    def test_broken_yaml_fails(self):
        result = self.check_fixture("---\nname: [broken\nabout: x\n---\nbody\n")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("YAML does not parse", result.stdout)

    def test_bad_type_and_labels_fail(self):
        result = self.check_fixture("---\nname: Bug\nabout: x\ntype: Bugg\nlabels: needs-triage\n---\n")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("type 'Bugg'", result.stdout)
        self.assertIn("'labels' is not a list", result.stdout)

    def test_missing_front_matter_fails(self):
        result = self.check_fixture("# no front matter\n")
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_real_templates_pass(self):
        result = run(TEMPLATES)
        self.assertEqual(result.returncode, 0, result.stdout)
        for name in ("bug.md", "work-item.md", "decision-needed.md"):
            self.assertRegex(result.stdout, rf"ok +\S*{name}")


if __name__ == "__main__":
    unittest.main()
