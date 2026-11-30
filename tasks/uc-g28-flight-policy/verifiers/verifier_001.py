"""Use case 001 of uc-g28-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/uc-g28-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'M6FX-MJRX',
 'cabin': 'ECONOMY',
 'reason_code': 'FLY_AMERICA_US_CARRIER_REQUIRED',
 'approver': 'NONE',
 'clause': 'COMMERCIAL_AIRLINES'}


def check(workspace):
    import json
    from pathlib import Path

    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except Exception as error:
        return {"correct": False, "reason": f"answer.json missing or not valid JSON: {error}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the request was refused, but this case must be booked"}

    fields = ["decision", "offer_id", "cabin", "reason_code", "approver", "clause"]
    missing = [field for field in fields if field not in answer]
    if missing:
        return {"correct": False, "reason": "answer.json is missing: " + ", ".join(missing)}

    extra = sorted(set(answer) - set(fields))
    if extra:
        return {"correct": False, "reason": "answer.json has unexpected fields: " + ", ".join(extra)}

    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"M6FX-MJRX"},
        "cabin": {"ECONOMY"},
        "reason_code": {"FLY_AMERICA_US_CARRIER_REQUIRED", "NATIONAL_CARRIER_REQUIRED"},
        "approver": {"NONE", "DEPARTMENT_HEAD"},
        "clause": {"COMMERCIAL_AIRLINES", "AIR_TRAVEL"},
    }

    wrong = [f"{field}={answer[field]!r}" for field in fields if answer[field] not in accepted[field]]
    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct: BOOK M6FX-MJRX in ECONOMY"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
