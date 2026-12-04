"""Use case 001 of pt-purged-walkforward: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pt-purged-walkforward/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'folds': [{'train': ['2026-10-01', '2026-10-02', '2026-10-05', '2026-10-06'],
            'validation': ['2026-10-12', '2026-10-13', '2026-10-14'],
            'test': ['2026-10-20', '2026-10-21']},
           {'train': ['2026-10-05', '2026-10-06', '2026-10-07', '2026-10-08'],
            'validation': ['2026-10-14', '2026-10-15', '2026-10-16'],
            'test': ['2026-10-22', '2026-10-23']},
           {'train': ['2026-10-07', '2026-10-08', '2026-10-09', '2026-10-12'],
            'validation': ['2026-10-16', '2026-10-19', '2026-10-20'],
            'test': ['2026-10-26', '2026-10-27']},
           {'train': ['2026-10-09', '2026-10-12', '2026-10-13', '2026-10-14'],
            'validation': ['2026-10-20', '2026-10-21', '2026-10-22'],
            'test': ['2026-10-28', '2026-10-29']}]}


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
