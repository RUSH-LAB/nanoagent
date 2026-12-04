"""Use case 001 of word-ladder: is the answer.json in a run's workspace right?

    python3 tasks/word-ladder/verifiers/verifier_001.py <run folder>

Several ladders are equally short, so check accepts any answer.json that says the ladder exists and gives
a ladder from EXPECTED's first word to its last with as many words as EXPECTED's: every word in the
skill's dictionary and each step changing exactly one letter (a ladder that short repeats no word).
EXPECTED is one such answer.
"""

import json
import sys
from pathlib import Path

EXPECTED = {"solvable": True, "ladder": ["love", "lave", "late", "hate"]}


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
    if answer["solvable"] is not True:
        return {"correct": False, "reason": f"solvable is {json.dumps(answer['solvable'])}, not true"}
    ladder, want = answer["ladder"], EXPECTED["ladder"]
    if not isinstance(ladder, list) or not all(isinstance(word, str) for word in ladder):
        return {"correct": False, "reason": f"ladder is {json.dumps(ladder)}, not a list of words"}
    if len(ladder) != len(want):
        return {"correct": False, "reason": f"ladder has {len(ladder)} words, but a shortest ladder has {len(want)}"}
    if ladder[0] != want[0] or ladder[-1] != want[-1]:
        return {"correct": False, "reason": f"ladder runs from {ladder[0]!r} to {ladder[-1]!r}, not from {want[0]!r} to {want[-1]!r}"}
    words = set(json.loads((Path(__file__).parents[1] / "skill" / "solve-ladder" / "dictionary.json").read_text(encoding="utf-8")))
    for word in ladder:
        if word not in words:
            return {"correct": False, "reason": f"{word!r} is not in the dictionary"}
    for before, after in zip(ladder, ladder[1:]):
        if sum(a != b for a, b in zip(before, after)) != 1:
            return {"correct": False, "reason": f"{before} -> {after} does not change exactly one letter"}
    return {"correct": True, "reason": f"a valid shortest ladder of {len(ladder)} words"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
