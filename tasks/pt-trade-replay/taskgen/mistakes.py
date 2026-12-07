"""Checks that no pt-trade-replay case is degenerate: each plausible mistake, another replay rule, changes at least one
case's answer. Run from tasks/pt-trade-replay/verifiers."""

import importlib
import inspect
import re
import sys

sys.path.insert(0, ".")
import replay  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ARGS = {case: eval(f"({re.search(r'expected[(](.*)[)]', inspect.getsource(m)).group(1)})")  # noqa: S307
        for case, m in MODULES.items()}
SOURCE = inspect.getsource(replay.replay)


def patched(*edits):
    """The student's replay with text edits, as a mistaken replay."""
    text = SOURCE
    for old, new in edits:
        if old not in text:
            raise SystemExit(f"edit target missing: {old!r}")
        text = text.replace(old, new)
    space = dict(vars(replay))
    exec(text, space)  # noqa: S102 (the verifier's own replay, edited)
    return space["replay"]


def mistake(name, wrong):
    right = replay.replay
    replay.replay = wrong
    changed = [case for case in CASES if replay.expected(*ARGS[case]) != MODULES[case].EXPECTED]
    replay.replay = right
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


results = [
    mistake("LIFO instead of FIFO", patched(("book[0]", "book[-1]"), ("book.pop(0)", "book.pop()"))),
    mistake("fees taken out of realized profit", patched(("realized += take * (t[\"price\"] - book[0][1])",
                                                          "realized += take * (t[\"price\"] - book[0][1]) - (t[\"fee\"] if left == t[\"qty\"] else 0)"))),
    mistake("trades in file order", patched(("sorted(case[\"trades\"], key=lambda t: (t[\"date\"], t[\"id\"]))", "case[\"trades\"]"))),
    mistake("same-day trades in reverse id order", patched(("key=lambda t: (t[\"date\"], t[\"id\"])", "key=lambda t: (t[\"date\"], [-ord(c) for c in t[\"id\"]])"))),
    mistake("the fee left out of the cash check", patched(("cost = t[\"qty\"] * t[\"price\"] + t[\"fee\"]\n            if cost > cash + 1e-9:",
                                                           "cost = t[\"qty\"] * t[\"price\"] + t[\"fee\"]\n            if cost - t[\"fee\"] > cash + 1e-9:"))),
    mistake("a sale of more than held filled in part", patched(("if t[\"qty\"] > sum(q for q, _ in book):\n                rejected.append(t[\"id\"])\n                continue",
                                                                "if t[\"qty\"] > sum(q for q, _ in book):\n                t = {**t, \"qty\": sum(q for q, _ in book)}\n                if not t[\"qty\"]:\n                    rejected.append(t[\"id\"])\n                    continue"))),
    mistake("bad rows not rejected", patched(("if not row_ok(t):", "if False:"))),
    mistake("duplicate ids not invalid", patched(("if not is_valid(case):", "if case[\"initial_cash\"] <= 0:"))),
    mistake("turnover on the cash at the end", patched(("notional / case[\"initial_cash\"]", "notional / cash"))),
    mistake("cash exposure as cash over starting cash", patched(("cash / (cash + total)", "cash / case[\"initial_cash\"]"))),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
