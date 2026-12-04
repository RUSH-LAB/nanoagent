"""Use case 001 of ce52-booklet-page-imposer: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ce52-booklet-page-imposer/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'run': '0123456789abcdef0123456789abcdef',
                 'task': {'pages': ['Cover',
                                    '  Two  ',
                                    '章三',
                                    'Draft v2',
                                    'notes',
                                    'Page 6',
                                    '7',
                                    'EIGHT',
                                    'ix',
                                    '10']},
                 'sheets': [{'sheet': 1,
                             'front_left': '__BLANK__',
                             'front_right': 'Cover',
                             'back_left': '  Two  ',
                             'back_right': '__BLANK__'},
                            {'sheet': 2,
                             'front_left': '10',
                             'front_right': '章三',
                             'back_left': 'Draft v2',
                             'back_right': 'ix'},
                            {'sheet': 3,
                             'front_left': 'EIGHT',
                             'front_right': 'notes',
                             'back_left': 'Page 6',
                             'back_right': '7'}]},
 'booklets/0123456789abcdef0123456789abcdef.read.json': {'run': '0123456789abcdef0123456789abcdef',
                                                         'task': {'pages': ['Cover',
                                                                            '  Two  ',
                                                                            '章三',
                                                                            'Draft v2',
                                                                            'notes',
                                                                            'Page 6',
                                                                            '7',
                                                                            'EIGHT',
                                                                            'ix',
                                                                            '10']},
                                                         'padded_pages': ['Cover',
                                                                          '  Two  ',
                                                                          '章三',
                                                                          'Draft v2',
                                                                          'notes',
                                                                          'Page 6',
                                                                          '7',
                                                                          'EIGHT',
                                                                          'ix',
                                                                          '10',
                                                                          '__BLANK__',
                                                                          '__BLANK__'],
                                                         'sheet_count': 3},
 'booklets/0123456789abcdef0123456789abcdef.json': {'run': '0123456789abcdef0123456789abcdef',
                                                    'task': {'pages': ['Cover',
                                                                       '  Two  ',
                                                                       '章三',
                                                                       'Draft v2',
                                                                       'notes',
                                                                       'Page 6',
                                                                       '7',
                                                                       'EIGHT',
                                                                       'ix',
                                                                       '10']},
                                                    'sheets': [{'sheet': 1,
                                                                'front_left': '__BLANK__',
                                                                'front_right': 'Cover',
                                                                'back_left': '  Two  ',
                                                                'back_right': '__BLANK__'},
                                                               {'sheet': 2,
                                                                'front_left': '10',
                                                                'front_right': '章三',
                                                                'back_left': 'Draft v2',
                                                                'back_right': 'ix'},
                                                               {'sheet': 3,
                                                                'front_left': 'EIGHT',
                                                                'front_right': 'notes',
                                                                'back_left': 'Page 6',
                                                                'back_right': '7'}]}}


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
