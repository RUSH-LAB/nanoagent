"""Writes browsing-retry-auditor's five verifiers. Run from the worktree."""

from pathlib import Path

FOLDER = Path.cwd() / "tasks/browsing-retry-auditor/verifiers"
CASES = {
    "001": ("a full overnight run's JSON Lines trace", "jsonl_events", "run-2025-11-28.jsonl"),
    "002": ("a run's plain text log, some links with fragments and referrer parameters", "text_events", "shopper.log"),
    "003": ("a run that crashed after a few steps: failures, but nothing retried", "jsonl_events", "run-2025-11-28-0915.jsonl"),
    "004": ("the test dashboard's CSV export of a run", "csv_events", "run_4471_export.csv"),
    "005": ("a trace where one page appears with and without a parameter that matters", "jsonl_events", "trace.jsonl"),
}

for case, (doc, reader, name) in CASES.items():
    (FOLDER / f"verifier_{case}.py").write_text(
        f'''"""Use case {case} of browsing-retry-auditor: {doc}."""

import audit

EXPECTED = audit.answer(audit.{reader}(audit.CASES / "files/{case}/{name}"))


def check(run):
    return audit.check(run, EXPECTED)
''',
        encoding="utf-8",
    )
