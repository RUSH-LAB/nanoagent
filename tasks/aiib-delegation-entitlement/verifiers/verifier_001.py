"""Use case 001 of aiib-delegation-entitlement: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/aiib-delegation-entitlement/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'travelers': [{'traveler_id': 'P7420',
                'entitled_cabin': 'business',
                'requested_cabin_allowed': True,
                'upgrade_levels': 0,
                'upgrade_approver_role': None,
                'funding_restriction': None,
                'cost_differential_cents': None,
                'pre_trip_approver_id': 'P7001',
                'budget_holder_approver_id': 'P7633'},
               {'traveler_id': 'P7451',
                'entitled_cabin': 'business',
                'requested_cabin_allowed': True,
                'upgrade_levels': 0,
                'upgrade_approver_role': None,
                'funding_restriction': None,
                'cost_differential_cents': None,
                'pre_trip_approver_id': 'P7001',
                'budget_holder_approver_id': None},
               {'traveler_id': 'P7633',
                'entitled_cabin': 'economy',
                'requested_cabin_allowed': False,
                'upgrade_levels': 2,
                'upgrade_approver_role': 'TAA_WITH_BU_HEAD',
                'funding_restriction': 'TRAVELER_PAYS_DIFFERENTIAL',
                'cost_differential_cents': 156500,
                'pre_trip_approver_id': 'P7451',
                'budget_holder_approver_id': None},
               {'traveler_id': 'P7782',
                'entitled_cabin': 'economy',
                'requested_cabin_allowed': True,
                'upgrade_levels': 0,
                'upgrade_approver_role': None,
                'funding_restriction': None,
                'cost_differential_cents': None,
                'pre_trip_approver_id': 'P7650',
                'budget_holder_approver_id': 'P7633'}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    pending = [("answer.json", answer, EXPECTED)]
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {"correct": False, "reason": f"{where} has the fields {sorted(got)}, not {sorted(want)}"}
            pending += [(f"{where}.{key}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {"correct": False, "reason": f"{where} has {len(got)} entries, not {len(want)}"}
            pending += [(f"{where}[{index}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {"correct": False, "reason": f"{where} is {json.dumps(got)}, not {json.dumps(want)}"}
    return {"correct": True, "reason": "answer.json equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
