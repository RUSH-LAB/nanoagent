"""Use case 001 of holiday-deadline: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/holiday-deadline/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the workspace must hold to its content: a .json file's parsed JSON, a .jsonl file's
lines each parsed. holidays/receipts.jsonl is the case's input file, which the prompt says to leave
unchanged: the student's verifier rejects the answer when that receipt is missing or altered. Each must
equal EXPECTED's exactly: the same fields, every list in the order the skill fixes, text as written, and
true or false never taken for a number. The reason names the first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "answer.json": {"deadline": "2024-12-03", "skipped_holidays": ["2024-11-28"]},
    "holidays/receipts.jsonl": [
        {
            "call": 1,
            "country": "US",
            "list_sha256": "85f5e9388110bee032705134c47dd108881a4d53f093a3820f42148e80641bfb",
            "prev": "",
            "sha256": "0106fe789e253addb122a1902772ea1f4187a61f4739a6fe709a70b4e122412b",
            "year": 2024,
        }
    ],
}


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
            parsed = json.loads(text) if name.endswith(".json") else [json.loads(line) for line in text.splitlines() if line.strip()]
        except json.JSONDecodeError as error:
            return {"correct": False, "reason": f"{name} is not JSON: {error}"}
        pending.append((name, parsed, EXPECTED[name]))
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
