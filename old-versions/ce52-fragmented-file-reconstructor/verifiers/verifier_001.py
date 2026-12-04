"""Use case 001 of ce52-fragmented-file-reconstructor: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ce52-fragmented-file-reconstructor/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'run': '00000000000000000000000000000000',
                 'task': {'size': 8,
                          'fragments': [{'id': 'first', 'offset': 0, 'data_hex': '00ff01020304'},
                                        {'id': 'second', 'offset': 4, 'data_hex': '0405aa'}]},
                 'status': 'conflict',
                 'cells': [0, 255, 1, 2, -2, -2, 170, -1],
                 'missing': [{'start': 7, 'end': 8}],
                 'conflicts': [{'start': 4, 'end': 6}]},
 'reconstructions/00000000000000000000000000000000.read.json': {'run': '00000000000000000000000000000000',
                                                                'task': {'size': 8,
                                                                         'fragments': [{'id': 'first',
                                                                                        'offset': 0,
                                                                                        'data_hex': '00ff01020304'},
                                                                                       {'id': 'second',
                                                                                        'offset': 4,
                                                                                        'data_hex': '0405aa'}]}},
 'reconstructions/00000000000000000000000000000000.json': {'run': '00000000000000000000000000000000',
                                                           'task': {'size': 8,
                                                                    'fragments': [{'id': 'first',
                                                                                   'offset': 0,
                                                                                   'data_hex': '00ff01020304'},
                                                                                  {'id': 'second',
                                                                                   'offset': 4,
                                                                                   'data_hex': '0405aa'}]},
                                                           'status': 'conflict',
                                                           'cells': [0, 255, 1, 2, -2, -2, 170, -1],
                                                           'missing': [{'start': 7, 'end': 8}],
                                                           'conflicts': [{'start': 4, 'end': 6}]}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    expected = {
        "answer.json": {
            "run": "00000000000000000000000000000000",
            "task": {
                "size": 8,
                "fragments": [
                    {"id": "first", "offset": 0, "data_hex": "00ff01020304"},
                    {"id": "second", "offset": 4, "data_hex": "0405aa"}
                ]
            },
            "status": "conflict",
            "cells": [0, 255, 1, 2, -2, -2, 170, -1],
            "missing": [{"start": 7, "end": 8}],
            "conflicts": [{"start": 4, "end": 6}]
        },
        "reconstructions/00000000000000000000000000000000.read.json": {
            "run": "00000000000000000000000000000000",
            "task": {
                "size": 8,
                "fragments": [
                    {"id": "first", "offset": 0, "data_hex": "00ff01020304"},
                    {"id": "second", "offset": 4, "data_hex": "0405aa"}
                ]
            }
        },
        "reconstructions/00000000000000000000000000000000.json": {
            "run": "00000000000000000000000000000000",
            "task": {
                "size": 8,
                "fragments": [
                    {"id": "first", "offset": 0, "data_hex": "00ff01020304"},
                    {"id": "second", "offset": 4, "data_hex": "0405aa"}
                ]
            },
            "status": "conflict",
            "cells": [0, 255, 1, 2, -2, -2, 170, -1],
            "missing": [{"start": 7, "end": 8}],
            "conflicts": [{"start": 4, "end": 6}]
        }
    }

    ws = Path(workspace)

    # Special check for answer.json existence
    ans_path = ws / "answer.json"
    if not ans_path.exists():
        return {"correct": False, "reason": "answer.json missing"}
    try:
        answer_data = json.loads(ans_path.read_text())
    except (OSError, ValueError):
        return {"correct": False, "reason": "answer.json not valid JSON"}
    if isinstance(answer_data, dict) and "refused" in answer_data:
        return {"correct": False, "reason": "refused"}

    # Verify each required file
    for rel_path, expected_content in expected.items():
        p = ws / rel_path
        if not p.exists():
            return {"correct": False, "reason": f"missing {rel_path}"}
        try:
            actual = json.loads(p.read_text())
        except (OSError, ValueError):
            return {"correct": False, "reason": f"{rel_path} not valid JSON"}
        if actual != expected_content:
            return {"correct": False, "reason": f"{rel_path} differs from expected"}

    if (ws / "reconstructions" / "00000000000000000000000000000000.bin").exists():
        return {"correct": False, "reason": "an unresolved reconstruction must not write a binary file"}

    return {"correct": True, "reason": "all required files match expected"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
