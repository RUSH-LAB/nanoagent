"""Use case 001 of dndi-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/dndi-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'T98V-SZT3',
 'cabin': 'BUSINESS',
 'reason_code': 'MEDICAL_NEED',
 'approver': 'NONE',
 'clause': 'AIR_TRAVEL'}


def check(run):
    workspace = Path(run) / "workspace"
    path = Path(workspace) / "answer.json"
    try:
        with path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except Exception as error:
        return {"correct": False, "reason": f"answer.json is not valid JSON or unreadable: {error}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the answer is a refusal"}

    required = tuple(EXPECTED)
    missing = [field for field in required if field not in answer]
    if missing:
        return {"correct": False, "reason": "missing field(s): " + ", ".join(missing)}

    accepted = {
        "decision": {EXPECTED["decision"]},
        "offer_id": {EXPECTED["offer_id"]},
        "cabin": {EXPECTED["cabin"]},
        "reason_code": {EXPECTED["reason_code"]},
        "approver": {EXPECTED["approver"], "EXECUTIVE_DIRECTOR", "MANAGER_RESPONSIBLE"},
        "clause": {EXPECTED["clause"], "TRAVEL_CLASS"},
    }

    wrong = [field for field in required if answer[field] not in accepted[field]]
    if wrong:
        details = ", ".join(f"{field}={answer[field]!r}" for field in wrong)
        return {"correct": False, "reason": "wrong " + ", ".join(wrong) + ": " + details}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
