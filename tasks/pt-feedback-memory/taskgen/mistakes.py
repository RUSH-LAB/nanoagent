"""Checks that no pt-feedback-memory case is degenerate: each plausible mistake, another retrieval rule, changes at
least one case's answer. Run from tasks/pt-feedback-memory/verifiers."""

import importlib
import inspect
import re
import sys
from datetime import datetime, timedelta

sys.path.insert(0, ".")
import memory  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
QUERIES = {}
for case, module in MODULES.items():
    call = re.search(r'expected\((.*)\)\n', inspect.getsource(module)).group(1)
    QUERIES[case] = eval(f"({call})")  # noqa: S307 (the verifier's own literal arguments)


def variant(eligible=None, score=None, key=None):
    def solve(x):
        cutoff = datetime.strptime(x["cutoff"], "%Y-%m-%dT%H:%M:%S%z")
        rows = []
        for r in x["memories"]:
            age = None
            if r["resolved_at"]:
                age = cutoff - datetime.strptime(r["resolved_at"], "%Y-%m-%dT%H:%M:%S%z")
            ok = (eligible or (lambda age, ttl: age is not None and timedelta(0) <= age <= timedelta(days=ttl)))(
                age, x["ttl_days"])
            if not ok:
                continue
            s = (score or (lambda r, x: 4 * (r["profile"] == x["profile"]) + 2 * (r["symbol"] == x["symbol"])
                           + (r["regime"] == x["regime"])))(r, x)
            if s:
                rows.append((r, s))
        rows.sort(key=key or (lambda p: (-p[1], -p[0]["utility"], tuple(-ord(c) for c in p[0]["resolved_at"]), p[0]["id"])))
        return {"hits": [{"id": r["id"], "score": s} for r, s in rows[: x["top_k"]]]}
    return solve


def mistake(name, solve):
    right = memory.solve
    memory.solve = solve
    changed = [case for case in CASES if memory.expected(*QUERIES[case]) != MODULES[case].EXPECTED]
    memory.solve = right
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(variant()(dict(memories=memory.read_memories(c), profile=q[1], symbol=q[2], regime=q[3], cutoff=q[4],
                              ttl_days=q[5], top_k=q[6]))["hits"] == memory.solve(dict(
    memories=memory.read_memories(c), profile=q[1], symbol=q[2], regime=q[3], cutoff=q[4], ttl_days=q[5],
    top_k=q[6]))["hits"] for c, q in QUERIES.items())
results = [
    mistake("unresolved memories kept", variant(eligible=lambda age, ttl: age is None or timedelta(0) <= age <= timedelta(days=ttl))),
    mistake("memories resolved after the cutoff kept", variant(eligible=lambda age, ttl: age is not None and age <= timedelta(days=ttl))),
    mistake("expired memories kept", variant(eligible=lambda age, ttl: age is not None and age >= timedelta(0))),
    mistake("exactly TTL days old read as expired", variant(eligible=lambda age, ttl: age is not None and timedelta(0) <= age < timedelta(days=ttl))),
    mistake("resolved exactly at the cutoff left out", variant(eligible=lambda age, ttl: age is not None and timedelta(0) < age <= timedelta(days=ttl))),
    mistake("the TTL counted in whole days from the date", variant(eligible=lambda age, ttl: age is not None and age >= timedelta(0) and age.days <= ttl)),
    mistake("equal weights for profile, symbol and regime", variant(score=lambda r, x: sum(r[k] == x[k] for k in ("profile", "symbol", "regime")))),
    mistake("ties on utility broken by oldest resolution first", variant(key=lambda p: (-p[1], -p[0]["utility"], p[0]["resolved_at"], p[0]["id"]))),
    mistake("full ties broken by id Z to A", variant(key=lambda p: (-p[1], -p[0]["utility"], tuple(-ord(c) for c in p[0]["resolved_at"]), tuple(-ord(c) for c in p[0]["id"])))),
    mistake("utility ignored in the ranking", variant(key=lambda p: (-p[1], tuple(-ord(c) for c in p[0]["resolved_at"]), p[0]["id"]))),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
