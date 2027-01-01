#!/usr/bin/env python3
"""Check every issue template in .github/ISSUE_TEMPLATE parses and has the keys GitHub needs.

Forms (*.yml) need name, description and body. Markdown templates (*.md) need a
front matter block (between --- lines) that parses as YAML, with non-empty name
and about, a type among the organization's issue types and labels as a list.
GitHub drops a malformed template from the issue chooser without any warning, so
this fails loudly instead. Usage: python3 .github/scripts/check-issue-forms.py [dir]
"""
import glob
import os
import sys

import yaml

FIELD_TYPES = {"markdown", "textarea", "input", "dropdown", "checkboxes"}
# The organization's issue types (README: Initiative > Epic > Feature / Task / Bug).
ISSUE_TYPES = {"Initiative", "Epic", "Feature", "Task", "Bug"}


def read_front_matter(text):
    """Return the YAML text between the opening and closing --- lines, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "\n".join(lines[1:i])
    return None


def check_markdown(path, meta):
    if not isinstance(meta, dict):
        return ["front matter is not a mapping"]
    errors = []
    for key in ("name", "about"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            errors.append(f"'{key}' is missing or not a non-empty string")
    if "type" in meta and meta["type"] not in ISSUE_TYPES:
        errors.append(f"type {meta['type']!r} is not one of {sorted(ISSUE_TYPES)}")
    if "labels" in meta and not isinstance(meta["labels"], list):
        errors.append("'labels' is not a list")
    return errors


def check_form(path, form):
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
    paths = sorted(
        glob.glob(os.path.join(folder, "*.yml"))
        + glob.glob(os.path.join(folder, "*.yaml"))
        + glob.glob(os.path.join(folder, "*.md"))
    )
    failed = 0
    for path in paths:
        is_markdown = path.endswith(".md")
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if is_markdown:
                text = read_front_matter(text)
                if text is None:
                    print(f"::error file={path}::no front matter between --- lines")
                    failed += 1
                    continue
            doc = yaml.safe_load(text)
        except yaml.YAMLError as e:
            print(f"::error file={path}::YAML does not parse: {e}")
            failed += 1
            continue
        if is_markdown:
            errors = check_markdown(path, doc)
        elif os.path.basename(path) in ("config.yml", "config.yaml"):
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
