# Analytics OS — organization profile and GitHub defaults

Organization profile for Analytics OS, with default issue templates and pull request template for every [analytics-os](https://github.com/analytics-os) repository without its own.

## Overview

The special `.github` repository of the [analytics-os](https://github.com/analytics-os) organization. GitHub reads it in two ways:

- `profile/README.md` is shown on the organization's page at https://github.com/analytics-os. Edit it to change that page.
- Files under `.github/` and `SECURITY.md` are the **defaults** for every repository in the organization that has no files of its own: issue templates, the pull request template and the security policy.

## Features

- Organization profile (`profile/README.md`).
- Default issue templates, each setting an organization issue type (Initiative > Epic > Feature / Task / Bug):
  - **Bug** (type Bug), **Work item** and **Decision needed** (type Task): Markdown templates.
  - **Feature request** (type Feature), **Epic** and **Initiative**: issue forms (YAML). Each starts with a required plain-English Summary and ends with optional Technical details.
- Issue chooser links (`config.yml`): Caldrion ventures (https://ventures.caldrion.com). Blank issues are allowed.
- Default pull request template (`.github/pull_request_template.md`).
- Organization security policy (`SECURITY.md`), the default for every repository without its own.

## Tech stack

Markdown, Markdown issue templates and GitHub issue-form YAML. No build or runtime.

## Repository structure

```
profile/README.md                           the organization profile shown on github.com/analytics-os
.github/ISSUE_TEMPLATE/bug.md               Bug template (type Bug)
.github/ISSUE_TEMPLATE/config.yml           issue chooser: blank issues allowed; contact links
.github/ISSUE_TEMPLATE/decision-needed.md   Decision needed template (type Task)
.github/ISSUE_TEMPLATE/epic.yml             Epic form (type Epic)
.github/ISSUE_TEMPLATE/feature.yml          Feature request form (type Feature)
.github/ISSUE_TEMPLATE/initiative.yml       Initiative form (type Initiative)
.github/ISSUE_TEMPLATE/work-item.md         Work item template (type Task)
.github/pull_request_template.md            default pull request template
.github/scripts/check-issue-forms.py        checks every issue form (run by .github/workflows/check.yml)
.github/scripts/test_check_issue_forms.py   tests for that checker, with fixtures in .github/scripts/fixtures/
README.md                                   this file
SECURITY.md                                 organization security policy (the default for every repository)
```

## Getting started

Prerequisites: write access to `analytics-os/.github` and the GitHub CLI (`gh`) or a browser.

```sh
gh repo clone analytics-os/.github
cd .github
# edit profile/README.md or a file under .github/, then open a pull request
```

There is nothing to install or build. No environment variables or secrets.

To run the checks the Check workflow runs (Python 3 with PyYAML):

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py'
python3 .github/scripts/check-issue-forms.py
```

## Deployment

Changes take effect as soon as they reach `main`: the profile on https://github.com/analytics-os updates at once, and the default templates apply to every repository without its own. This repository must stay **public** for GitHub to use it and show the profile. A repository with its own `.github/ISSUE_TEMPLATE/` folder or pull request template uses those instead.

## Related repositories

- [All analytics-os repositories](https://github.com/orgs/analytics-os/repositories) (the profile describes them).
- `analytics-os/.github-private` (private): the members-only organization profile.

## Security

To report a vulnerability, follow the [security policy](SECURITY.md) rather than opening a public issue.

## License / ownership

Proprietary — © Caldrion LLC. All rights reserved.

<!-- factory:current-work -->

## Current work

What Moraph Factory's agents are working on in this repository, refreshed automatically (2026-12-25). Each issue holds the detail.

Nothing is in progress right now.

<!-- /factory:current-work -->
