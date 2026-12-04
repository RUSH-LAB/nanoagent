"""Use case 001 of concept-gap-detection: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/concept-gap-detection/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'pairs': [{'a': 'apart-a', 'b': 'apart-b'},
                           {'a': 'at-floor', 'b': 'floor-mate'},
                           {'a': 'ceiling-a', 'b': 'ceiling-b'}]},
 'candidates/edge-cases-m4-t0.800-j0.250-b60/edge-cases-r1.json': {'signature_id': 'edge-cases-r1',
                                                                   'dataset': 'edge-cases',
                                                                   'rows': 1,
                                                                   'min_papers': 4,
                                                                   'threshold': '0.80',
                                                                   'pairs': [[0, 'apart-a', 'apart-b', 9],
                                                                             [0,
                                                                              'at-floor',
                                                                              'floor-mate',
                                                                              10],
                                                                             [1, 'above-a', 'above-b', 14],
                                                                             [1,
                                                                              'ceiling-a',
                                                                              'ceiling-b',
                                                                              10],
                                                                             [1, 'close-a', 'close-b', 12],
                                                                             [1, 'twin-a', 'twin-b', 10]]},
 'ledgers/edge-cases-m4-t0.800-j0.250-b60.json': {'dataset': 'edge-cases',
                                                  'min_papers': 4,
                                                  'threshold': '0.80',
                                                  'max_jaccard': '0.25',
                                                  'cost_budget': 60,
                                                  'frequent_postings': 87,
                                                  'signatures': [{'signature_id': 'edge-cases-r1',
                                                                  'rows': 1,
                                                                  'charged': 1}],
                                                  'checks': [{'signature_id': 'edge-cases-r1',
                                                              'start_rank': 1,
                                                              'count': 5,
                                                              'checked': [['apart-a', 'apart-b'],
                                                                          ['at-floor', 'floor-mate'],
                                                                          ['above-a', 'above-b'],
                                                                          ['ceiling-a', 'ceiling-b'],
                                                                          ['close-a', 'close-b']],
                                                              'skipped': 0,
                                                              'charged': 55,
                                                              'gaps': [{'a': 'apart-a',
                                                                        'b': 'apart-b',
                                                                        'intersection': 0,
                                                                        'union': 9},
                                                                       {'a': 'at-floor',
                                                                        'b': 'floor-mate',
                                                                        'intersection': 0,
                                                                        'union': 10},
                                                                       {'a': 'ceiling-a',
                                                                        'b': 'ceiling-b',
                                                                        'intersection': 2,
                                                                        'union': 8}]}]}}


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
