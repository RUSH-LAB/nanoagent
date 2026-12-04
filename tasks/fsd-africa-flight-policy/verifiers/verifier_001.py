"""Use case 001 of fsd-africa-flight-policy: is the answer.json in a run's workspace right?

    python3 tasks/fsd-africa-flight-policy/verifiers/verifier_001.py <run folder>

answer.json must have exactly EXPECTED's fields. decision, offer_id and cabin must equal EXPECTED's. Several
reason codes and clauses fit the rule this case applies (any of them is right) and the decision relies on no
sign-off, so reason_code, approver and clause are checked against those accepted values. EXPECTED is one
correct answer.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "BOOK",
    "offer_id": "VVZT-BCJ3",
    "cabin": "BUSINESS",
    "reason_code": "TRAVELLER_LIMIT_PER_FLIGHT",
    "approver": "NONE",
    "clause": "GROUP_TRAVEL",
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
        "decision": [EXPECTED["decision"]],
        "offer_id": [EXPECTED["offer_id"]],
        "cabin": [EXPECTED["cabin"]],
        "reason_code": ["DIRECT_FLIGHT_PREFERRED", "INTERNATIONAL_LONG_FLIGHT", "LONG_FLIGHT_APPROVED", "SENIOR_ROLE_ENTITLEMENT", "TRAVELLER_LIMIT_PER_FLIGHT"],
        "approver": ["NONE"],
        "clause": ["AIR_TRAVEL", "TRANSPORTATION", "GROUP_TRAVEL", "SAFETY_AND_SECURITY"],
    }
    for field in EXPECTED:
        if not isinstance(answer[field], str) or answer[field] not in accepted[field]:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(accepted[field])}"}
    return {"correct": True, "reason": "decision, offer_id and cabin equal EXPECTED, and reason_code, approver and clause are accepted values"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
