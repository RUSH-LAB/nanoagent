"""Use case 001 of ipa-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ipa-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'FLAG_FOR_APPROVAL',
 'offer_id': 'UKUF-M6W9',
 'cabin': 'ECONOMY',
 'reason_code': 'APPROVAL_REQUIRED',
 'approver': 'COUNTRY_DIRECTOR',
 'clause': 'TRAVEL_APPROVAL'}


def check(workspace):
    import json
    from pathlib import Path

    try:
        raw = (Path(workspace) / "answer.json").read_text()
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except OSError as error:
        return {"correct": False, "reason": f"answer.json could not be read: {error}"}

    try:
        answer = json.loads(raw)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the answer refuses the request"}

    fields = ("decision", "offer_id", "cabin", "reason_code", "approver", "clause")
    missing = [field for field in fields if field not in answer]
    if missing:
        return {"correct": False, "reason": "missing field(s): " + ", ".join(missing)}

    accepted = [
        EXPECTED,
        {**EXPECTED, "clause": "POLICIES"},
        {**EXPECTED, "clause": "PREPARING_FOR_TRAVEL"},
    ]

    for candidate in accepted:
        if all(answer[field] == candidate[field] for field in fields):
            return {"correct": True, "reason": "correct"}

    wrong = [field for field in fields if answer[field] != EXPECTED[field]]
    return {"correct": False, "reason": "wrong " + ", ".join(wrong)}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
