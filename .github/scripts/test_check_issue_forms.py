"""Tests for check-issue-forms.py. Run: python3 .github/scripts/test_check_issue_forms.py"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-issue-forms.py")
spec = importlib.util.spec_from_file_location("check_issue_forms", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def form(*fields):
    return {"name": "N", "description": "D", "body": list(fields)}


def field(label, id_=None):
    item = {"type": "input", "attributes": {"label": label}}
    if id_ is not None:
        item["id"] = id_
    return item


DUPLICATE_LABEL = """name: N
description: D
body:
  - type: input
    attributes:
      label: Summary
  - type: textarea
    attributes:
      label: Summary
"""

BAD_ID = """name: N
description: D
body:
  - type: input
    id: has space
    attributes:
      label: Summary
"""


class CheckFormTest(unittest.TestCase):
    def test_duplicate_label_and_invalid_id_are_rejected(self):
        self.assertEqual(checker.check_form("f", form(field("A", "a"), field("B", "b-2_C"))), [])
        errs = checker.check_form("f", form(field("Summary"), field("Summary")))
        self.assertEqual(errs, ["body[1]: duplicate label 'Summary'"])
        for bad in ("has space", "dot.id", "", 5, "a\n"):
            errs = checker.check_form("f", form(field("A", bad)))
            self.assertEqual(len(errs), 1, (bad, errs))
            self.assertIn("may only hold letters, digits", errs[0])
        errs = checker.check_form("f", form(field("A", "x"), field("B", "x")))
        self.assertEqual(errs, ["body[1]: duplicate id 'x'"])
        for text in (DUPLICATE_LABEL, BAD_ID):
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, "form.yml"), "w") as f:
                    f.write(text)
                run = subprocess.run([sys.executable, SCRIPT, d], capture_output=True, text=True)
                self.assertEqual(run.returncode, 1)
                self.assertIn("::error file=", run.stdout)


if __name__ == "__main__":
    unittest.main()
