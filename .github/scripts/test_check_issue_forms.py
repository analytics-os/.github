#!/usr/bin/env python3
"""Tests for check-issue-forms.py. Run: python3 .github/scripts/test_check_issue_forms.py"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("check_issue_forms", os.path.join(HERE, "check-issue-forms.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

GOOD = """name: Feature
description: Ask for a feature
type: Feature
labels: [needs-triage]
body:
  - type: textarea
    id: what
    attributes:
      label: What
    validations:
      required: true
"""


def run_on(text):
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "form.yml"), "w", encoding="utf-8") as f:
            f.write(text)
        out = io.StringIO()
        argv = sys.argv
        sys.argv = ["check-issue-forms.py", folder]
        try:
            with contextlib.redirect_stdout(out):
                code = checker.main()
        finally:
            sys.argv = argv
        return code, out.getvalue()


class RequiredTypeLabelsTest(unittest.TestCase):
    def assert_fails(self, text, words):
        code, out = run_on(text)
        self.assertEqual(code, 1, out)
        self.assertIn("::error", out)
        self.assertIn(words, out)

    def test_good_form_passes(self):
        code, out = run_on(GOOD)
        self.assertEqual(code, 0, out)

    def test_required_yes_fails(self):
        self.assert_fails(GOOD.replace("required: true", 'required: "yes"'), "validations.required")

    def test_unknown_type_fails(self):
        self.assert_fails(GOOD.replace("type: Feature", "type: Nonexistent"), "'type'")

    def test_labels_string_fails(self):
        self.assert_fails(GOOD.replace("labels: [needs-triage]", "labels: needs-triage"), "'labels'")

    def test_real_forms_pass(self):
        folder = os.path.join(HERE, "..", "ISSUE_TEMPLATE")
        out = io.StringIO()
        argv = sys.argv
        sys.argv = ["check-issue-forms.py", folder]
        try:
            with contextlib.redirect_stdout(out):
                code = checker.main()
        finally:
            sys.argv = argv
        self.assertEqual(code, 0, out.getvalue())


if __name__ == "__main__":
    unittest.main()
