"""Use case 001 of mortgage-payoff: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/mortgage-payoff/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'plan': {'paid_off': True,
          'reason': 'paid_off',
          'payoff_months': 163,
          'payoff_years': 13,
          'payoff_additional_months': 7,
          'months_simulated': 163,
          'total_interest_cents': 8393461,
          'total_paid_cents': 28393461,
          'remaining_balance_cents': 0},
 'baseline': {'paid_off': True,
              'reason': 'paid_off',
              'payoff_months': 207,
              'payoff_years': 17,
              'payoff_additional_months': 3,
              'months_simulated': 207,
              'total_interest_cents': 10980522,
              'total_paid_cents': 30980522,
              'remaining_balance_cents': 0},
 'months_saved': 44,
 'interest_saved_cents': 2587061,
 'assumptions': {'balance_cents': 20000000,
                 'annual_interest_bps': 550,
                 'monthly_payment_cents': 150000,
                 'extra_monthly_payment_cents': 25000,
                 'max_payoff_months': 1200},
 'defaults_applied': []}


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
