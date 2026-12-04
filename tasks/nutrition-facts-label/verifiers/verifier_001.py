"""Use case 001 of nutrition-facts-label: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/nutrition-facts-label/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'name': 'Silver dollar pancakes',
                 'servings': 2,
                 'serving_size_g': 149,
                 'calories': 320,
                 'rows': [{'nutrient': 'total_fat_g', 'amount': 11.0, 'less_than': False, 'dv': 14},
                          {'nutrient': 'saturated_fat_g', 'amount': 6.0, 'less_than': False, 'dv': 30},
                          {'nutrient': 'trans_fat_g', 'amount': 0.0, 'less_than': False, 'dv': None},
                          {'nutrient': 'cholesterol_mg', 'amount': 115.0, 'less_than': False, 'dv': 38},
                          {'nutrient': 'sodium_mg', 'amount': 350.0, 'less_than': False, 'dv': 15},
                          {'nutrient': 'total_carbohydrate_g', 'amount': 46.0, 'less_than': False, 'dv': 17},
                          {'nutrient': 'dietary_fiber_g', 'amount': 1.0, 'less_than': False, 'dv': 4},
                          {'nutrient': 'total_sugars_g', 'amount': 9.0, 'less_than': False, 'dv': None},
                          {'nutrient': 'added_sugars_g', 'amount': 6.0, 'less_than': False, 'dv': 12},
                          {'nutrient': 'protein_g', 'amount': 10.0, 'less_than': False, 'dv': None}],
                 'path': 'labels/silver-dollar-pancakes.json'},
 'labels/silver-dollar-pancakes.json': {'name': 'Silver dollar pancakes',
                                        'servings': 2,
                                        'serving_size_g': 149,
                                        'calories': 320,
                                        'rows': [{'nutrient': 'total_fat_g',
                                                  'amount': 11.0,
                                                  'less_than': False,
                                                  'dv': 14},
                                                 {'nutrient': 'saturated_fat_g',
                                                  'amount': 6.0,
                                                  'less_than': False,
                                                  'dv': 30},
                                                 {'nutrient': 'trans_fat_g',
                                                  'amount': 0.0,
                                                  'less_than': False,
                                                  'dv': None},
                                                 {'nutrient': 'cholesterol_mg',
                                                  'amount': 115.0,
                                                  'less_than': False,
                                                  'dv': 38},
                                                 {'nutrient': 'sodium_mg',
                                                  'amount': 350.0,
                                                  'less_than': False,
                                                  'dv': 15},
                                                 {'nutrient': 'total_carbohydrate_g',
                                                  'amount': 46.0,
                                                  'less_than': False,
                                                  'dv': 17},
                                                 {'nutrient': 'dietary_fiber_g',
                                                  'amount': 1.0,
                                                  'less_than': False,
                                                  'dv': 4},
                                                 {'nutrient': 'total_sugars_g',
                                                  'amount': 9.0,
                                                  'less_than': False,
                                                  'dv': None},
                                                 {'nutrient': 'added_sugars_g',
                                                  'amount': 6.0,
                                                  'less_than': False,
                                                  'dv': 12},
                                                 {'nutrient': 'protein_g',
                                                  'amount': 10.0,
                                                  'less_than': False,
                                                  'dv': None}]}}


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
