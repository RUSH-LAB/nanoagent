"""Use case 001 of carters-flight-policy: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/carters-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers. The alternate airport saves exactly $200, not more, so the handbook reads
both ways: the cheapest flight to the requested airport and the cheapest flight to the alternate are both accepted,
as are the lowest-fare and alternate-airport-not-required reasons and the air-travel and general-principles
clauses. The decision, cabin and approver must equal EXPECTED. EXPECTED is one correct answer.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "BOOK",
    "offer_id": "EUNV-89LF",
    "cabin": "ECONOMY",
    "reason_code": "ALTERNATE_AIRPORT_NOT_REQUIRED",
    "approver": "NONE",
    "clause": "AIR_TRAVEL",
}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(EXPECTED)}"}
    accepted = {
        "offer_id": ["EUNV-89LF", "RG6E-UBY4"],
        "reason_code": ["ALTERNATE_AIRPORT_NOT_REQUIRED", "LOWEST_FARE"],
        "clause": ["AIR_TRAVEL", "GENERAL_PRINCIPLES"],
    }
    for field, want in EXPECTED.items():
        allowed = accepted.get(field, [want])
        if answer[field] not in allowed:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(allowed)}"}
    return {"correct": True, "reason": "every field is one the policy accepts"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
