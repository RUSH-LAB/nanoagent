"""Use case 001 of duplicate-bridge-scorer: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/duplicate-bridge-scorer/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'session': 'riverside-2026-10-06',
                 'board': 9,
                 'top': 6,
                 'rows': [{'table': 1, 'ns_score': -600, 'ns_mp': 4.5, 'ew_mp': 1.5},
                          {'table': 2, 'ns_score': -620, 'ns_mp': 2.5, 'ew_mp': 3.5},
                          {'table': 3, 'ns_score': -600, 'ns_mp': 4.5, 'ew_mp': 1.5},
                          {'table': 4, 'ns_score': -620, 'ns_mp': 2.5, 'ew_mp': 3.5},
                          {'table': 5, 'ns_score': -650, 'ns_mp': 1.0, 'ew_mp': 5.0},
                          {'table': 6, 'ns_score': 100, 'ns_mp': 6.0, 'ew_mp': 0.0},
                          {'table': 8, 'ns_score': -790, 'ns_mp': 0.0, 'ew_mp': 6.0}],
                 'path': 'scores/riverside-2026-10-06-board9.json'},
 'scores/riverside-2026-10-06-board9.json': {'session': 'riverside-2026-10-06',
                                             'board': 9,
                                             'top': 6,
                                             'rows': [{'table': 1,
                                                       'ns_score': -600,
                                                       'ns_mp': 4.5,
                                                       'ew_mp': 1.5},
                                                      {'table': 2,
                                                       'ns_score': -620,
                                                       'ns_mp': 2.5,
                                                       'ew_mp': 3.5},
                                                      {'table': 3,
                                                       'ns_score': -600,
                                                       'ns_mp': 4.5,
                                                       'ew_mp': 1.5},
                                                      {'table': 4,
                                                       'ns_score': -620,
                                                       'ns_mp': 2.5,
                                                       'ew_mp': 3.5},
                                                      {'table': 5,
                                                       'ns_score': -650,
                                                       'ns_mp': 1.0,
                                                       'ew_mp': 5.0},
                                                      {'table': 6,
                                                       'ns_score': 100,
                                                       'ns_mp': 6.0,
                                                       'ew_mp': 0.0},
                                                      {'table': 8,
                                                       'ns_score': -790,
                                                       'ns_mp': 0.0,
                                                       'ew_mp': 6.0}]}}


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
