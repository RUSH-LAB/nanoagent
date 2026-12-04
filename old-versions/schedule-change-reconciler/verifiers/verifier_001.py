"""Use case 001 of schedule-change-reconciler: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/schedule-change-reconciler/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'events': [{'event_id': 'A',
             'title': 'Keynote',
             'room': 'Cedar',
             'speakers': ['P1'],
             'start_utc': '2026-10-15T14:00:00Z',
             'end_utc': '2026-10-15T15:00:00Z'},
            {'event_id': 'B',
             'title': 'Workshop',
             'room': 'Cedar',
             'speakers': ['P2'],
             'start_utc': '2026-10-15T14:30:00Z',
             'end_utc': '2026-10-15T15:30:00Z'},
            {'event_id': 'C',
             'title': 'Panel',
             'room': 'Birch',
             'speakers': ['P1', 'P3'],
             'start_utc': '2026-10-15T14:45:00Z',
             'end_utc': '2026-10-15T15:15:00Z'},
            {'event_id': 'D',
             'title': 'Night session',
             'room': 'Elm',
             'speakers': [],
             'start_utc': '2026-10-15T18:00:00Z',
             'end_utc': '2026-10-15T19:00:00Z'},
            {'event_id': 'F',
             'title': 'Lightning talks',
             'room': 'Birch',
             'speakers': ['P4'],
             'start_utc': '2026-10-15T14:30:00Z',
             'end_utc': '2026-10-15T15:30:00Z'}],
 'cancelled_event_ids': ['E'],
 'conflicts': [{'event_ids': ['A', 'B'],
                'room': 'Cedar',
                'shared_speakers': [],
                'overlap_start_utc': '2026-10-15T14:30:00Z',
                'overlap_end_utc': '2026-10-15T15:00:00Z'},
               {'event_ids': ['A', 'C'],
                'room': None,
                'shared_speakers': ['P1'],
                'overlap_start_utc': '2026-10-15T14:45:00Z',
                'overlap_end_utc': '2026-10-15T15:00:00Z'},
               {'event_ids': ['C', 'F'],
                'room': 'Birch',
                'shared_speakers': [],
                'overlap_start_utc': '2026-10-15T14:45:00Z',
                'overlap_end_utc': '2026-10-15T15:15:00Z'}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    pending = [("answer.json", answer, EXPECTED)]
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
    return {"correct": True, "reason": "answer.json equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
