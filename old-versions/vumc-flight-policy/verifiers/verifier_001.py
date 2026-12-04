"""Use case 001 of vumc-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/vumc-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'QP6K-D5CV',
 'cabin': 'BUSINESS',
 'reason_code': 'LONG_FLIGHT_APPROVED',
 'approver': 'OFFICER',
 'clause': 'FARES_AND_CLASS'}


def check(run):
    workspace = Path(run) / "workspace"
    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"QP6K-D5CV"},
        "cabin": {"BUSINESS"},
        "reason_code": {"LONG_FLIGHT_APPROVED"},
        "approver": {"NONE", "SUPERVISOR", "OFFICER"},
        "clause": {"AIR_TRAVEL", "FARES_AND_CLASS"},
    }

    try:
        path = Path(workspace) / "answer.json"
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return {"correct": False, "reason": "answer.json is missing or unreadable"}

        try:
            answer = json.loads(text)
        except ValueError:
            return {"correct": False, "reason": "answer.json is not valid JSON"}

        if not isinstance(answer, dict):
            return {"correct": False, "reason": "answer.json is not a JSON object"}

        if "refused" in answer:
            return {"correct": False, "reason": "answer.json refuses the task"}

        if set(answer) != set(accepted):
            return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not {sorted(accepted)}"}

        wrong = []
        for field, allowed in accepted.items():
            value = answer[field]
            if not isinstance(value, str):
                wrong.append(f"{field} is not a string")
            elif value not in allowed:
                wrong.append(f"{field} is {value!r}")

        if wrong:
            return {"correct": False, "reason": "answer.json has wrong " + ", ".join(wrong)}

        return {"correct": True, "reason": "answer.json matches an accepted answer"}

    except Exception as error:
        return {"correct": False, "reason": f"could not judge answer.json: {error}"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
