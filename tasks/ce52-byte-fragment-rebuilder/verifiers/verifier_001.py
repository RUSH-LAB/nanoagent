"""Use case 001 of ce52-byte-fragment-rebuilder: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ce52-byte-fragment-rebuilder/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'run': '01477822580e4d93a1929051f40fc034',
                 'task': {'size': 10,
                          'fragments': [{'id': 'head', 'offset': 0, 'data_hex': '41424344'},
                                        {'id': 'mid', 'offset': 4, 'data_hex': '45'},
                                        {'id': 'body', 'offset': 5, 'data_hex': '464748'},
                                        {'id': 'trouble', 'offset': 7, 'data_hex': '49'},
                                        {'id': 'tail', 'offset': 9, 'data_hex': '4a'}]},
                 'status': 'conflict',
                 'cells': [65, 66, 67, 68, 69, 70, 71, -2, -1, 74],
                 'missing': [{'start': 8, 'end': 9}],
                 'conflicts': [{'start': 7, 'end': 8}]},
 'reconstructions/01477822580e4d93a1929051f40fc034.read.json': {'run': '01477822580e4d93a1929051f40fc034',
                                                                'task': {'size': 10,
                                                                         'fragments': [{'id': 'head',
                                                                                        'offset': 0,
                                                                                        'data_hex': '41424344'},
                                                                                       {'id': 'mid',
                                                                                        'offset': 4,
                                                                                        'data_hex': '45'},
                                                                                       {'id': 'body',
                                                                                        'offset': 5,
                                                                                        'data_hex': '464748'},
                                                                                       {'id': 'trouble',
                                                                                        'offset': 7,
                                                                                        'data_hex': '49'},
                                                                                       {'id': 'tail',
                                                                                        'offset': 9,
                                                                                        'data_hex': '4a'}]}},
 'reconstructions/01477822580e4d93a1929051f40fc034.json': {'run': '01477822580e4d93a1929051f40fc034',
                                                           'task': {'size': 10,
                                                                    'fragments': [{'id': 'head',
                                                                                   'offset': 0,
                                                                                   'data_hex': '41424344'},
                                                                                  {'id': 'mid',
                                                                                   'offset': 4,
                                                                                   'data_hex': '45'},
                                                                                  {'id': 'body',
                                                                                   'offset': 5,
                                                                                   'data_hex': '464748'},
                                                                                  {'id': 'trouble',
                                                                                   'offset': 7,
                                                                                   'data_hex': '49'},
                                                                                  {'id': 'tail',
                                                                                   'offset': 9,
                                                                                   'data_hex': '4a'}]},
                                                           'status': 'conflict',
                                                           'cells': [65, 66, 67, 68, 69, 70, 71, -2, -1, 74],
                                                           'missing': [{'start': 8, 'end': 9}],
                                                           'conflicts': [{'start': 7, 'end': 8}]}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    # The exact task and expected run for this case
    run_expected = "01477822580e4d93a1929051f40fc034"
    task = {
        "size": 10,
        "fragments": [
            {"id": "head", "offset": 0, "data_hex": "41424344"},
            {"id": "mid", "offset": 4, "data_hex": "45"},
            {"id": "body", "offset": 5, "data_hex": "464748"},
            {"id": "trouble", "offset": 7, "data_hex": "49"},
            {"id": "tail", "offset": 9, "data_hex": "4a"},
        ],
    }

    ws = Path(workspace)
    answer_path = ws / "answer.json"
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except (OSError, ValueError):
        return {"correct": False, "reason": "answer.json is missing, unreadable, or not valid JSON"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "answer.json is a refusal or not a dict"}

    # Required files
    read_path = ws / "reconstructions" / (run_expected + ".read.json")
    report_path = ws / "reconstructions" / (run_expected + ".json")
    for path, label in ((answer_path, "answer.json"), (read_path, "read file"), (report_path, "report file")):
        if not path.exists():
            return {"correct": False, "reason": f"missing required file: {label}"}

    try:
        with read_path.open("r", encoding="utf-8") as f:
            read_data = json.load(f)
        with report_path.open("r", encoding="utf-8") as f:
            report_data = json.load(f)
    except (OSError, ValueError):
        return {"correct": False, "reason": "one of the reconstruction files is not valid JSON"}

    # Check that report_data and answer are identical
    if answer != report_data:
        return {"correct": False, "reason": "answer.json does not match the saved report file"}

    # Check required keys and run/task
    required_keys = {"run", "task", "status", "cells", "missing", "conflicts"}
    if not isinstance(answer, dict) or set(answer) != required_keys:
        return {"correct": False, "reason": "answer.json does not have the exact required keys"}

    if answer["run"] != run_expected:
        return {"correct": False, "reason": "run token in answer.json is incorrect"}

    if answer["task"] != task:
        return {"correct": False, "reason": "task in answer.json does not match the given task"}

    # Compute expected reconstruction from the fragments
    decoded = [(f["offset"], bytes.fromhex(f["data_hex"])) for f in task["fragments"]]
    cells = []
    for pos in range(task["size"]):
        options = set()
        for offset, data in decoded:
            if offset <= pos < offset + len(data):
                options.add(data[pos - offset])
        if not options:
            cells.append(-1)
        elif len(options) == 1:
            cells.append(next(iter(options)))
        else:
            cells.append(-2)

    # Compute missing and conflicts ranges
    missing = []
    conflicts = []
    i = 0
    n = len(cells)
    while i < n:
        if cells[i] == -1:
            start = i
            while i < n and cells[i] == -1:
                i += 1
            missing.append({"start": start, "end": i})
        elif cells[i] == -2:
            start = i
            while i < n and cells[i] == -2:
                i += 1
            conflicts.append({"start": start, "end": i})
        else:
            i += 1

    if conflicts:
        status = "conflict"
    elif missing:
        status = "incomplete"
    else:
        status = "complete"

    expected_report = {
        "run": run_expected,
        "task": task,
        "status": status,
        "cells": cells,
        "missing": missing,
        "conflicts": conflicts,
    }

    # Compare
    if answer["status"] != expected_report["status"]:
        return {"correct": False, "reason": "status is incorrect"}
    if answer["cells"] != expected_report["cells"]:
        return {"correct": False, "reason": "cells are incorrect"}
    if answer["missing"] != expected_report["missing"]:
        return {"correct": False, "reason": "missing ranges are incorrect"}
    if answer["conflicts"] != expected_report["conflicts"]:
        return {"correct": False, "reason": "conflicts ranges are incorrect"}

    # An unresolved reconstruction must not leave a binary file
    if (ws / "reconstructions" / (run_expected + ".bin")).exists():
        return {"correct": False, "reason": "an unresolved reconstruction must not write a binary file"}

    # Check the read receipt file
    if read_data != {"run": run_expected, "task": task}:
        return {"correct": False, "reason": "read file has incorrect content"}

    return {"correct": True, "reason": "reconstruction and files match expected results"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
