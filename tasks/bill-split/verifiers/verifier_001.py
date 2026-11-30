"""Use case 001 of bill-split: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py from the plugin's reference answer.

    python3 tasks/bill-split/verifiers/verifier_001.py <workspace>

The rules, as the skill asks for the answer: answer.json is one JSON object with exactly EXPECTED's
fields, each equal to EXPECTED's (text compared exactly as written, the money format included), except
that a list named in UNORDERED may come in any order: its entries are matched by the field named there.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'total': '55.10',
 'shares': [{'person': 'Kai', 'owes': '25.23'},
            {'person': 'Lena', 'owes': '0.00'},
            {'person': 'Mo', 'owes': '24.07'},
            {'person': 'Noor', 'owes': '5.80'}]}
UNORDERED = {'shares': 'person'}


def check(workspace):
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not one JSON object"}
    if set(answer) != set(EXPECTED):
        return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not {sorted(EXPECTED)}"}
    for name, want in EXPECTED.items():
        reason = mismatch(name, answer[name], want)
        if reason:
            return {"correct": False, "reason": reason}
    return {"correct": True, "reason": "every field matches"}


def mismatch(name, got, want):
    """Why a field's value is not the expected one, or None."""
    if name not in UNORDERED:
        return None if got == want else f"{name} is {json.dumps(got)}, not {json.dumps(want)}"
    key = UNORDERED[name]
    if not isinstance(got, list) or not all(isinstance(entry, dict) and key in entry for entry in got):
        return f"{name} is not a list of objects that each have {key}"
    given = {}
    for entry in got:
        if entry[key] in given:
            return f"{name} has two entries for {json.dumps(entry[key])}"
        given[entry[key]] = entry
    for entry in want:
        if entry[key] not in given:
            return f"{name} has no entry for {json.dumps(entry[key])}"
        if given[entry[key]] != entry:
            return f"{name}'s entry for {json.dumps(entry[key])} is {json.dumps(given[entry[key]])}, not {json.dumps(entry)}"
    extra = sorted(set(given) - {entry[key] for entry in want})
    return f"{name} has entries for {extra}, which are not expected" if extra else None


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
