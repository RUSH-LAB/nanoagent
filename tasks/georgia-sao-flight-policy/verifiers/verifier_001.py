"""Use case 001 of georgia-sao-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/georgia-sao-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'GUP9-5BTZ',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'NONE',
 'clause': 'LOWEST_LOGICAL_AIRFARE'}


def check(run):
    workspace = Path(run) / "workspace"
    path = Path(workspace) / "answer.json"
    if not path.exists():
        return {"correct": False, "reason": "missing answer.json"}
    try:
        with path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except json.JSONDecodeError:
        return {"correct": False, "reason": "invalid JSON"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "refused"}

    required = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    if not all(k in answer for k in required):
        return {"correct": False, "reason": "missing fields"}

    decision = answer["decision"]
    offer_id = answer["offer_id"]
    cabin = answer["cabin"]
    reason_code = answer["reason_code"]
    approver = answer["approver"]
    clause = answer["clause"]

    wrong = []
    if decision != "BOOK":
        wrong.append("decision")
    if offer_id != "GUP9-5BTZ":
        wrong.append("offer_id")
    if cabin != "ECONOMY":
        wrong.append("cabin")
    if reason_code not in {"LOWEST_FARE"}:
        wrong.append("reason_code")
    if approver not in {"NONE", "IMMEDIATE_SUPERVISOR"}:
        wrong.append("approver")
    if clause not in {"LOWEST_LOGICAL_AIRFARE", "EXCHANGES"}:
        wrong.append("clause")

    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}
    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
