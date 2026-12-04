"""Use case 001 of word-search-coordinate-solver: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/word-search-coordinate-solver/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'solutions': [{'word': 'AB',
                'found': True,
                'start_row': 1,
                'start_column': 1,
                'end_row': 1,
                'end_column': 2,
                'direction': 'E'},
               {'word': 'BCD',
                'found': True,
                'start_row': 1,
                'start_column': 2,
                'end_row': 3,
                'end_column': 2,
                'direction': 'S'},
               {'word': 'AD',
                'found': True,
                'start_row': 1,
                'start_column': 4,
                'end_row': 2,
                'end_column': 3,
                'direction': 'SW'},
               {'word': 'AC',
                'found': True,
                'start_row': 1,
                'start_column': 1,
                'end_row': 2,
                'end_column': 2,
                'direction': 'SE'},
               {'word': 'DA',
                'found': True,
                'start_row': 2,
                'start_column': 3,
                'end_row': 1,
                'end_column': 4,
                'direction': 'NE'},
               {'word': 'BA',
                'found': True,
                'start_row': 1,
                'start_column': 2,
                'end_row': 1,
                'end_column': 1,
                'direction': 'W'},
               {'word': 'CDA',
                'found': True,
                'start_row': 1,
                'start_column': 3,
                'end_row': 3,
                'end_column': 3,
                'direction': 'S'},
               {'word': 'ABCD',
                'found': True,
                'start_row': 1,
                'start_column': 1,
                'end_row': 4,
                'end_column': 1,
                'direction': 'S'},
               {'word': 'A',
                'found': True,
                'start_row': 1,
                'start_column': 1,
                'end_row': 1,
                'end_column': 1,
                'direction': 'N'},
               {'word': 'BAB',
                'found': False,
                'start_row': None,
                'start_column': None,
                'end_row': None,
                'end_column': None,
                'direction': None}]}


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
