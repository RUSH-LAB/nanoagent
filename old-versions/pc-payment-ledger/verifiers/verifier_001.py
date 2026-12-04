"""Use case 001 of pc-payment-ledger: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pc-payment-ledger/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'balances': [{'claim_id': 'a',
               'expected_cents': 10000,
               'paid_cents': 3000,
               'balance_cents': 7000,
               'status': 'underpaid',
               'included_event_ids': ['p1', 'p2', 'r1'],
               'excluded_event_ids': ['p3'],
               'duplicate_event_ids': ['p1']},
              {'claim_id': 'b',
               'expected_cents': 4000,
               'paid_cents': 4000,
               'balance_cents': 0,
               'status': 'balanced',
               'included_event_ids': ['p4', 'p5', 'p6', 'r2'],
               'excluded_event_ids': ['p8'],
               'duplicate_event_ids': []},
              {'claim_id': 'c',
               'expected_cents': 2000,
               'paid_cents': 2500,
               'balance_cents': -500,
               'status': 'overpaid',
               'included_event_ids': ['p9'],
               'excluded_event_ids': [],
               'duplicate_event_ids': ['p9']},
              {'claim_id': 'd',
               'expected_cents': 0,
               'paid_cents': 0,
               'balance_cents': 0,
               'status': 'balanced',
               'included_event_ids': [],
               'excluded_event_ids': [],
               'duplicate_event_ids': []}]}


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
