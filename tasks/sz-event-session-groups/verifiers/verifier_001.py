"""Use case 001 of sz-event-session-groups: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sz-event-session-groups/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'path': 'cases/alpha.json',
                 'records': [{'user': 'alice', 'start': 0, 'end': 10, 'event_ids': ['a1', 'a2', 'a3', 'a4']},
                             {'user': 'alice', 'start': 21, 'end': 21, 'event_ids': ['a5']},
                             {'user': 'bob', 'start': 100, 'end': 120, 'event_ids': ['b1', 'b2', 'b3']},
                             {'user': 'bob', 'start': 141, 'end': 150, 'event_ids': ['b4', 'b5']},
                             {'user': 'carol', 'start': 50, 'end': 60, 'event_ids': ['c1', 'c2', 'c3']},
                             {'user': 'carol', 'start': 80, 'end': 80, 'event_ids': ['c4']}],
                 'total': 6},
 'cases/alpha.json': {'records': [{'end': 10,
                                   'event_ids': ['a1', 'a2', 'a3', 'a4'],
                                   'start': 0,
                                   'user': 'alice'},
                                  {'end': 21, 'event_ids': ['a5'], 'start': 21, 'user': 'alice'},
                                  {'end': 120, 'event_ids': ['b1', 'b2', 'b3'], 'start': 100, 'user': 'bob'},
                                  {'end': 150, 'event_ids': ['b4', 'b5'], 'start': 141, 'user': 'bob'},
                                  {'end': 60, 'event_ids': ['c1', 'c2', 'c3'], 'start': 50, 'user': 'carol'},
                                  {'end': 80, 'event_ids': ['c4'], 'start': 80, 'user': 'carol'}],
                      'total': 6}}


def check(run):
    workspace = Path(run) / "workspace"
    pending = []
    for name in reversed(list(EXPECTED)):
        try:
            text = (Path(workspace) / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            return {"correct": False, "reason": f"there is no {name}"}
        except UnicodeDecodeError:
            return {"correct": False, "reason": f"{name} is not UTF-8 text"}
        try:
            pending.append((name, json.loads(text) if name.endswith(".json") else text, EXPECTED[name]))
        except json.JSONDecodeError as error:
            return {"correct": False, "reason": f"{name} is not JSON: {error}"}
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
    return {"correct": True, "reason": "every file equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
