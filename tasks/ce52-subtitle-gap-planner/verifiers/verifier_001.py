"""Use case 001 of ce52-subtitle-gap-planner: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/ce52-subtitle-gap-planner/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'run': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
                 'task': {'case_id': 'overlap', 'offset_ms': -700, 'duration_ms': 3800, 'gap_ms': 200},
                 'subtitles': [{'id': 'a', 'start_ms': 0, 'end_ms': 200, 'text': 'Open the door.'},
                               {'id': 'c', 'start_ms': 400, 'end_ms': 1100, 'text': 'We made it.'},
                               {'id': 'e', 'start_ms': 1400, 'end_ms': 2400, 'text': 'Keep going.'},
                               {'id': 'f', 'start_ms': 2600, 'end_ms': 3800, 'text': 'The end.'}],
                 'dropped_ids': ['b', 'd']},
 'reports/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.read.json': {'run': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
                                                        'task': {'case_id': 'overlap',
                                                                 'offset_ms': -700,
                                                                 'duration_ms': 3800,
                                                                 'gap_ms': 200},
                                                        'originals': [{'id': 'a',
                                                                       'start_ms': 0,
                                                                       'end_ms': 900,
                                                                       'text': 'Open the door.'},
                                                                      {'id': 'b',
                                                                       'start_ms': 400,
                                                                       'end_ms': 800,
                                                                       'text': 'Too brief.'},
                                                                      {'id': 'c',
                                                                       'start_ms': 700,
                                                                       'end_ms': 1800,
                                                                       'text': 'We made it.'},
                                                                      {'id': 'd',
                                                                       'start_ms': 1800,
                                                                       'end_ms': 1900,
                                                                       'text': 'Wait.'},
                                                                      {'id': 'e',
                                                                       'start_ms': 2100,
                                                                       'end_ms': 3100,
                                                                       'text': 'Keep going.'},
                                                                      {'id': 'f',
                                                                       'start_ms': 3000,
                                                                       'end_ms': 4500,
                                                                       'text': 'The end.'}],
                                                        'candidates': [{'id': 'a',
                                                                        'start_ms': 0,
                                                                        'end_ms': 200,
                                                                        'text': 'Open the door.'},
                                                                       {'id': 'b',
                                                                        'start_ms': 0,
                                                                        'end_ms': 100,
                                                                        'text': 'Too brief.'},
                                                                       {'id': 'c',
                                                                        'start_ms': 0,
                                                                        'end_ms': 1100,
                                                                        'text': 'We made it.'},
                                                                       {'id': 'd',
                                                                        'start_ms': 1100,
                                                                        'end_ms': 1200,
                                                                        'text': 'Wait.'},
                                                                       {'id': 'e',
                                                                        'start_ms': 1400,
                                                                        'end_ms': 2400,
                                                                        'text': 'Keep going.'},
                                                                       {'id': 'f',
                                                                        'start_ms': 2300,
                                                                        'end_ms': 3800,
                                                                        'text': 'The end.'}]},
 'reports/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json': {'run': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
                                                   'task': {'case_id': 'overlap',
                                                            'offset_ms': -700,
                                                            'duration_ms': 3800,
                                                            'gap_ms': 200},
                                                   'subtitles': [{'id': 'a',
                                                                  'start_ms': 0,
                                                                  'end_ms': 200,
                                                                  'text': 'Open the door.'},
                                                                 {'id': 'c',
                                                                  'start_ms': 400,
                                                                  'end_ms': 1100,
                                                                  'text': 'We made it.'},
                                                                 {'id': 'e',
                                                                  'start_ms': 1400,
                                                                  'end_ms': 2400,
                                                                  'text': 'Keep going.'},
                                                                 {'id': 'f',
                                                                  'start_ms': 2600,
                                                                  'end_ms': 3800,
                                                                  'text': 'The end.'}],
                                                   'dropped_ids': ['b', 'd']}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    root = Path(workspace)
    token = EXPECTED["answer.json"]["run"]
    run = token
    for rel, want in EXPECTED.items():
        rel = rel.replace(token, run)
        path = root / rel
        if not path.is_file():
            return {"correct": False, "reason": f"missing {rel}"}
        try:
            text = path.read_text(encoding="utf-8")
            if len(text) > 200000:
                return {"correct": False, "reason": f"{rel} oversized"}
            got = json.loads(text)
        except (ValueError, UnicodeError, OSError):
            return {"correct": False, "reason": f"{rel} is not valid JSON"}
        if rel == "answer.json":
            run = got.get("run") if isinstance(got, dict) else None
            if not isinstance(run, str) or re.fullmatch(r"[0-9a-f]{32}", run) is None:
                return {"correct": False, "reason": "answer.json run is not 32 lowercase hex characters"}
        want = json.loads(json.dumps(want).replace(token, run))
        if json.dumps(got, sort_keys=True) != json.dumps(want, sort_keys=True):
            return {"correct": False, "reason": f"{rel} differs from expected"}
    return {"correct": True, "reason": "all expected files are correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
