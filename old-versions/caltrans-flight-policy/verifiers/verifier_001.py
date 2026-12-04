"""Use case 001 of caltrans-flight-policy: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/caltrans-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers: the decision, offer and cabin must equal EXPECTED, while the reason,
approver and clause may each be any value the policy accepts for this booking (the lowest fare on a non-contract
carrier below the contracted refundable fare, with both approvals on file). EXPECTED is one correct answer.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "BOOK",
    "offer_id": "KDSH-B329",
    "cabin": "ECONOMY",
    "reason_code": "LOWEST_FARE",
    "approver": "NONE",
    "clause": "COMMERCIAL_AIR_TRAVEL",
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
        "reason_code": ["LOWEST_FARE", "NON_CONTRACT_CARRIER_JUSTIFIED", "NON_REFUNDABLE_BELOW_CONTRACT_FARE"],
        "approver": ["NONE", "APPOINTING_AUTHORITY", "RESOURCE_AND_INNOVATION_DIVISION", "SUPERVISOR"],
        "clause": ["COMMERCIAL_AIR_TRAVEL", "NON_REFUNDABLE_AIRFARE", "OUT_OF_STATE_APPROVAL", "REASON_CODE_JUSTIFICATIONS", "REFUNDABLE_AIRFARE"],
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
