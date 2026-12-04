"""Use case 001 of houston-concerts: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/houston-concerts/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'start_date': '2026-11-10',
 'end_date': '2026-11-16',
 'window': {'start': '2026-11-02', 'end': '2026-12-02'},
 'total_artists': 25,
 'concerts': [{'artist': 'Steve Aoki',
               'listeners': 1570768,
               'date': '2026-11-14',
               'venue': 'Ductwork Houston'},
              {'artist': 'They Might Be Giants',
               'listeners': 1356012,
               'date': '2026-11-10',
               'venue': 'The Heights Theater - Houston'},
              {'artist': '6LACK', 'listeners': 1065443, 'date': '2026-11-11', 'venue': 'Bayou Music Center'},
              {'artist': 'Matt Maeson',
               'listeners': 663852,
               'date': '2026-11-12',
               'venue': 'House of Blues Houston'},
              {'artist': 'Pedro Sampaio',
               'listeners': 618711,
               'date': '2026-11-13',
               'venue': 'NOTO - Houston'},
              {'artist': 'Jessie Reyez',
               'listeners': 617210,
               'date': '2026-11-12',
               'venue': '713 Music Hall'},
              {'artist': 'SiM', 'listeners': 547456, 'date': '2026-11-15', 'venue': 'Warehouse Live Midtown'},
              {'artist': 'Mannequin Pussy',
               'listeners': 541697,
               'date': '2026-11-12',
               'venue': 'White Oak Music Hall - Lawn'},
              {'artist': 'New Constellations',
               'listeners': 347973,
               'date': '2026-11-16',
               'venue': 'The Heights Theater - Houston'},
              {'artist': 'Icon For Hire',
               'listeners': 256203,
               'date': '2026-11-13',
               'venue': 'White Oak Music Hall - Downstairs'},
              {'artist': 'Prince Daddy & The Hyena',
               'listeners': 225477,
               'date': '2026-11-15',
               'venue': 'White Oak Music Hall - Upstairs'},
              {'artist': 'Andrew Garden',
               'listeners': 174242,
               'date': '2026-11-15',
               'venue': 'White Oak Music Hall - Downstairs'},
              {'artist': 'Tiny Habits',
               'listeners': 173774,
               'date': '2026-11-12',
               'venue': 'The Bronze Peacock at House of Blues Houston'},
              {'artist': 'El Tri', 'listeners': 160901, 'date': '2026-11-15', 'venue': '713 Music Hall'},
              {'artist': 'Bleood',
               'listeners': 154470,
               'date': '2026-11-10',
               'venue': 'House of Blues Houston'},
              {'artist': 'Lauren Alaina',
               'listeners': 145193,
               'date': '2026-11-11',
               'venue': 'House of Blues Houston'},
              {'artist': 'Keenan Te',
               'listeners': 101398,
               'date': '2026-11-16',
               'venue': 'White Oak Music Hall - Upstairs'},
              {'artist': 'Father of Peace',
               'listeners': 80584,
               'date': '2026-11-14',
               'venue': 'The Bronze Peacock at House of Blues Houston'},
              {'artist': 'eldon',
               'listeners': 61535,
               'date': '2026-11-12',
               'venue': 'White Oak Music Hall - Upstairs'},
              {'artist': 'Paige Fish',
               'listeners': 46877,
               'date': '2026-11-10',
               'venue': 'White Oak Music Hall - Upstairs'}]}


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
