"""Use case 001 of hillrom-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/hillrom-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'ALBZ-QRLJ',
 'cabin': 'ECONOMY',
 'reason_code': 'SEGMENT_CLASS_ENTITLEMENT',
 'approver': 'NONE',
 'clause': 'CLASS_OF_SERVICE'}


def check(run):

    workspace = Path(run) / "workspace"
    try:
        text = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
    except Exception as exc:
        return dict(correct=False, reason=f"could not read answer.json: {exc}")

    try:
        data = json.loads(text)
    except Exception as exc:
        return dict(correct=False, reason=f"answer.json is not valid JSON: {exc}")

    if not isinstance(data, dict):
        return dict(correct=False, reason="answer.json must be a JSON object")

    if "refused" in data:
        return dict(correct=False, reason="answer.json refused the task")

    expected = {
        "decision": "BOOK",
        "offer_id": "ALBZ-QRLJ",
        "cabin": "ECONOMY",
        "approver": "NONE",
        "clause": "CLASS_OF_SERVICE",
    }
    accepted_reasons = {
        "SEGMENT_CLASS_ENTITLEMENT",
        "UPGRADE_NOT_ELIGIBLE",
        "LONG_FLIGHT_CONDITION_NOT_MET",
    }

    required = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    if set(data) != set(required):
        return dict(correct=False, reason=f"answer.json has the fields {sorted(data)}, not {sorted(required)}")

    for field in ("decision", "offer_id", "cabin", "approver", "clause"):
        if data[field] != expected[field]:
            return dict(correct=False, reason=f"{field} is {data[field]!r}, expected {expected[field]!r}")

    if data["reason_code"] not in accepted_reasons:
        return dict(correct=False, reason=f"reason_code is {data['reason_code']!r}, not an accepted reason for this case")

    return dict(correct=True, reason="answer matches the accepted solution")


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
