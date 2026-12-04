"""Use case 001 of gitignore-decision-explainer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/gitignore-decision-explainer/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'decisions': [{'path': 'app.log', 'status': 'ignored', 'winning_rule': 1, 'winning_pattern': '*.log'},
               {'path': 'important.log',
                'status': 'ignored',
                'winning_rule': 5,
                'winning_pattern': 'important.log'},
               {'path': 'cache/session.json',
                'status': 'ignored',
                'winning_rule': 2,
                'winning_pattern': 'cache/'},
               {'path': 'cache/keep.log',
                'status': 'included',
                'winning_rule': 3,
                'winning_pattern': '!cache/keep.log'},
               {'path': 'cache', 'status': 'ignored', 'winning_rule': 2, 'winning_pattern': 'cache/'},
               {'path': 'build/output.log',
                'status': 'ignored',
                'winning_rule': 7,
                'winning_pattern': '*out*'},
               {'path': 'build/readme.txt',
                'status': 'included',
                'winning_rule': None,
                'winning_pattern': None},
               {'path': 'src/output/data.txt',
                'status': 'ignored',
                'winning_rule': 7,
                'winning_pattern': '*out*'},
               {'path': 'src/notes', 'status': 'included', 'winning_rule': None, 'winning_pattern': None},
               {'path': 'output.log', 'status': 'ignored', 'winning_rule': 7, 'winning_pattern': '*out*'}]}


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
