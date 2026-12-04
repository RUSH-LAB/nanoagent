"""Use case 001 of vc-data-normalizer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/vc-data-normalizer/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'records': [{'company': 'Nimbus',
              'disclosed': True,
              'funding_usd': 5500000,
              'stage': 'series-a',
              'season': 'Winter',
              'year': 2024},
             {'company': 'Aurora',
              'disclosed': True,
              'funding_usd': 21600000,
              'stage': 'seed',
              'season': 'Summer',
              'year': 2013},
             {'company': 'Kite',
              'disclosed': True,
              'funding_usd': 952500,
              'stage': 'pre-seed',
              'season': 'Summer',
              'year': 2021},
             {'company': 'Lumen',
              'disclosed': True,
              'funding_usd': 4200000,
              'stage': 'unknown',
              'season': 'Spring',
              'year': 2025},
             {'company': 'Orbit',
              'disclosed': False,
              'funding_usd': None,
              'stage': 'series-a',
              'season': 'Fall',
              'year': 2024},
             {'company': 'Pulse',
              'disclosed': True,
              'funding_usd': 2500000000,
              'stage': 'series-d',
              'season': 'Winter',
              'year': 2018},
             {'company': 'Quill',
              'disclosed': True,
              'funding_usd': 14,
              'stage': 'unknown',
              'season': 'Fall',
              'year': 2020},
             {'company': 'Harbor',
              'disclosed': False,
              'funding_usd': None,
              'stage': 'unknown',
              'season': 'Winter',
              'year': 2019},
             {'company': 'Cedar',
              'disclosed': True,
              'funding_usd': 16800000,
              'stage': 'series-b',
              'season': 'Summer',
              'year': 2015}],
 'total_usd': 2549052514,
 'undisclosed': 2}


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
