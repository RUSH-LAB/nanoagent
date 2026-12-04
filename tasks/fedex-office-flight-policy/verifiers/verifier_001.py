"""Use case 001 of fedex-office-flight-policy: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/fedex-office-flight-policy/verifiers/verifier_001.py <run folder>

The handbook accepts several codes for this case, so check takes each field from the set it accepts;
EXPECTED is one correct answer. The reason names the first field that is not accepted.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decision': 'BOOK',
 'offer_id': 'V5S8-N6A3',
 'cabin': 'ECONOMY',
 'reason_code': 'LONG_FLIGHT_CONDITION_NOT_MET',
 'approver': 'APPROVING_MANAGER',
 'clause': 'CLASS_OF_SERVICE'}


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
    # The handbook's grounds accept several codes for this case: the declined business request may name the
    # 6-hour condition or the ineligible upgrade, the booking may rest on the trip approval on file or on no one,
    # and the section may be class of service, air travel or the general policy.
    accepted = {
        "decision": {"BOOK"},
        "offer_id": {"V5S8-N6A3"},
        "cabin": {"ECONOMY"},
        "reason_code": {"LONG_FLIGHT_CONDITION_NOT_MET", "UPGRADE_NOT_ELIGIBLE"},
        "approver": {"APPROVING_MANAGER", "NONE"},
        "clause": {"CLASS_OF_SERVICE", "AIR_TRAVEL", "POLICY_GENERAL"},
    }
    for field, values in accepted.items():
        if not isinstance(answer[field], str) or answer[field] not in values:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not one of {sorted(values)}"}
    return {"correct": True, "reason": "every field is one the handbook accepts for this case"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
