"""Use case 001 of opml-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/opml-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'XP8Y-XM87',
 'cabin': 'ECONOMY',
 'reason_code': 'FLY_AMERICA_US_CARRIER_REQUIRED',
 'approver': 'PROJECT_MANAGER',
 'clause': 'FLIGHT_CARRIERS'}


def check(run):
    workspace = Path(run) / "workspace"
    path = Path(workspace) / "answer.json"
    try:
        raw = path.read_text(encoding="utf-8")
    except Exception as exc:
        return {"correct": False, "reason": f"could not read answer.json: {exc}"}

    try:
        answer = json.loads(raw)
    except Exception as exc:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {exc}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the answer is refused"}

    required = set(EXPECTED)
    missing = sorted(required - set(answer))
    extra = sorted(set(answer) - required)
    if missing or extra:
        details = []
        if missing:
            details.append("missing field(s): " + ", ".join(missing))
        if extra:
            details.append("unexpected field(s): " + ", ".join(extra))
        return {"correct": False, "reason": "; ".join(details)}

    accepted = {
        "decision": {EXPECTED["decision"]},
        "offer_id": {EXPECTED["offer_id"]},
        "cabin": {EXPECTED["cabin"]},
        "reason_code": {
            EXPECTED["reason_code"],
            "FLEXIBLE_ECONOMY_POLICY",
            "LOWEST_FARE",
            "NATIONAL_CARRIER_REQUIRED",
            "PREFERRED_CARRIER_REQUIRED",
        },
        "approver": {EXPECTED["approver"], "NONE", "CLIENT_OR_DONOR"},
        "clause": {
            EXPECTED["clause"],
            "AIR_CLASS_AND_RATES",
            "GENERAL_PROVISIONS",
            "PRINCIPLES",
            "PROJECT_TRAVEL",
        },
    }

    wrong = [name for name in EXPECTED if answer[name] not in accepted[name]]
    if wrong:
        return {"correct": False, "reason": "wrong " + ", ".join(wrong)}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
