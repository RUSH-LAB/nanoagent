"""Use case 001 of bill-split: is the answer.json in a run's workspace right?

    python3 tasks/bill-split/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, text compared exactly as written, and the
shares in EXPECTED's order, sorted by person from A to Z.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "total": "55.10",
    "shares": [
        {"person": "Kai", "owes": "25.23"},
        {"person": "Lena", "owes": "0.00"},
        {"person": "Mo", "owes": "24.07"},
        {"person": "Noor", "owes": "5.80"},
    ],
}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if answer == EXPECTED:
        return {"correct": True, "reason": "answer.json equals the expected answer"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(EXPECTED)}"}
    if answer["total"] != EXPECTED["total"]:
        return {"correct": False, "reason": f"total is {json.dumps(answer['total'])}, not {json.dumps(EXPECTED['total'])}"}
    got, want = answer["shares"], EXPECTED["shares"]
    if not isinstance(got, list) or len(got) != len(want):
        return {"correct": False, "reason": f"shares is {json.dumps(got)}, not a list of {len(want)} entries"}
    index = next(i for i, (a, b) in enumerate(zip(got, want)) if a != b)
    order = " (the shares go sorted by person, A to Z)" if sorted(map(json.dumps, got)) == sorted(map(json.dumps, want)) else ""
    return {"correct": False, "reason": f"shares entry {index + 1} is {json.dumps(got[index])}, not {json.dumps(want[index])}{order}"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
