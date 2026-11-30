"""Use case 001 of bill-split: is a workspace's answer.json right? Made by benchmark/make_cases.py.

    .venv/bin/python tasks/bill-split/verifiers/verifier_001.py <workspace>

EXPECTED is the right answer, computed once by the plugin's reference tool (load_receipt) when the case was made
(None for a case the agent must decline). check(workspace) has the student's verifier (plugin/verifier/)
judge answer.json against it, and returns {"correct": bool, "reason": str}.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "benchmark"))
import plugins  # noqa: E402

TASK = 'split-bill'
# The case as the student's verifier is told it.
ARGUMENTS = {'receipt': 'dinner-4.json'}
EXPECTED = {'receipt': 'dinner-4.json',
 'people': ['Kai', 'Lena', 'Mo', 'Noor'],
 'lines': [{'item': 'Curry', 'price': '16.00', 'qty': '1', 'kind': 'food', 'shared_by': ['Kai']},
           {'item': 'Birthday cake',
            'price': '8.00',
            'qty': '1',
            'kind': 'food',
            'shared_by': ['Kai', 'Lena', 'Mo']},
           {'item': 'Beer', 'price': '6.00', 'qty': '2', 'kind': 'alcohol', 'shared_by': ['Mo']},
           {'item': 'Noodles', 'price': '14.00', 'qty': '1', 'kind': 'food', 'shared_by': ['Lena']}],
 'food_tax': '7.5',
 'alcohol_tax': '10',
 'tip': '15',
 'coupons': [{'kind': 'amount', 'value': '6.00', 'items': ['Curry', 'Noodles']}],
 'treat': ['Lena'],
 'total': '55.10',
 'shares': [{'person': 'Kai', 'owes': '25.23'},
            {'person': 'Lena', 'owes': '0.00'},
            {'person': 'Mo', 'owes': '24.07'},
            {'person': 'Noor', 'owes': '5.80'}]}


def check(workspace):
    return plugins.check_answer('bill-split', TASK, ARGUMENTS, EXPECTED, Path(workspace))


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
