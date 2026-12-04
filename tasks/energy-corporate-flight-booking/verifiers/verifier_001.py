"""Use case 001 of energy-corporate-flight-booking: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/energy-corporate-flight-booking/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'run_id': '1a2b3c4d5e6f',
                 'booked': False,
                 'refusal': 'NO_DUPLICATE_HOUSING',
                 'offer_id': ''},
 'runs/1a2b3c4d5e6f/trip.json': {'run_id': '1a2b3c4d5e6f',
                                 'request': {'traveller_name': 'Morgan Alvarez',
                                             'tda_airport': 'IAH',
                                             'home_airport': 'DEN',
                                             'assignment_start': '2026-09-01',
                                             'assignment_end': '2027-02-28',
                                             'family_status': 'SINGLE',
                                             'duplicate_housing_obligation': False,
                                             'last_home_visit': '',
                                             'manager_approved': True,
                                             'outbound_date': '2026-12-15',
                                             'return_date': '2026-12-18'},
                                 'booking_date': '2026-11-30',
                                 'started_at': '2026-11-30 23:59:59.999999'}}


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
