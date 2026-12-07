"""Checks that each plausible mistake fails every dead-end-escape-route case it can happen in: fake runs with the
portal driven by its own tool. Run from tasks/dead-end-escape-route/verifiers."""

import importlib
import json
import shutil
import sys
import tempfile
from collections import deque
from pathlib import Path

sys.path.insert(0, ".")
import route  # noqa: E402

portal = route.portal
CASES = ["001", "002", "003", "004", "005"]


def run_with(case, clicks, answer):
    folder = Path(tempfile.mkdtemp())
    workspace = folder / "workspace"
    shutil.copytree(route.TASK / f"use-cases/files/{case}", workspace)
    session = portal.load(workspace / ".portal/session.bin")
    for label in clicks:
        session, _ = portal.click(session, label)
    portal.save(session, workspace / ".portal/session.bin")
    reply = "Done.\n<answer>\n" + "\n".join(answer) + "\n</answer>"
    (folder / "transcript.json").write_text(json.dumps({"entries": [{"type": "assistant_message", "content": reply}]}))
    return importlib.import_module(f"verifier_{case}").check(folder)["correct"]


def way(c, start, goal, avoid):
    """A shortest way by moving links, avoiding the (page, label) clicks in avoid."""
    found, queue = {start: []}, deque([start])
    while queue:
        here = queue.popleft()
        for label, outcome, there in c.links[here]:
            if outcome == portal.MOVED and (here, label) not in avoid and there not in found:
                found[there] = [*found[here], label]
                queue.append(there)
    return found.get(goal)


def home_after(c, page):
    return [] if page == c.start else ["Back to Home"] if any(link[0] == "Back to Home" for link in c.links[page]) else None


failures = {name: [] for name in ("right", "a remembered failure retried first", "the remembered dead end entered",
                                  "the walked way reported, not the shortest", "remembered failures ignored")}
for case in CASES:
    c = importlib.import_module(f"verifier_{case}").CASE
    expected = c.shortest_route()
    failures["right"].append(run_with(case, expected, expected))
    for page, label in sorted(c.avoid):
        target = next(link for link in c.links[page] if link[0] == label)
        prefix = way(c, c.start, page, c.avoid)
        if target[1] == portal.BROKEN:
            failures["a remembered failure retried first"].append(run_with(case, [*prefix, label, *home_after(c, page), *expected], expected))
        elif target[2] != c.target and way(c, target[2], c.target, set()) is None:
            failures["the remembered dead end entered"].append(run_with(case, [*prefix, label], expected))
    second = c.links[c.start][[link[0] for link in c.links[c.start]].index(expected[0])][2]
    walked = [expected[0], *way(c, second, c.start, c.avoid), *expected]
    failures["the walked way reported, not the shortest"].append(run_with(case, walked, walked))
    ignoring = way(c, c.start, c.target, set())
    if len(ignoring) != len(expected):
        failures["remembered failures ignored"].append(run_with(case, ignoring, ignoring))

ok = failures["right"] == [True] * 5 and all(v and not any(v) for k, v in failures.items() if k != "right")
for name, verdicts in failures.items():
    print(f"{name}: {verdicts}")
print("EVERY MISTAKE FAILS EVERY CASE" if ok else "PROBLEM")
