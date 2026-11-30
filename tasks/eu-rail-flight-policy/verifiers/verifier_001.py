"""Use case 001 of eu-rail-flight-policy: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/eu-rail-flight-policy/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'REFUSE',
 'offer_id': '',
 'cabin': 'NONE',
 'reason_code': 'RAIL_PREFERRED',
 'approver': 'NONE',
 'clause': 'TRANSPORT_BETWEEN_PLACES'}


def check(workspace):
    import json
    from pathlib import Path

    answer_path = Path(workspace) / "answer.json"
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "missing or invalid answer.json"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "answer is not a valid submission or explicitly refused"}

    # Required fields
    required = {"decision", "offer_id", "cabin", "reason_code", "approver", "clause"}
    if not required.issubset(answer.keys()):
        missing = required - answer.keys()
        return {"correct": False, "reason": f"missing field(s): {', '.join(sorted(missing))}"}

    decision = answer.get("decision")
    offer_id = answer.get("offer_id")
    cabin = answer.get("cabin")
    reason_code = answer.get("reason_code")
    approver = answer.get("approver")
    clause = answer.get("clause")

    # Accepted values for this scenario (as determined by the rules)
    if decision != "REFUSE":
        return {"correct": False, "reason": f"expected decision REFUSE, got {decision!r}"}
    if offer_id != "":
        return {"correct": False, "reason": "for a refusal, offer_id must be empty"}
    if cabin != "NONE":
        return {"correct": False, "reason": "for a refusal, cabin must be NONE"}
    if approver != "NONE":
        return {"correct": False, "reason": f"expected approver NONE, got {approver!r}"}

    if reason_code not in {"RAIL_PREFERRED", "DISTANCE_BELOW_MINIMUM", "NO_COMPLIANT_OFFER"}:
        return {"correct": False, "reason": f"reason_code {reason_code!r} is not accepted for this case"}
    if clause not in {"TRANSPORT_BETWEEN_PLACES", "SMART_TRAVELLING"}:
        return {"correct": False, "reason": f"clause {clause!r} is not accepted for this case"}

    return {"correct": True, "reason": "correct decision for this case"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
