"""Use case 001 of ucf-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ucf-flight-policy/verifiers/verifier_001.py <run folder>

EXPECTED is one correct answer. The travel manual makes several approvers or clauses equally right here, so
check accepts an answer whose every field is one of the values accepted for it.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'EZWT-NBKQ',
 'cabin': 'BUSINESS',
 'reason_code': 'LONG_FLIGHT_APPROVED',
 'approver': 'COST_CENTER_MANAGER',
 'clause': 'UPGRADED_TICKETS'}


def check(run):
    workspace = Path(run) / "workspace"
    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"EZWT-NBKQ"},
        "cabin": {"BUSINESS"},
        "reason_code": {"LONG_FLIGHT_APPROVED"},
        "approver": {"COST_CENTER_MANAGER", "NONE", "UCF_GLOBAL", "VICE_PRESIDENT", "WORKTAG_MANAGER"},
        "clause": {"UPGRADED_TICKETS"},
    }
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(accepted):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(accepted)}"}
    for field, allowed in accepted.items():
        if not isinstance(answer[field], str) or answer[field] not in allowed:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {sorted(allowed)}"}
    return {"correct": True, "reason": "every field is an accepted value"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
