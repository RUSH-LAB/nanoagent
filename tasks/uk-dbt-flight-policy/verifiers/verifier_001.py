"""Use case 001 of uk-dbt-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/uk-dbt-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': '7BDR-YV7H',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'CONTRACT_MANAGER',
 'clause': 'AIR_TRAVEL'}


def check(run):
    workspace = Path(run) / "workspace"
    GRADED = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    accepted = [
        {
            "decision": "BOOK",
            "offer_id": "7BDR-YV7H",
            "cabin": "ECONOMY",
            "reason_code": reason,
            "approver": approver,
            "clause": clause,
        }
        for reason in ("LOWEST_FARE", "PERSONAL_TIME_NO_EXTRA_COST")
        for approver in ("CONTRACT_MANAGER", "NONE")
        for clause in ("AIR_TRAVEL", "POLICY_STATEMENT", "EXPENSE_PRE_APPROVAL", "PURPOSE")
    ]

    path = Path(workspace) / "answer.json"
    if not path.exists():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        return {"correct": False, "reason": "answer.json is not valid JSON: " + str(exc)}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if "refused" in data:
        return {"correct": False, "reason": "answer is refused"}

    if sorted(data) != sorted(GRADED):
        missing = sorted(set(GRADED) - set(data))
        extra = sorted(set(data) - set(GRADED))
        problems = []
        if missing:
            problems.append("missing " + ", ".join(missing))
        if extra:
            problems.append("unexpected " + ", ".join(extra))
        return {"correct": False, "reason": "; ".join(problems)}

    if data in accepted:
        return {"correct": True, "reason": "correct: matches an accepted booking answer"}

    accepted_values = {field: {answer[field] for answer in accepted} for field in GRADED}
    wrong = [field for field in GRADED if data[field] not in accepted_values[field]]
    return {"correct": False, "reason": "wrong " + ", ".join(wrong)}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
