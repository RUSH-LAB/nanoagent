"""Use case 001 of iucn-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/iucn-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'D4PW-4EBM',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'LINE_MANAGER',
 'clause': 'AIR_TRAVEL'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"D4PW-4EBM"},
        "cabin": {"ECONOMY"},
        "reason_code": {"LOWEST_FARE", "COST_SAVINGS", "ALTERNATE_ROUTE_TOO_EXPENSIVE"},
        "approver": {"NONE", "LINE_MANAGER"},
        "clause": {"AIR_TRAVEL", "BOOKING", "COST_EFFECTIVENESS"},
    }

    path = Path(workspace) / "answer.json"
    if not path.exists():
        return {"correct": False, "reason": "answer.json missing"}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(data, dict) or "refused" in data:
        return {"correct": False, "reason": "answer.json is not a booking decision object"}

    if set(data) != set(accepted):
        return {"correct": False, "reason": f"answer.json has the fields {sorted(data)}, not {sorted(accepted)}"}

    for field, values in accepted.items():
        if data[field] not in values:
            return {"correct": False, "reason": f"{field} is {json.dumps(data[field])}, not one of {sorted(values)}"}
    return {"correct": True, "reason": "every field holds an accepted value"}

if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
