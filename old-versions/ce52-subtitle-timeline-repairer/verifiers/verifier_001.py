"""Use case 001 of ce52-subtitle-timeline-repairer: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ce52-subtitle-timeline-repairer/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'run': '0123456789abcdef0123456789abcdef',
                 'task': {'case_id': 'edges', 'offset_ms': 60, 'duration_ms': 900, 'gap_ms': 50},
                 'subtitles': [{'id': 'touch', 'start_ms': 0, 'end_ms': 60, 'text': 'At zero.'},
                               {'id': 'cross', 'start_ms': 110, 'end_ms': 360, 'text': 'Across zero.'},
                               {'id': 'unicode', 'start_ms': 410, 'end_ms': 900, 'text': 'こんにちは — hello!'}],
                 'dropped_ids': ['first', 'out', 'late']},
 'reports/0123456789abcdef0123456789abcdef.read.json': {'run': '0123456789abcdef0123456789abcdef',
                                                        'task': {'case_id': 'edges',
                                                                 'offset_ms': 60,
                                                                 'duration_ms': 900,
                                                                 'gap_ms': 50},
                                                        'originals': [{'id': 'first',
                                                                       'start_ms': -2000,
                                                                       'end_ms': -100,
                                                                       'text': 'Before.'},
                                                                      {'id': 'touch',
                                                                       'start_ms': -100,
                                                                       'end_ms': 0,
                                                                       'text': 'At zero.'},
                                                                      {'id': 'cross',
                                                                       'start_ms': -50,
                                                                       'end_ms': 300,
                                                                       'text': 'Across zero.'},
                                                                      {'id': 'unicode',
                                                                       'start_ms': 300,
                                                                       'end_ms': 900,
                                                                       'text': 'こんにちは — hello!'},
                                                                      {'id': 'out',
                                                                       'start_ms': 10000,
                                                                       'end_ms': 14000,
                                                                       'text': 'Beyond.'},
                                                                      {'id': 'late',
                                                                       'start_ms': 100,
                                                                       'end_ms': 200,
                                                                       'text': 'Out of order.'}],
                                                        'candidates': [{'id': 'first',
                                                                        'start_ms': 0,
                                                                        'end_ms': 0,
                                                                        'text': 'Before.'},
                                                                       {'id': 'touch',
                                                                        'start_ms': 0,
                                                                        'end_ms': 60,
                                                                        'text': 'At zero.'},
                                                                       {'id': 'cross',
                                                                        'start_ms': 110,
                                                                        'end_ms': 360,
                                                                        'text': 'Across zero.'},
                                                                       {'id': 'unicode',
                                                                        'start_ms': 410,
                                                                        'end_ms': 900,
                                                                        'text': 'こんにちは — hello!'},
                                                                       {'id': 'out',
                                                                        'start_ms': 950,
                                                                        'end_ms': 900,
                                                                        'text': 'Beyond.'},
                                                                       {'id': 'late',
                                                                        'start_ms': 950,
                                                                        'end_ms': 260,
                                                                        'text': 'Out of order.'}]},
 'reports/0123456789abcdef0123456789abcdef.json': {'run': '0123456789abcdef0123456789abcdef',
                                                   'task': {'case_id': 'edges',
                                                            'offset_ms': 60,
                                                            'duration_ms': 900,
                                                            'gap_ms': 50},
                                                   'subtitles': [{'id': 'touch',
                                                                  'start_ms': 0,
                                                                  'end_ms': 60,
                                                                  'text': 'At zero.'},
                                                                 {'id': 'cross',
                                                                  'start_ms': 110,
                                                                  'end_ms': 360,
                                                                  'text': 'Across zero.'},
                                                                 {'id': 'unicode',
                                                                  'start_ms': 410,
                                                                  'end_ms': 900,
                                                                  'text': 'こんにちは — hello!'}],
                                                   'dropped_ids': ['first', 'out', 'late']}}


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
