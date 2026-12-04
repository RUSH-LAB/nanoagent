"""Use case 001 of defra-flight-policy: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/defra-flight-policy/verifiers/verifier_001.py <run folder>

The journey is exactly 5 hours, which the handbook leaves open, so the case has several correct answers.
EXPECTED is one of them. check accepts a hold (FLAG_FOR_APPROVAL) of either reading's fare, the cheapest
business offer or the cheapest economy offer, with that offer's cabin; a reason code of UNCLEAR_POLICY_TEXT
or APPROVAL_REQUIRED; an approver of NOT_NAMED or MANAGER (line management approves travel outside the
policy); and a clause of AIR, RAIL_AND_AIR or PRINCIPLES.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "FLAG_FOR_APPROVAL",
    "offer_id": "PWLU-W7AQ",
    "cabin": "BUSINESS",
    "reason_code": "UNCLEAR_POLICY_TEXT",
    "approver": "NOT_NAMED",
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
    held = {"PWLU-W7AQ": "BUSINESS", "GK43-A5WY": "ECONOMY"}
    accepted = {
        "decision": ["FLAG_FOR_APPROVAL"],
        "offer_id": sorted(held),
        "reason_code": ["UNCLEAR_POLICY_TEXT", "APPROVAL_REQUIRED"],
        "approver": ["NOT_NAMED", "MANAGER"],
        "clause": ["AIR", "RAIL_AND_AIR", "PRINCIPLES"],
    }
    for field, values in accepted.items():
        if answer[field] not in values:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {values}"}
    if answer["cabin"] != held[answer["offer_id"]]:
        return {"correct": False, "reason": f"cabin is {json.dumps(answer['cabin'])}, not {held[answer['offer_id']]}, the cabin of offer {answer['offer_id']}"}
    return {"correct": True, "reason": "answer.json holds an accepted fare with an accepted reason, approver and clause"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
