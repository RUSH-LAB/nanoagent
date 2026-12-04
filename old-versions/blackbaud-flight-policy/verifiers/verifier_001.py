"""Use case 001 of blackbaud-flight-policy: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/blackbaud-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers: the decision, offer, cabin and approver must equal EXPECTED, while the
reason may be either rule the booking rests on (the lowest fare, or the leadership-team limit that ruled out the
cheaper flight) and the clause any section that governs it (lowest airfare, class of service, domestic class, or
employees traveling together). EXPECTED is one correct answer.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "decision": "BOOK",
    "offer_id": "468H-6M9X",
    "cabin": "ECONOMY",
    "reason_code": "TRAVELLER_LIMIT_PER_FLIGHT",
    "approver": "NONE",
    "clause": "TRAVELING_TOGETHER",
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
        "reason_code": ["LOWEST_FARE", "TRAVELLER_LIMIT_PER_FLIGHT"],
        "clause": ["LOWEST_AIRFARE", "CLASS_OF_SERVICE", "DOMESTIC_CLASS", "TRAVELING_TOGETHER"],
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
