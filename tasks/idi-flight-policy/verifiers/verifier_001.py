"""Use case 001 of idi-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/idi-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'CRTD-5UVG',
 'cabin': 'ECONOMY',
 'reason_code': 'LONG_FLIGHT_CONDITION_NOT_MET',
 'approver': 'NONE',
 'clause': 'COMMERCIAL_AIR'}


def check(workspace):
    import json
    from pathlib import Path

    try:
        raw = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
    except OSError:
        return {"correct": False, "reason": "answer.json is missing or unreadable"}

    try:
        answer = json.loads(raw)
    except ValueError:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused the task"}

    required_fields = {"decision", "offer_id", "cabin", "reason_code", "approver", "clause"}
    if set(answer) != required_fields:
        missing = sorted(required_fields - set(answer))
        extra = sorted(set(answer) - required_fields)
        problems = []
        if missing:
            problems.append("missing " + ", ".join(missing))
        if extra:
            problems.append("extra " + ", ".join(extra))
        return {"correct": False, "reason": "answer.json has " + "; ".join(problems)}

    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"CRTD-5UVG"},
        "cabin": {"ECONOMY"},
        "reason_code": {"UPGRADE_NOT_ELIGIBLE", "LONG_FLIGHT_CONDITION_NOT_MET"},
        "approver": {"NONE", "ASSISTANT_DIRECTOR_GENERAL", "DIRECTOR_GENERAL"},
        "clause": {"COMMERCIAL_AIR", "COMMERCIAL_TRANSPORTATION"},
    }

    wrong = []
    for field, allowed in accepted.items():
        value = answer[field]
        if not isinstance(value, str) or value not in allowed:
            wrong.append(f"{field}={value!r}")

    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
