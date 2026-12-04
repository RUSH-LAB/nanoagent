"""Use case 001 of pc-claim-allocation: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pc-claim-allocation/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'allocations': [{'claim_id': 'claim_alpha',
                  'billed_cents': 60000,
                  'allowed_cents': 49500,
                  'remaining_deductible_cents': 3000,
                  'deductible_share_cents': 3000,
                  'coinsurance_cents': 9300,
                  'insurer_before_limit_cents': 37200,
                  'limit_reduction_cents': 0,
                  'insurer_cents': 37200,
                  'patient_cents': 12300},
                 {'claim_id': 'claim_beta',
                  'billed_cents': 120,
                  'allowed_cents': 101,
                  'remaining_deductible_cents': 0,
                  'deductible_share_cents': 0,
                  'coinsurance_cents': 51,
                  'insurer_before_limit_cents': 50,
                  'limit_reduction_cents': 0,
                  'insurer_cents': 50,
                  'patient_cents': 51},
                 {'claim_id': 'claim_delta',
                  'billed_cents': 101000,
                  'allowed_cents': 91000,
                  'remaining_deductible_cents': 5000,
                  'deductible_share_cents': 5000,
                  'coinsurance_cents': 28664,
                  'insurer_before_limit_cents': 57336,
                  'limit_reduction_cents': 37336,
                  'insurer_cents': 20000,
                  'patient_cents': 71000},
                 {'claim_id': 'claim_gamma',
                  'billed_cents': 30000,
                  'allowed_cents': 24000,
                  'remaining_deductible_cents': 5000,
                  'deductible_share_cents': 5000,
                  'coinsurance_cents': 0,
                  'insurer_before_limit_cents': 19000,
                  'limit_reduction_cents': 1000,
                  'insurer_cents': 18000,
                  'patient_cents': 6000}]}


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
