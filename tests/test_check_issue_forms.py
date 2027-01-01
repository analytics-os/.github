"""Tests for .github/scripts/check-issue-forms.py. Run: python3 -m unittest tests/test_check_issue_forms.py"""
import datetime
import importlib.util
import pathlib
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_issue_forms", ROOT / ".github/scripts/check-issue-forms.py")
cif = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cif)

APRIL_2027 = datetime.date(2027, 4, 1)
FROM_Q2 = ["2027 Q2", "2027 Q3", "2027 Q4", "2028 Q1", "2028 Q2", "2028 Q3", "2028 Q4", "2029 Q1", "Later"]


def initiative_form():
    return yaml.safe_load((ROOT / ".github/ISSUE_TEMPLATE/initiative.yml").read_text(encoding="utf-8"))


def with_quarters(form, options):
    for item in form["body"]:
        if item.get("id") == "quarter":
            item["attributes"]["options"] = options
    return form


class TargetQuarterTest(unittest.TestCase):
    def test_initiative_form_on_2027_04_01(self):
        # Written when the file starts at 2027 Q1, which is past on 1 April 2027.
        errors = cif.check_form("initiative.yml", with_quarters(initiative_form(), ["2027 Q1"] + FROM_Q2[:7] + ["Later"]), APRIL_2027)
        self.assertTrue(any("already past" in e for e in errors), errors)
        self.assertEqual(cif.check_form("initiative.yml", with_quarters(initiative_form(), FROM_Q2), APRIL_2027), [])

    def test_list_must_end_with_later(self):
        errors = cif.check_quarters("q", FROM_Q2[:-1] + ["2029 Q2"], APRIL_2027)
        self.assertTrue(any("end with 'Later'" in e for e in errors), errors)

    def test_list_must_hold_eight_consecutive_quarters(self):
        seven = cif.check_quarters("q", FROM_Q2[:7] + ["Later"], APRIL_2027)
        self.assertTrue(any("8 consecutive" in e for e in seven), seven)
        gap = cif.check_quarters("q", FROM_Q2[:3] + ["2028 Q2"] + FROM_Q2[4:], APRIL_2027)
        self.assertTrue(any("8 consecutive" in e for e in gap), gap)


if __name__ == "__main__":
    unittest.main()
