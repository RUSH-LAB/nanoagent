"""Writes browsing-retry-auditor's five use-case JSON files. Run from the worktree."""

import json
from pathlib import Path

TASK = Path.cwd() / "tasks/browsing-retry-auditor"
CASES = {
    "001": (
        "Our shopping agent ran against staging overnight and its trace is attached. Which actions did it "
        "retry after they had failed, and how many times each?",
        "run-2025-11-28.jsonl",
    ),
    "002": (
        "Can you go through shopper.log for me? I want to know where the agent kept retrying things after they failed, "
        "and how many extra attempts each one got.",
        "shopper.log",
    ),
    "003": (
        "This morning's run died after a few minutes, the trace is attached. Before I kick it off again: "
        "did the agent retry anything that had failed? If so, what, and how many times?",
        "run-2025-11-28-0915.jsonl",
    ),
    "004": (
        "I exported the steps of run 4471 from our test dashboard, attached. Which actions got retried after "
        "a failure, and how often?",
        "run_4471_export.csv",
    ),
    "005": (
        "hey, trace.jsonl is from the shopper agent's last run. we added retry logic last week and I want to see what it "
        "actually did. for every action it retried after a failure, how many more attempts did it make?",
        "trace.jsonl",
    ),
}

for case, (prompt, name) in CASES.items():
    data = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
