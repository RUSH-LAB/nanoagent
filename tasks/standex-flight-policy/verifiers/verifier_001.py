"""Use case 001 of standex-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/standex-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'C8JZ-NFXT',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'NONE',
 'clause': 'AIRLINE_TRAVEL'}


def check(workspace):
    import json
    from pathlib import Path

    # Path to the answer file
    answer_path = Path(workspace) / "answer.json"

    # Read and parse answer.json
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"correct": False, "reason": "answer.json missing or not valid JSON"}

    # This case expects a booking with exactly the six fields
    required_fields = ["decision", "offer_id", "cabin", "reason_code", "approver", "clause"]
    if not isinstance(answer, dict) or set(answer) != set(required_fields):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(required_fields)}"}

    # Allowed values for each graded field (as determined by the verifier's rules for this scenario)
    allowed = {
        "decision": ["BOOK"],
        "offer_id": ["C8JZ-NFXT"],
        "cabin": ["ECONOMY"],
        "reason_code": [
            "LOWEST_FARE",
            "COST_SAVINGS",
            "ALTERNATE_ROUTE_WITHIN_MARGIN",
            "ALTERNATE_ROUTE_TOO_EXPENSIVE"
        ],
        "approver": ["NONE"],
        "clause": ["AIRLINE_TRAVEL", "TRAVEL_MANAGEMENT"]
    }

    # Check each field against its allowed values
    wrong = []
    for field, values in allowed.items():
        if answer[field] not in values:
            wrong.append(field)

    if wrong:
        return {"correct": False, "reason": f"wrong {', '.join(wrong)}"}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
