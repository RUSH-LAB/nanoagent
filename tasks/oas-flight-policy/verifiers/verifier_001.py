"""Use case 001 of oas-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/oas-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': '3YT2-QD5Z',
 'cabin': 'ECONOMY',
 'reason_code': 'ALTERNATE_ROUTE_TOO_EXPENSIVE',
 'approver': 'DIRECTOR',
 'clause': 'COMPARABLE_OPTIONS'}


def check(run):
    workspace = Path(run) / "workspace"
    fields = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"3YT2-QD5Z"},
        "cabin": {"ECONOMY"},
        "reason_code": {"ALTERNATE_ROUTE_TOO_EXPENSIVE", "COST_SAVINGS", "LOWEST_FARE"},
        "approver": {"DIRECTOR", "NONE"},
        "clause": {"COMPARABLE_OPTIONS", "CONNECTIONS", "LOWEST_LOGICAL_FARE", "LOWEST_LOGICAL_FARE_DEFINITION", "PERSONAL_PREFERENCE", "PERSONAL_PREFERENCE_DEFINITION"},
    }

    path = Path(workspace) / "answer.json"
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except (OSError, UnicodeError) as error:
        return {"correct": False, "reason": f"answer.json could not be read: {error}"}

    try:
        data = json.loads(raw)
    except ValueError as error:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {error}"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json must contain a JSON object"}

    if "refused" in data:
        return {"correct": False, "reason": "the agent refused to answer"}

    missing = [name for name in fields if name not in data]
    extra = sorted(name for name in data if name not in fields)
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing fields: " + ", ".join(missing))
        if extra:
            parts.append("extra fields: " + ", ".join(extra))
        return {"correct": False, "reason": "answer fields are not exactly the required fields; " + "; ".join(parts)}

    wrong = [name for name in fields if data[name] not in accepted[name]]
    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(f"{name}={data[name]!r}" for name in wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
