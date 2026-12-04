"""Use case 001 of alaska-aam60-flight-policy: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/alaska-aam60-flight-policy/verifiers/verifier_001.py <run folder>

The case has several correct answers. answer.json must have exactly EXPECTED's fields, with decision, offer_id
and cabin equal to EXPECTED's; reason_code, approver and clause may each be any value the policy supports for
this case. The reason names the first value that is wrong.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': '7CYG-MHZC',
 'cabin': 'ECONOMY',
 'reason_code': 'E_CERTIFICATE_FOR_STATE_TRAVEL',
 'approver': 'NONE',
 'clause': 'PURCHASE_POLICIES'}


def check(run):
    workspace = Path(run) / "workspace"
    accepted = {
        "reason_code": ["COST_SAVINGS", "E_CERTIFICATE_FOR_STATE_TRAVEL", "LOWEST_FARE"],
        "approver": ["AGENCY", "COMMISSIONER_OR_DESIGNEE", "GOVERNORS_OFFICE", "NONE"],
        "clause": ["PURCHASE_POLICIES", "TICKET_CLASS_DEFINITION"],
    }
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(EXPECTED)}"}
    for field in EXPECTED:
        wanted = accepted.get(field, [EXPECTED[field]])
        if answer[field] not in wanted:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {json.dumps(wanted)}"}
    return {"correct": True, "reason": "answer.json gives a correct decision"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
