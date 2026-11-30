"""Use case 001 of dollar-general-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/dollar-general-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'TQCD-M4HE',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'SENIOR_MANAGER',
 'clause': 'LOWEST_AIRFARE'}


def check(workspace):
    import json
    from pathlib import Path

    path = Path(workspace) / "answer.json"
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except (OSError, UnicodeError) as error:
        return {"correct": False, "reason": f"could not read answer.json: {error}"}

    try:
        answer = json.loads(raw)
    except Exception as error:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {error}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "answer.json refuses the task"}

    required = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    if set(answer) != set(required):
        missing = sorted(set(required) - set(answer))
        extra = sorted(set(answer) - set(required))
        problems = []
        if missing:
            problems.append("missing " + ", ".join(missing))
        if extra:
            problems.append("unexpected " + ", ".join(extra))
        return {"correct": False, "reason": "answer.json fields are wrong: " + "; ".join(problems)}

    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"TQCD-M4HE"},
        "cabin": {"ECONOMY"},
        "reason_code": {
            "LOWEST_FARE",
            "COST_SAVINGS",
            "ALTERNATE_ROUTE_TOO_EXPENSIVE",
            "ALTERNATE_ROUTE_WITHIN_MARGIN",
        },
        "approver": {"SENIOR_MANAGER", "NONE"},
        "clause": {
            "LOWEST_AIRFARE",
            "PREFERRED_AIRLINES",
            "AIR_TRAVEL",
            "AIRLINE_RESERVATIONS",
            "CLASS_OF_SERVICE",
            "TRAVEL_AUTHORIZATION",
        },
    }

    wrong = []
    for field in required:
        value = answer[field]
        if not isinstance(value, str) or value not in accepted[field]:
            wrong.append(f"{field}={value!r}")
    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
