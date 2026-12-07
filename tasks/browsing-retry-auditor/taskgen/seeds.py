"""Seed search for browsing-retry-auditor: a crashed run with failures but no retry (003), and a log where dropping
every parameter merges pairs (005). Run from the worktree."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tasks/browsing-retry-auditor/verifiers"))
from contract import Outcome  # noqa: E402
from log import build_log, canonical_state, retries  # noqa: E402

for seed in range(100, 400):
    events = build_log(seed)
    found = None
    for n in range(28, 46):
        head = events[:n]
        fails = [e for e in head if e.outcome is Outcome.FAIL]
        if len(fails) >= 3 and not retries(head) and head[-1].outcome is Outcome.FAIL:
            found = n
            break
    if found:
        print("003 candidate", seed, found)
        break
for seed in range(100, 400):
    events = build_log(seed)
    found = retries(events)
    paths = {}
    for e in events:
        state = canonical_state(e.url)
        paths.setdefault(state.split("?")[0], set()).add(state)
    multi = sum(len(v) > 1 for v in paths.values())
    if 3 <= len(found) <= 6 and multi >= 2 and any(c >= 3 for *_, c in found):
        print("005 candidate", seed, len(events), found)
        break
