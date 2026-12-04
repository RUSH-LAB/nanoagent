"""Use case 001 of deadlock-doctor: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/deadlock-doctor/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'snapshot': {'locks': ['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7'],
              'threads': [{'id': 'A',
                           'held_locks': ['L1', 'L6'],
                           'waiting_for': 'L2',
                           'can_abort': True,
                           'rollback_cost': 10},
                          {'id': 'B',
                           'held_locks': ['L2'],
                           'waiting_for': 'L3',
                           'can_abort': False,
                           'rollback_cost': 1},
                          {'id': 'C',
                           'held_locks': ['L3', 'L7'],
                           'waiting_for': 'L1',
                           'can_abort': True,
                           'rollback_cost': 7},
                          {'id': 'D',
                           'held_locks': ['L4'],
                           'waiting_for': 'L5',
                           'can_abort': True,
                           'rollback_cost': 4},
                          {'id': 'E',
                           'held_locks': ['L5'],
                           'waiting_for': 'L4',
                           'can_abort': True,
                           'rollback_cost': 4},
                          {'id': 'F',
                           'held_locks': [],
                           'waiting_for': 'L6',
                           'can_abort': True,
                           'rollback_cost': 1},
                          {'id': 'G',
                           'held_locks': [],
                           'waiting_for': 'L7',
                           'can_abort': True,
                           'rollback_cost': 1}]},
 'status': 'recovery_plan',
 'wait_for_edges': [{'waiter': 'A', 'holder': 'B', 'lock': 'L2'},
                    {'waiter': 'B', 'holder': 'C', 'lock': 'L3'},
                    {'waiter': 'C', 'holder': 'A', 'lock': 'L1'},
                    {'waiter': 'D', 'holder': 'E', 'lock': 'L5'},
                    {'waiter': 'E', 'holder': 'D', 'lock': 'L4'},
                    {'waiter': 'F', 'holder': 'A', 'lock': 'L6'},
                    {'waiter': 'G', 'holder': 'C', 'lock': 'L7'}],
 'cycles': [{'members': ['A', 'B', 'C']}, {'members': ['D', 'E']}],
 'cycle_members': ['A', 'B', 'C', 'D', 'E'],
 'blocked_behind_cycles': ['F', 'G'],
 'plan': {'victims': ['C', 'D'],
          'released_locks': ['L3', 'L4', 'L7'],
          'remaining_edges': [{'waiter': 'A', 'holder': 'B', 'lock': 'L2'},
                              {'waiter': 'F', 'holder': 'A', 'lock': 'L6'}]},
 'total_rollback_cost': 11,
 'explanation': 'Rollback C, D for total cost 11; release L3, L4, L7 to break every current cycle.'}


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
