"""Use case 001 of tamucc-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/tamucc-flight-policy/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': '2EAU-FD2Q',
 'cabin': 'ECONOMY',
 'reason_code': 'LOWEST_FARE',
 'approver': 'DEPARTMENT_HEAD',
 'clause': 'AIR_TRANSPORTATION'}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(EXPECTED)}"}
    allowed = {
        "approver": ["NONE", "DEPARTMENT_HEAD"],
        "clause": ["AIR_TRANSPORTATION", "CONSERVATION_OF_FUNDS", "LOCAL_AND_GIFT"],
    }
    for field in EXPECTED:
        accepted = allowed.get(field, [EXPECTED[field]])
        if answer[field] not in accepted:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(accepted)}"}
    return {"correct": True, "reason": "answer.json gives an accepted booking"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
