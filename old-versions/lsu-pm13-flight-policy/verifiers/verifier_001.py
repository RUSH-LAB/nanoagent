"""Use case 001 of lsu-pm13-flight-policy: is the answer.json in a run's workspace right?

    python3 tasks/lsu-pm13-flight-policy/verifiers/verifier_001.py <run folder>

answer.json must have exactly EXPECTED's fields. decision, offer_id, cabin and reason_code must equal
EXPECTED's. The case has several correct answers: approver may be any role this booking can rely on (the
sign-offs on file, or NONE), and clause any handbook section the booking rests on.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "BOOK",
    "offer_id": "H5Q2-SDYU",
    "cabin": "ECONOMY",
    "reason_code": "LOWEST_FARE",
    "approver": "NONE",
    "clause": "AIR",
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
        "reason_code": [EXPECTED["reason_code"]],
        "approver": ["ENTITY_HEAD_DESIGNEE", "GLOBAL_TRAVEL_DIRECTOR", "NONE", "SUPERVISOR_OR_FISCAL_AUTHORITY"],
        "clause": ["AIR", "APPENDIX_B", "DEFINITIONS", "INTERNATIONAL_TRAVEL", "TRANSPORTATION_METHODS"],
    }
    for field, values in accepted.items():
        if answer[field] not in values:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(values)}"}
    return {"correct": True, "reason": "every field is an accepted value"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
