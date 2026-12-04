"""Use case 001 of thornton-tomasetti-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/thornton-tomasetti-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'S6JF-RF69',
 'cabin': 'BUSINESS',
 'reason_code': 'LONG_FLIGHT_APPROVED',
 'approver': 'MANAGING_PRINCIPAL',
 'clause': 'AIR_CLASS'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    path = Path(workspace) / "answer.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"correct": False, "reason": f"answer.json is missing or not valid JSON: {exc}"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if "refused" in data:
        return {"correct": False, "reason": "agent refused to answer"}

    expected = {
        "decision": "BOOK",
        "offer_id": "S6JF-RF69",
        "cabin": "BUSINESS",
        "clause": "AIR_CLASS",
    }
    accepted_reasons = {"LONG_FLIGHT_APPROVED", "INTERNATIONAL_LONG_FLIGHT"}
    accepted_approvers = {"MANAGING_PRINCIPAL", "NONE"}

    wrong = []
    for field, value in expected.items():
        if data.get(field) != value:
            wrong.append(field)

    if data.get("reason_code") not in accepted_reasons:
        wrong.append("reason_code")

    if data.get("approver") not in accepted_approvers:
        wrong.append("approver")

    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
