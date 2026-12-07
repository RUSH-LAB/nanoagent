"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/context-trimmer/verifiers && python3 ../taskgen/mutants.py
"""

import sys
from pathlib import Path

sys.path.insert(0, ".")
from trimming import conversation, lines  # noqa: E402

CASES = {"001": (["session-0412.jsonl"], 1500), "002": (["session-0977.jsonl"], 500), "003": (["session-1150.jsonl"], 500),
         "004": (["logs/session-2001.jsonl", "logs/session-2002.jsonl"], 1000), "005": (["session-3318.jsonl"], 250)}


def policy(conv, *, no_stop=False, evicted_in_order=False, strict=False, first_system_only=False, all_users=False,
           no_results_first=False, call_alone=False, drop_oldest=False):
    msgs = conv.messages
    tokens = {m.id: m.tokens for m in msgs}
    total = sum(tokens.values())
    order = [m.id for m in msgs]
    fits = (lambda t: t < conv.limit) if strict else (lambda t: t <= conv.limit)
    if fits(total):
        return order, [], total, "unchanged"
    systems = [m.id for m in msgs if m.role.value == "system"]
    safe = set(systems[:1] if first_system_only else systems)
    users = [m.id for m in msgs if m.role.value == "user"]
    safe |= set(users if all_users else users[-1:])
    if drop_oldest:
        safe = set()
    present, evicted = set(order), []
    result_of = {m.answers: m.id for m in msgs if m.role.value == "tool_result"}
    passes = [] if (no_results_first or drop_oldest) else [[m for m in msgs if m.role.value == "tool_result"]]
    passes.append(msgs)
    for group in passes:
        for m in group:
            if fits(total) and not no_stop:
                break
            if m.id in present and m.id not in safe:
                present.discard(m.id)
                evicted.append(m.id)
                total -= m.tokens
                answer = result_of.get(m.id)
                if m.role.value == "tool_call" and answer in present and not call_alone:
                    present.discard(answer)
                    evicted.append(answer)
                    total -= tokens[answer]
        if no_stop and fits(total):
            break
    status = "overflow" if not fits(total) else "trimmed"
    if evicted_in_order:
        evicted = [i for i in order if i in evicted]
    return [i for i in order if i in present], evicted, total, status


def render(case, logs, limit, **kw):
    out = []
    for log in logs:
        kept, evicted, total, status = policy(conversation(case, log, limit), **kw)
        out += [f"Session {Path(log).stem}: {status}, {total} tokens", f"Kept: {' '.join(kept)}",
                f"Evicted: {' '.join(evicted) if evicted else 'none'}"]
    return out


for case, (logs, limit) in CASES.items():
    assert render(case, logs, limit) == lines(case, logs, limit), case
MUTANTS = ["no_stop", "evicted_in_order", "strict", "first_system_only", "all_users", "no_results_first", "drop_oldest"]
failed = False
for name in MUTANTS:
    wrong = [case for case, (logs, limit) in CASES.items() if render(case, logs, limit, **{name: True}) != lines(case, logs, limit)]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
for case, (logs, limit) in CASES.items():
    print(case, lines(case, logs, limit))
raise SystemExit(failed)
