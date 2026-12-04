"""Use case 001 of pc-coverage-timeline: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pc-coverage-timeline/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'resolutions': [{'claim_id': 'claim-1',
                  'status': 'selected',
                  'candidate_version_ids': ['hv1'],
                  'version_id': 'hv1',
                  'endorsement_ids': [],
                  'conflicting_fields': [],
                  'terms': {'deductible_cents': 50000, 'coinsurance_bps': 2000, 'limit_cents': 200000}},
                 {'claim_id': 'claim-2',
                  'status': 'selected',
                  'candidate_version_ids': ['hv1'],
                  'version_id': 'hv1',
                  'endorsement_ids': ['e1'],
                  'conflicting_fields': [],
                  'terms': {'deductible_cents': 30000, 'coinsurance_bps': 2000, 'limit_cents': 200000}},
                 {'claim_id': 'claim-3',
                  'status': 'selected',
                  'candidate_version_ids': ['hv2'],
                  'version_id': 'hv2',
                  'endorsement_ids': ['e1'],
                  'conflicting_fields': [],
                  'terms': {'deductible_cents': 30000, 'coinsurance_bps': 2500, 'limit_cents': 250000}},
                 {'claim_id': 'claim-4',
                  'status': 'endorsement_conflict',
                  'candidate_version_ids': ['hv2'],
                  'version_id': 'hv2',
                  'endorsement_ids': ['e2', 'e3'],
                  'conflicting_fields': ['limit_cents'],
                  'terms': None},
                 {'claim_id': 'claim-5',
                  'status': 'selected',
                  'candidate_version_ids': ['av1'],
                  'version_id': 'av1',
                  'endorsement_ids': [],
                  'conflicting_fields': [],
                  'terms': {'deductible_cents': 100000, 'coinsurance_bps': 0, 'limit_cents': 1000000}},
                 {'claim_id': 'claim-6',
                  'status': 'selected',
                  'candidate_version_ids': ['av2'],
                  'version_id': 'av2',
                  'endorsement_ids': [],
                  'conflicting_fields': [],
                  'terms': {'deductible_cents': 150000, 'coinsurance_bps': 0, 'limit_cents': 1500000}},
                 {'claim_id': 'claim-7',
                  'status': 'overlap',
                  'candidate_version_ids': ['cv1', 'cv2'],
                  'version_id': None,
                  'endorsement_ids': [],
                  'conflicting_fields': [],
                  'terms': None},
                 {'claim_id': 'claim-8',
                  'status': 'missing',
                  'candidate_version_ids': [],
                  'version_id': None,
                  'endorsement_ids': [],
                  'conflicting_fields': [],
                  'terms': None}]}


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
