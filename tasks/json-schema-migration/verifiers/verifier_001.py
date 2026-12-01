"""Use case 001 of json-schema-migration: are the files in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/json-schema-migration/verifiers/verifier_001.py <workspace>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'batch': 'international',
                 'path': 'reports/result-55bee9ba6fccb9cd6ea3de06217f098ce1c1efbf99329dbe7b7cf870457b7294.json',
                 'digest': '55bee9ba6fccb9cd6ea3de06217f098ce1c1efbf99329dbe7b7cf870457b7294',
                 'count': 3},
 'reports/result-55bee9ba6fccb9cd6ea3de06217f098ce1c1efbf99329dbe7b7cf870457b7294.json': {'batch': 'international',
                                                                                          'records': [{'country_code': 'PL',
                                                                                                       'display_name': 'Marie '
                                                                                                                       'Curie',
                                                                                                       'email': 'marie@example.pl',
                                                                                                       'enabled': False,
                                                                                                       'postal_code': '00-001',
                                                                                                       'user_id': 7},
                                                                                                      {'country_code': 'DK',
                                                                                                       'display_name': 'Niels '
                                                                                                                       'Bohr',
                                                                                                       'email': 'niels@example.dk',
                                                                                                       'enabled': True,
                                                                                                       'postal_code': '0100',
                                                                                                       'user_id': 8},
                                                                                                      {'country_code': 'CN',
                                                                                                       'display_name': '李 '
                                                                                                                       '雷',
                                                                                                       'email': 'lei@example.cn',
                                                                                                       'enabled': False,
                                                                                                       'postal_code': '00100',
                                                                                                       'user_id': 9}]}}


def check(workspace):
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
