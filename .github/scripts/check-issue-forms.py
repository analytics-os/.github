#!/usr/bin/env python3
"""Check every issue form in .github/ISSUE_TEMPLATE parses and has the keys GitHub needs.

GitHub drops a malformed form from the issue chooser without any warning, so this
fails loudly instead. It also fails when a Target quarter dropdown (id: quarter) has
gone stale: its options must be eight consecutive quarters, the first not before the
current quarter, then "Later". Set CHECK_TODAY=YYYY-MM-DD to check as of another day.
Usage: python3 .github/scripts/check-issue-forms.py [dir]
"""
import datetime
import glob
import os
import re
import sys

import yaml

FIELD_TYPES = {"markdown", "textarea", "input", "dropdown", "checkboxes"}
QUARTER_COUNT = 8
QUARTER_RE = re.compile(r"^(\d{4}) Q([1-4])$")


def today():
    value = os.environ.get("CHECK_TODAY")
    return datetime.date.fromisoformat(value) if value else datetime.date.today()


def quarter_number(year, q):
    return year * 4 + q - 1


def quarter_label(n):
    return f"{n // 4} Q{n % 4 + 1}"


def check_quarters(where, options, day):
    """Target quarter options: eight consecutive quarters, the first not yet past, then Later."""
    options = [str(o) for o in options]
    current = quarter_number(day.year, (day.month - 1) // 3 + 1)
    errors = []
    if not options or options[-1] != "Later":
        errors.append(f"{where}: Target quarter options must end with 'Later'")
    quarters = options[:-1] if options and options[-1] == "Later" else options
    matches = [QUARTER_RE.match(o) for o in quarters]
    bad = [o for o, m in zip(quarters, matches) if m is None]
    if bad:
        errors.append(f"{where}: Target quarter options {bad} are not 'YYYY QN'")
    else:
        nums = [quarter_number(int(m.group(1)), int(m.group(2))) for m in matches]
        if len(nums) != QUARTER_COUNT or any(b - a != 1 for a, b in zip(nums, nums[1:])):
            errors.append(f"{where}: Target quarter needs {QUARTER_COUNT} consecutive quarters before 'Later'")
        if nums and nums[0] < current:
            errors.append(f"{where}: Target quarter starts at {quarters[0]}, already past on {day.isoformat()}")
    if errors:
        expected = [quarter_label(current + i) for i in range(QUARTER_COUNT)] + ["Later"]
        errors.append(f"{where}: roll Target quarter forward to: {', '.join(expected)}")
    return errors


def check_form(path, form, day=None):
    errors = []
    if not isinstance(form, dict):
        return ["top level is not a mapping"]
    for key in ("name", "description"):
        if not isinstance(form.get(key), str) or not form[key].strip():
            errors.append(f"'{key}' is missing or not a non-empty string")
    body = form.get("body")
    if not isinstance(body, list) or not body:
        return errors + ["'body' is missing or not a non-empty list"]
    ids = set()
    has_field = False
    for i, item in enumerate(body):
        where = f"body[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{where} is not a mapping")
            continue
        kind = item.get("type")
        if kind not in FIELD_TYPES:
            errors.append(f"{where}: type {kind!r} is not one of {sorted(FIELD_TYPES)}")
            continue
        attrs = item.get("attributes")
        if not isinstance(attrs, dict):
            errors.append(f"{where}: 'attributes' is missing or not a mapping")
            continue
        if kind == "markdown":
            if not isinstance(attrs.get("value"), str) or not attrs["value"].strip():
                errors.append(f"{where}: markdown needs attributes.value")
            continue
        has_field = True
        if not isinstance(attrs.get("label"), str) or not attrs["label"].strip():
            errors.append(f"{where}: {kind} needs attributes.label")
        if kind in ("dropdown", "checkboxes"):
            opts = attrs.get("options")
            if not isinstance(opts, list) or not opts:
                errors.append(f"{where}: {kind} needs a non-empty attributes.options list")
            elif kind == "dropdown" and item.get("id") == "quarter":
                errors += check_quarters(where, opts, day or today())
        item_id = item.get("id")
        if item_id is not None:
            if item_id in ids:
                errors.append(f"{where}: duplicate id {item_id!r}")
            ids.add(item_id)
    if not has_field:
        errors.append("'body' has no input field (only markdown)")
    return errors


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else ".github/ISSUE_TEMPLATE"
    paths = sorted(glob.glob(os.path.join(folder, "*.yml")) + glob.glob(os.path.join(folder, "*.yaml")))
    failed = 0
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                doc = yaml.safe_load(f)
        except yaml.YAMLError as e:
            print(f"::error file={path}::YAML does not parse: {e}")
            failed += 1
            continue
        if os.path.basename(path) in ("config.yml", "config.yaml"):
            errors = [] if isinstance(doc, dict) else ["top level is not a mapping"]
        else:
            errors = check_form(path, doc)
        for err in errors:
            print(f"::error file={path}::{err}")
        failed += bool(errors)
        if not errors:
            print(f"ok   {path}")
    print(f"{len(paths) - failed} ok, {failed} failed")
    return 1 if failed or not paths else 0


if __name__ == "__main__":
    sys.exit(main())
