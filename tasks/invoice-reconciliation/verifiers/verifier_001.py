"""Use case 001 of invoice-reconciliation: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/invoice-reconciliation/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs. The report's bytes must also have the SHA-256 its name gives.
"""

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'batch': 'refunds',
                 'path': 'reports/result-9c1c2e48f4f5ebc5e8a7f49d4307e0f9c1b2fe9fd8b843eb50e241939f266088.json',
                 'digest': '9c1c2e48f4f5ebc5e8a7f49d4307e0f9c1b2fe9fd8b843eb50e241939f266088',
                 'count': 3},
 'reports/result-9c1c2e48f4f5ebc5e8a7f49d4307e0f9c1b2fe9fd8b843eb50e241939f266088.json': {'balances': [{'balance_cents': 4500,
                                                                                                        'invoice_id': '001'},
                                                                                                       {'balance_cents': -200,
                                                                                                        'invoice_id': '002'},
                                                                                                       {'balance_cents': 0,
                                                                                                        'invoice_id': '010'}],
                                                                                          'batch': 'refunds'}}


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
        digest = EXPECTED["answer.json"]["digest"]
        if name != "answer.json" and hashlib.sha256((Path(workspace) / name).read_bytes()).hexdigest() != digest:
            return {"correct": False, "reason": f"the bytes of {name} do not have the SHA-256 {digest}"}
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
