"""Use case 001 of traffic-light-schedule-evaluator: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/traffic-light-schedule-evaluator/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'evaluations': [{'arrival_id': 'a-01',
                  'intersection_id': 'main-st',
                  'arrival_time': 0,
                  'signal_color': 'green',
                  'may_cross': True,
                  'next_crossing_time': 0,
                  'wait_seconds': 0},
                 {'arrival_id': 'a-02',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 17,
                  'signal_color': 'yellow',
                  'may_cross': False,
                  'next_crossing_time': 27,
                  'wait_seconds': 10},
                 {'arrival_id': 'a-03',
                  'intersection_id': 'main-st',
                  'arrival_time': 25,
                  'signal_color': 'red',
                  'may_cross': False,
                  'next_crossing_time': 40,
                  'wait_seconds': 15},
                 {'arrival_id': 'a-04',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 7,
                  'signal_color': 'green',
                  'may_cross': True,
                  'next_crossing_time': 7,
                  'wait_seconds': 0},
                 {'arrival_id': 'a-05',
                  'intersection_id': 'main-st',
                  'arrival_time': 40,
                  'signal_color': 'green',
                  'may_cross': True,
                  'next_crossing_time': 40,
                  'wait_seconds': 0},
                 {'arrival_id': 'a-06',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 26,
                  'signal_color': 'red',
                  'may_cross': False,
                  'next_crossing_time': 27,
                  'wait_seconds': 1},
                 {'arrival_id': 'a-07',
                  'intersection_id': 'main-st',
                  'arrival_time': 60,
                  'signal_color': 'yellow',
                  'may_cross': False,
                  'next_crossing_time': 80,
                  'wait_seconds': 20},
                 {'arrival_id': 'a-08',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 37,
                  'signal_color': 'yellow',
                  'may_cross': False,
                  'next_crossing_time': 47,
                  'wait_seconds': 10},
                 {'arrival_id': 'a-09',
                  'intersection_id': 'main-st',
                  'arrival_time': 79,
                  'signal_color': 'red',
                  'may_cross': False,
                  'next_crossing_time': 80,
                  'wait_seconds': 1},
                 {'arrival_id': 'a-10',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 47,
                  'signal_color': 'green',
                  'may_cross': True,
                  'next_crossing_time': 47,
                  'wait_seconds': 0},
                 {'arrival_id': 'a-11',
                  'intersection_id': 'main-st',
                  'arrival_time': 80,
                  'signal_color': 'green',
                  'may_cross': True,
                  'next_crossing_time': 80,
                  'wait_seconds': 0},
                 {'arrival_id': 'a-12',
                  'intersection_id': 'oak-ave',
                  'arrival_time': 20,
                  'signal_color': 'red',
                  'may_cross': False,
                  'next_crossing_time': 27,
                  'wait_seconds': 7}]}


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
