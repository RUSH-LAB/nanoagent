"""Use case 001 of tfidf-keyword-extract: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/tfidf-keyword-extract/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'terms': ['parser', 'tree', 'parsing', 'chart', 'grammar'], 'papers': 3},
 'rankings/edge-cases-c0-2020-2021-collection.json': {'ranking_id': 'edge-cases-c0-2020-2021-collection',
                                                      'paper_set_id': 'edge-cases-c0-2020-2021',
                                                      'idf_scope': 'collection',
                                                      'selected_papers': 3,
                                                      'scope_papers': 10,
                                                      'returned': 5,
                                                      'terms': [['parser', 4, 3],
                                                                ['tree', 4, 3],
                                                                ['parsing', 3, 3],
                                                                ['chart', 2, 2],
                                                                ['grammar', 2, 2],
                                                                ['lattice', 2, 2],
                                                                ['add', 1, 1],
                                                                ['build', 1, 1],
                                                                ['error', 1, 1],
                                                                ['help', 1, 1],
                                                                ['misread', 1, 1],
                                                                ['reduce', 1, 1],
                                                                ['scored', 1, 1],
                                                                ['shift', 1, 1],
                                                                ['study', 1, 1],
                                                                ['oracle', 1, 2],
                                                                ['read', 1, 4],
                                                                ['corpus', 3, 10]]},
 'selections/edge-cases-c0-2020-2021.json': {'paper_set_id': 'edge-cases-c0-2020-2021',
                                             'dataset': 'edge-cases',
                                             'concept': 'parsing',
                                             'first_year': 2020,
                                             'last_year': 2021,
                                             'paper_ids': ['edge.1', 'edge.2', 'edge.5']}}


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
