"""Use case 001 of mcq-grading: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/mcq-grading/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'path': 'reports/grades.json',
                 'report': {'students': [{'name': 'Synthetic Student 01',
                                          'marks': [{'question_number': 1,
                                                     'response': 'LITTLE OR NO AUTOCORELATION',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 2,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 3,
                                                     'response': 'EUCLIDEAN DISTANCE',
                                                     'correct_answer': 'A',
                                                     'points': 0},
                                                    {'question_number': 4,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 5,
                                                     'response': 'B',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 6,
                                                     'response': 'STACKING',
                                                     'correct_answer': 'A',
                                                     'points': 0},
                                                    {'question_number': 7,
                                                     'response': 'A',
                                                     'correct_answer': 'A',
                                                     'points': 1},
                                                    {'question_number': 8,
                                                     'response': 'E',
                                                     'correct_answer': 'C',
                                                     'points': 0},
                                                    {'question_number': 9,
                                                     'response': 'A',
                                                     'correct_answer': 'A',
                                                     'points': 1},
                                                    {'question_number': 10,
                                                     'response': 'B',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 11,
                                                     'response': 'B',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 12,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 13,
                                                     'response': '',
                                                     'correct_answer': 'B',
                                                     'points': 0},
                                                    {'question_number': 14,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 15,
                                                     'response': 'B',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 16,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 17,
                                                     'response': 'FALSE',
                                                     'correct_answer': 'B',
                                                     'points': 1},
                                                    {'question_number': 18,
                                                     'response': 'C',
                                                     'correct_answer': 'C',
                                                     'points': 1},
                                                    {'question_number': 19,
                                                     'response': 'A',
                                                     'correct_answer': 'B',
                                                     'points': 0},
                                                    {'question_number': 20,
                                                     'response': 'B',
                                                     'correct_answer': 'B',
                                                     'points': 1}],
                                          'score': 15,
                                          'possible': 20}],
                            'total_score': 15,
                            'total_possible': 20}},
 'reports/grades.json': {'students': [{'name': 'Synthetic Student 01',
                                       'marks': [{'question_number': 1,
                                                  'response': 'LITTLE OR NO AUTOCORELATION',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 2,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 3,
                                                  'response': 'EUCLIDEAN DISTANCE',
                                                  'correct_answer': 'A',
                                                  'points': 0},
                                                 {'question_number': 4,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 5,
                                                  'response': 'B',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 6,
                                                  'response': 'STACKING',
                                                  'correct_answer': 'A',
                                                  'points': 0},
                                                 {'question_number': 7,
                                                  'response': 'A',
                                                  'correct_answer': 'A',
                                                  'points': 1},
                                                 {'question_number': 8,
                                                  'response': 'E',
                                                  'correct_answer': 'C',
                                                  'points': 0},
                                                 {'question_number': 9,
                                                  'response': 'A',
                                                  'correct_answer': 'A',
                                                  'points': 1},
                                                 {'question_number': 10,
                                                  'response': 'B',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 11,
                                                  'response': 'B',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 12,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 13,
                                                  'response': '',
                                                  'correct_answer': 'B',
                                                  'points': 0},
                                                 {'question_number': 14,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 15,
                                                  'response': 'B',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 16,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 17,
                                                  'response': 'FALSE',
                                                  'correct_answer': 'B',
                                                  'points': 1},
                                                 {'question_number': 18,
                                                  'response': 'C',
                                                  'correct_answer': 'C',
                                                  'points': 1},
                                                 {'question_number': 19,
                                                  'response': 'A',
                                                  'correct_answer': 'B',
                                                  'points': 0},
                                                 {'question_number': 20,
                                                  'response': 'B',
                                                  'correct_answer': 'B',
                                                  'points': 1}],
                                       'score': 15,
                                       'possible': 20}],
                         'total_score': 15,
                         'total_possible': 20}}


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
