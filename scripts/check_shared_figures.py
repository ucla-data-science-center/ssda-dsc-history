#!/usr/bin/env python3
"""Check that figures the history shares with the research site still match.

Reads shared-figures.yml, fetches _variables.yml from dsc-stats-reports (main),
takes the first number in each value ("~1,390" gives "1,390", "$1.85M" gives
"$1.85M"), and requires that number to appear in history.qmd or
history-companion.qmd. A change on the research site that the history has not
followed shows up here. It does not catch a history number that was never in
_variables.yml.

Network required. Exit code 1 if any figure is missing.
"""
import re
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
URL = "https://raw.githubusercontent.com/ucla-data-science-center/dsc-stats-reports/main/_variables.yml"
TOKEN = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:M|K)?")


def lookup(tree, path):
    for part in path.split("."):
        tree = tree[part]
    return str(tree)


def main():
    keys = yaml.safe_load((ROOT / "shared-figures.yml").read_text())["keys"]
    variables = yaml.safe_load(urllib.request.urlopen(URL, timeout=30).read())
    text = "".join((ROOT / f).read_text() for f in ("history.qmd", "history-companion.qmd"))
    bad = 0
    for key in keys:
        try:
            value = lookup(variables, key)
        except KeyError:
            print(f"PROBLEM: {key} is no longer in the research site's _variables.yml")
            bad += 1
            continue
        m = TOKEN.search(value)
        token = m.group(0) if m else value
        if token not in text:
            print(f"PROBLEM: {key} = '{value}', and '{token}' is not in the history")
            bad += 1
        else:
            print(f"ok: {key} = '{value}' ({text.count(token)} use(s))")
    print(f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
