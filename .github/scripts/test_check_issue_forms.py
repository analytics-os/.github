"""Tests for check-issue-forms.py: each rule must fail its bad fixture, so the check cannot pass everything.

Run: python3 -m unittest discover -s .github/scripts -p 'test_*.py'
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-issue-forms.py")
FIXTURES = os.path.join(HERE, "fixtures")
REPO_FORMS = os.path.join(HERE, "..", "ISSUE_TEMPLATE")

_spec = importlib.util.spec_from_file_location("check_issue_forms", SCRIPT)
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)

# Each bad fixture and a piece of the error it must produce.
BAD = {
    "missing-name.yml": "'name' is missing",
    "missing-description.yml": "'description' is missing",
    "empty-body.yml": "'body' is missing or not a non-empty list",
    "unknown-type.yml": "type 'textbox' is not one of",
    "missing-label.yml": "input needs attributes.label",
    "empty-options.yml": "dropdown needs a non-empty attributes.options list",
    "duplicate-id.yml": "duplicate id 'summary'",
    "markdown-only.yml": "has no input field (only markdown)",
    "does-not-parse.yml": "YAML does not parse",
}


def run_checker(folder):
    proc = subprocess.run(
        [sys.executable, SCRIPT, folder], capture_output=True, text=True, check=False
    )
    return proc.returncode, proc.stdout + proc.stderr


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


class CheckFormTest(unittest.TestCase):
    def test_good_form_has_no_errors(self):
        path = os.path.join(FIXTURES, "good", "form.yml")
        self.assertEqual(checker.check_form(path, load(path)), [])

    def test_each_bad_form_reports_its_error(self):
        for name, expected in BAD.items():
            if name == "does-not-parse.yml":
                continue
            with self.subTest(fixture=name):
                path = os.path.join(FIXTURES, "bad", name)
                errors = checker.check_form(path, load(path))
                self.assertTrue(
                    any(expected in e for e in errors), f"{name}: {expected!r} not in {errors}"
                )

    def test_non_mapping_top_level(self):
        self.assertEqual(checker.check_form("x.yml", ["a"]), ["top level is not a mapping"])

    def test_every_bad_fixture_is_covered(self):
        self.assertEqual(sorted(os.listdir(os.path.join(FIXTURES, "bad"))), sorted(BAD))


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_good_folder_exits_0(self):
        code, out = run_checker(os.path.join(FIXTURES, "good"))
        self.assertEqual(code, 0, out)
        self.assertIn("2 ok, 0 failed", out)

    def test_each_bad_form_alone_exits_1(self):
        for name, expected in BAD.items():
            with self.subTest(fixture=name):
                folder = os.path.join(self.tmp, name)
                os.mkdir(folder)
                shutil.copy(os.path.join(FIXTURES, "bad", name), folder)
                code, out = run_checker(folder)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)
                self.assertIn("0 ok, 1 failed", out)

    def test_yaml_extension_is_checked(self):
        shutil.copy(
            os.path.join(FIXTURES, "bad", "missing-name.yml"),
            os.path.join(self.tmp, "form.yaml"),
        )
        code, out = run_checker(self.tmp)
        self.assertEqual(code, 1, out)

    def test_bad_form_among_good_ones_fails_the_run(self):
        for name in os.listdir(os.path.join(FIXTURES, "good")):
            shutil.copy(os.path.join(FIXTURES, "good", name), self.tmp)
        shutil.copy(os.path.join(FIXTURES, "bad", "duplicate-id.yml"), self.tmp)
        code, out = run_checker(self.tmp)
        self.assertEqual(code, 1, out)
        self.assertIn("2 ok, 1 failed", out)

    def test_empty_folder_exits_1(self):
        code, out = run_checker(self.tmp)
        self.assertEqual(code, 1, out)
        self.assertIn("0 ok, 0 failed", out)

    def test_config_must_be_a_mapping(self):
        with open(os.path.join(self.tmp, "config.yml"), "w", encoding="utf-8") as f:
            f.write("- just a list\n")
        code, out = run_checker(self.tmp)
        self.assertEqual(code, 1, out)

    def test_repository_forms_pass(self):
        code, out = run_checker(REPO_FORMS)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
