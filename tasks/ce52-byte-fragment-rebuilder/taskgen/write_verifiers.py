"""Writes ce52-byte-fragment-rebuilder's five verifiers. Run from the worktree."""

from pathlib import Path

FOLDER = Path.cwd() / "tasks/ce52-byte-fragment-rebuilder/verifiers"
CASES = {
    "001": ("orders_2025.csv", "a cut-short part whose tail a retry covers: complete"),
    "002": ("sensor_log_march.csv", "a cut-short part and a range never fetched: incomplete"),
    "003": ("inventory_export.csv", "the server's copy changed mid-download, and a range is missing: conflict"),
    "004": ("survey_responses.csv", "three parts overlap, one of them corrupted: conflict"),
    "005": ("access_2025-11-30.log", "an empty part and its retry, and a last part short of the end: incomplete"),
}

for case, (name, doc) in CASES.items():
    (FOLDER / f"verifier_{case}.py").write_text(
        f'''"""Use case {case} of ce52-byte-fragment-rebuilder: {doc}."""

import download

NAME = "{name}"
EXPECTED = download.expected_result("{case}", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME)
''',
        encoding="utf-8",
    )
