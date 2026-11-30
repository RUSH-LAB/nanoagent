"""Use case 001 of goodman-networks-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/goodman-networks-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': '47QQ-RL48',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'MANAGER',
 'clause': 'LOWEST_LOGICAL_AIRFARE'}


def check(workspace):
    import json
    from pathlib import Path

    try:
        raw = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
    except Exception:
        return dict(correct=False, reason="missing or unreadable answer.json")

    try:
        data = json.loads(raw)
    except Exception:
        return dict(correct=False, reason="answer.json is not valid JSON")

    if not isinstance(data, dict):
        return dict(correct=False, reason="answer.json is not a JSON object")

    if "refused" in data:
        return dict(correct=False, reason="the agent refused the task")

    required = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    for field in required:
        if field not in data:
            return dict(correct=False, reason="answer.json is missing " + field)

    allowed = {
        "decision": {"BOOK"},
        "offer_id": {"47QQ-RL48"},
        "cabin": {"ECONOMY"},
        "reason_code": {"LOWEST_FARE", "OUTSIDE_REQUESTED_TIME_WINDOW"},
        "approver": {"MANAGER", "NONE"},
        "clause": {"AIR_REQUIREMENTS", "AIR_TRAVEL", "LOWEST_LOGICAL_AIRFARE"},
    }

    wrong = []
    for field in required:
        value = data[field]
        if not isinstance(value, str) or value not in allowed[field]:
            expected = " or ".join(sorted(allowed[field]))
            wrong.append(f"{field} {value!r} (expected {expected})")

    if wrong:
        return dict(correct=False, reason="wrong " + "; ".join(wrong))

    return dict(correct=True, reason="correct: BOOK 47QQ-RL48 in ECONOMY")


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
