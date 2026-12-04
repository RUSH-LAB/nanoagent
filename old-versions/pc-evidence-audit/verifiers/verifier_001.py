"""Use case 001 of pc-evidence-audit: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pc-evidence-audit/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'findings': [{'fact_id': 'f-absent-key-missing-quote', 'status': 'missing_quote', 'observed_values': []},
              {'fact_id': 'f-absent-key-quote-mismatch', 'status': 'quote_mismatch', 'observed_values': []},
              {'fact_id': 'f-code', 'status': 'supported', 'observed_values': ['a=b=c']},
              {'fact_id': 'f-conflict', 'status': 'source_conflict', 'observed_values': ['100000', '200000']},
              {'fact_id': 'f-conflict-other',
               'status': 'source_conflict',
               'observed_values': ['100000', '200000']},
              {'fact_id': 'f-deductible-dup', 'status': 'supported', 'observed_values': ['1500']},
              {'fact_id': 'f-endorsement', 'status': 'supported', 'observed_values': ['750']},
              {'fact_id': 'f-insured', 'status': 'supported', 'observed_values': ['Ada Lovelace']},
              {'fact_id': 'f-key-mismatch', 'status': 'key_mismatch', 'observed_values': ['P-8842']},
              {'fact_id': 'f-malformed', 'status': 'malformed_quote', 'observed_values': ['1500']},
              {'fact_id': 'f-missing-doc', 'status': 'missing_document', 'observed_values': []},
              {'fact_id': 'f-missing-page', 'status': 'missing_page', 'observed_values': []},
              {'fact_id': 'f-missing-quote', 'status': 'missing_quote', 'observed_values': ['P-8842']},
              {'fact_id': 'f-note', 'status': 'supported', 'observed_values': ['']},
              {'fact_id': 'f-quote-mismatch', 'status': 'quote_mismatch', 'observed_values': ['P-8842']},
              {'fact_id': 'f-space', 'status': 'supported', 'observed_values': [' Alice ']},
              {'fact_id': 'f-status', 'status': 'supported', 'observed_values': ['active']},
              {'fact_id': 'f-unicode', 'status': 'supported', 'observed_values': ['王小明']},
              {'fact_id': 'f-value-mismatch', 'status': 'value_mismatch', 'observed_values': ['1500']}],
 'supported_count': 8,
 'rejected_count': 11}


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
