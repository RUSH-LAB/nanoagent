"""Use case 001 of group-stage-standings: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/group-stage-standings/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'tournament': 'atlantic-cup-2026',
                 'group': 'C',
                 'through_matchday': 3,
                 'ruleset': 'uefa',
                 'rows': [{'position': 1,
                           'team': 'Kelmora',
                           'played': 3,
                           'won': 2,
                           'drawn': 0,
                           'lost': 1,
                           'goals_for': 3,
                           'goals_against': 2,
                           'goal_difference': 1,
                           'points': 6,
                           'fair_play': -3},
                          {'position': 2,
                           'team': 'Jorvale',
                           'played': 3,
                           'won': 2,
                           'drawn': 0,
                           'lost': 1,
                           'goals_for': 3,
                           'goals_against': 2,
                           'goal_difference': 1,
                           'points': 6,
                           'fair_play': -2},
                          {'position': 3,
                           'team': 'Istrena',
                           'played': 3,
                           'won': 2,
                           'drawn': 0,
                           'lost': 1,
                           'goals_for': 3,
                           'goals_against': 2,
                           'goal_difference': 1,
                           'points': 6,
                           'fair_play': -6},
                          {'position': 4,
                           'team': 'Lunessa',
                           'played': 3,
                           'won': 0,
                           'drawn': 0,
                           'lost': 3,
                           'goals_for': 1,
                           'goals_against': 4,
                           'goal_difference': -3,
                           'points': 0,
                           'fair_play': -8}],
                 'qualified': ['Kelmora', 'Jorvale'],
                 'path': 'standings/atlantic-cup-2026-C-md3-uefa.json'},
 'standings/atlantic-cup-2026-C-md3-uefa.json': {'tournament': 'atlantic-cup-2026',
                                                 'group': 'C',
                                                 'through_matchday': 3,
                                                 'ruleset': 'uefa',
                                                 'rows': [{'position': 1,
                                                           'team': 'Kelmora',
                                                           'played': 3,
                                                           'won': 2,
                                                           'drawn': 0,
                                                           'lost': 1,
                                                           'goals_for': 3,
                                                           'goals_against': 2,
                                                           'goal_difference': 1,
                                                           'points': 6,
                                                           'fair_play': -3},
                                                          {'position': 2,
                                                           'team': 'Jorvale',
                                                           'played': 3,
                                                           'won': 2,
                                                           'drawn': 0,
                                                           'lost': 1,
                                                           'goals_for': 3,
                                                           'goals_against': 2,
                                                           'goal_difference': 1,
                                                           'points': 6,
                                                           'fair_play': -2},
                                                          {'position': 3,
                                                           'team': 'Istrena',
                                                           'played': 3,
                                                           'won': 2,
                                                           'drawn': 0,
                                                           'lost': 1,
                                                           'goals_for': 3,
                                                           'goals_against': 2,
                                                           'goal_difference': 1,
                                                           'points': 6,
                                                           'fair_play': -6},
                                                          {'position': 4,
                                                           'team': 'Lunessa',
                                                           'played': 3,
                                                           'won': 0,
                                                           'drawn': 0,
                                                           'lost': 3,
                                                           'goals_for': 1,
                                                           'goals_against': 4,
                                                           'goal_difference': -3,
                                                           'points': 0,
                                                           'fair_play': -8}],
                                                 'qualified': ['Kelmora', 'Jorvale']}}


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
