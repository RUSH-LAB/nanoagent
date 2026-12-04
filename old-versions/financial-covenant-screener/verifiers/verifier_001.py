"""Use case 001 of financial-covenant-screener: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/financial-covenant-screener/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'overall': 'fail',
 'companies': [{'company': 'Nonpositive Co',
                'classification': 'insufficient_data',
                'leverage_status': 'unevaluable',
                'leverage_ratio': '',
                'leverage_source_ids': ['NP-DEBT', 'NP-EBITDA'],
                'coverage_status': 'unevaluable',
                'interest_coverage_ratio': '',
                'coverage_source_ids': ['NP-EBIT', 'NP-INT'],
                'reasons': ['nonpositive_ebitda', 'nonpositive_interest_expense']},
               {'company': 'Equality Holdings',
                'classification': 'pass',
                'leverage_status': 'pass',
                'leverage_ratio': '2.00',
                'leverage_source_ids': ['EH-DEBT', 'EH-EBITDA'],
                'coverage_status': 'pass',
                'interest_coverage_ratio': '5.00',
                'coverage_source_ids': ['EH-EBIT', 'EH-INT'],
                'reasons': []},
               {'company': 'High Leverage Co',
                'classification': 'fail',
                'leverage_status': 'fail',
                'leverage_ratio': '2.00',
                'leverage_source_ids': ['HL-DEBT', 'HL-EBITDA'],
                'coverage_status': 'pass',
                'interest_coverage_ratio': '6.00',
                'coverage_source_ids': ['HL-EBIT', 'HL-INT'],
                'reasons': ['leverage_exceeds_maximum']},
               {'company': 'Missing Metrics Co',
                'classification': 'insufficient_data',
                'leverage_status': 'pass',
                'leverage_ratio': '2.00',
                'leverage_source_ids': ['MM-DEBT', 'MM-EBITDA'],
                'coverage_status': 'unevaluable',
                'interest_coverage_ratio': '',
                'coverage_source_ids': ['MM-EBIT'],
                'reasons': ['missing_interest_expense']},
               {'company': 'Low Coverage Co',
                'classification': 'fail',
                'leverage_status': 'pass',
                'leverage_ratio': '1.00',
                'leverage_source_ids': ['LC-DEBT', 'LC-EBITDA'],
                'coverage_status': 'fail',
                'interest_coverage_ratio': '5.00',
                'coverage_source_ids': ['LC-EBIT', 'LC-INT'],
                'reasons': ['coverage_below_minimum']}]}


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
