"""Use case 001 of degree-audit-checker: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/degree-audit-checker/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'requirements': [{'requirement': 'core',
                                   'satisfied': False,
                                   'courses': ['COMP 140', 'DSCI 301', 'MATH 355'],
                                   'missing': 1},
                                  {'requirement': 'programming',
                                   'satisfied': True,
                                   'courses': ['COMP 215'],
                                   'missing': 0},
                                  {'requirement': 'modeling',
                                   'satisfied': True,
                                   'courses': ['STAT 405', 'STAT 421'],
                                   'missing': 0},
                                  {'requirement': 'learning',
                                   'satisfied': True,
                                   'courses': ['STAT 413'],
                                   'missing': 0},
                                  {'requirement': 'electives',
                                   'satisfied': False,
                                   'courses': ['ECON 309'],
                                   'missing': 6},
                                  {'requirement': 'domain',
                                   'satisfied': True,
                                   'courses': ['BIOS 325', 'PSYC 101'],
                                   'missing': 0},
                                  {'requirement': 'capstone',
                                   'satisfied': True,
                                   'courses': ['DSCI 435'],
                                   'missing': 0}],
                 'total_credits': 112,
                 'graduation_ready': False},
 'audit/data-science-ba-1.json': {'task': {'seed': 1, 'program': 'data-science-ba'},
                                  'placements': [{'course': 'DSCI 435', 'requirement': 'capstone'},
                                                 {'course': 'ECON 309', 'requirement': 'electives'},
                                                 {'course': 'STAT 405', 'requirement': 'modeling'},
                                                 {'course': 'STAT 413', 'requirement': 'learning'},
                                                 {'course': 'STAT 421', 'requirement': 'modeling'}],
                                  'audit': {'requirements': [{'requirement': 'core',
                                                              'satisfied': False,
                                                              'courses': ['COMP 140', 'DSCI 301', 'MATH 355'],
                                                              'missing': 1},
                                                             {'requirement': 'programming',
                                                              'satisfied': True,
                                                              'courses': ['COMP 215'],
                                                              'missing': 0},
                                                             {'requirement': 'modeling',
                                                              'satisfied': True,
                                                              'courses': ['STAT 405', 'STAT 421'],
                                                              'missing': 0},
                                                             {'requirement': 'learning',
                                                              'satisfied': True,
                                                              'courses': ['STAT 413'],
                                                              'missing': 0},
                                                             {'requirement': 'electives',
                                                              'satisfied': False,
                                                              'courses': ['ECON 309'],
                                                              'missing': 6},
                                                             {'requirement': 'domain',
                                                              'satisfied': True,
                                                              'courses': ['BIOS 325', 'PSYC 101'],
                                                              'missing': 0},
                                                             {'requirement': 'capstone',
                                                              'satisfied': True,
                                                              'courses': ['DSCI 435'],
                                                              'missing': 0}],
                                            'total_credits': 112,
                                            'graduation_ready': False}}}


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
