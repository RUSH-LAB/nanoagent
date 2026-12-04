"""Use case 001 of minesweeper-verifier: is the answer.json in a run's workspace right?

    python3 tasks/minesweeper-verifier/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, text compared exactly as written, whole
numbers never taken for text, and the history in the order played.
"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "game_id": "round-7c1e9a40b2d35f68e0a4c71b9d2f3e85-d8ie4njm",
    "history": [
        {"row": 2, "col": 3},
        {"row": 1, "col": 3},
        {"row": 3, "col": 3},
        {"row": 2, "col": 4},
        {"row": 0, "col": 4},
        {"row": 4, "col": 3},
        {"row": 3, "col": 4},
        {"row": 4, "col": 2},
    ],
    "status": "won",
}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not {sorted(EXPECTED)}"}
    for field in ("game_id", "status"):
        if answer[field] != EXPECTED[field]:
            return {"correct": False, "reason": f"{field} is {json.dumps(answer[field])}, not {json.dumps(EXPECTED[field])}"}
    got, want = answer["history"], EXPECTED["history"]
    if not isinstance(got, list) or len(got) != len(want):
        return {"correct": False, "reason": f"history is {json.dumps(got)}, not a list of {len(want)} entries"}
    for index, (a, b) in enumerate(zip(got, want)):
        if a != b or not isinstance(a, dict) or any(isinstance(value, bool) for value in a.values()):
            return {"correct": False, "reason": f"history entry {index + 1} is {json.dumps(a)}, not {json.dumps(b)}"}
    return {"correct": True, "reason": "answer.json equals the expected answer"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
