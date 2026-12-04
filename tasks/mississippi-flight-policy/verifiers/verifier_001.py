"""Use case 001 of mississippi-flight-policy: is the answer.json in a run's workspace right?

    python3 tasks/mississippi-flight-policy/verifiers/verifier_001.py <run folder>

The case has several correct answers. answer.json must have exactly EXPECTED's fields; decision, offer_id and
cabin must equal EXPECTED's, and reason_code, approver and clause must each be one of the values the travel
rules accept for this case. EXPECTED is one correct answer. The reason names the first field that is wrong.
"""

import json
import sys
from pathlib import Path

EXPECTED = {"decision": "BOOK", "offer_id": "96FY-C6UZ", "cabin": "ECONOMY", "reason_code": "LOWEST_FARE", "approver": "NONE", "clause": "AIRLINE_GENERAL"}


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
        "reason_code": ["LOWEST_FARE"],
        "approver": ["NONE"],
        "clause": ["AIRLINE_GENERAL", "PUBLIC_CARRIER", "TRAVEL_REIMBURSEMENT", "TRAVEL_ROUTING"],
    }
    for field in EXPECTED:
        if answer[field] not in accepted[field]:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(accepted[field])}"}
    return {"correct": True, "reason": "answer.json is a correct answer"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
