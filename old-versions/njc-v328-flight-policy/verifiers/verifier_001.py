"""Use case 001 of njc-v328-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/njc-v328-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'FLAG_FOR_APPROVAL',
 'offer_id': 'G5W4-WDNK',
 'cabin': 'ECONOMY',
 'reason_code': 'APPROVAL_REQUIRED',
 'approver': 'EMPLOYER',
 'clause': 'DEFINITIONS'}


def check(run):
    workspace = Path(run) / "workspace"
    path = Path(workspace) / "answer.json"

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except OSError as error:
        return {"correct": False, "reason": f"could not read answer.json: {error}"}

    try:
        data = json.loads(text)
    except ValueError as error:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {error}"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if "refused" in data:
        return {"correct": False, "reason": "the agent refused the task"}

    required = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    missing = [name for name in required if name not in data]
    if missing:
        return {"correct": False, "reason": "missing field(s): " + ", ".join(missing)}

    accepted = {
        "decision": {"FLAG_FOR_APPROVAL"},
        "offer_id": {"G5W4-WDNK"},
        "cabin": {"ECONOMY"},
        "reason_code": {"APPROVAL_REQUIRED"},
        "approver": {"EMPLOYER", "MANAGER_DELEGATED_AUTHORITY"},
        "clause": {"DEFINITIONS", "WRITTEN_AUTHORIZATION"},
    }

    def is_accepted(name, value):
        return isinstance(value, str) and value in accepted[name]

    wrong = [name for name in required if not is_accepted(name, data[name])]
    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
