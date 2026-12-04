"""Use case 001 of customs-manifest-audit: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/customs-manifest-audit/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, a .jsonl file's lines each parsed, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'seed': 12345,
                 'path': 'audits/12345.json',
                 'findings': [{'line_id': 'L1', 'violations': ['MISSING_LICENSE']},
                              {'line_id': 'L2', 'violations': ['EMBARGOED_ORIGIN', 'MISSING_LICENSE']},
                              {'line_id': 'L3', 'violations': ['MISSING_LICENSE', 'WRONG_HS']},
                              {'line_id': 'L5', 'violations': ['WRONG_HS']},
                              {'line_id': 'L6', 'violations': ['UNDERVALUED']}],
                 'total_duty_cents': 35459},
 'audits/12345.json': {'seed': 12345,
                       'findings': [{'line_id': 'L1', 'violations': ['MISSING_LICENSE']},
                                    {'line_id': 'L2', 'violations': ['EMBARGOED_ORIGIN', 'MISSING_LICENSE']},
                                    {'line_id': 'L3', 'violations': ['MISSING_LICENSE', 'WRONG_HS']},
                                    {'line_id': 'L5', 'violations': ['WRONG_HS']},
                                    {'line_id': 'L6', 'violations': ['UNDERVALUED']}],
                       'total_duty_cents': 35459}}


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
            parsed = json.loads(text) if name.endswith(".json") else [json.loads(line) for line in text.splitlines() if line.strip()] if name.endswith(".jsonl") else text
            pending.append((name, parsed, EXPECTED[name]))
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
