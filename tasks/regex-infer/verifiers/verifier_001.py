"""Use case 001 of regex-infer: is the answer.json in a run's workspace right? Standard-library Python.

    python3 tasks/regex-infer/verifiers/verifier_001.py <run folder>

Many patterns express the same rule, so check holds the task's logic: answer.json must name the case
widget-code and give a pattern that is not blank, has no surrounding spaces, is at most 120 characters,
compiles, quantifies no group that holds a quantifier, and, matched whole with re.fullmatch, labels
every held-out example as the hidden rule does. EXPECTED is one correct answer.
"""

import json
import re
import sys
from pathlib import Path

EXPECTED = {"case": "widget-code", "pattern": "[A-Z]{2}-[0-9]{3}(-R)?"}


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
    if answer["case"] != EXPECTED["case"]:
        return {"correct": False, "reason": f"case is {json.dumps(answer['case'])}, not {json.dumps(EXPECTED['case'])}"}
    pattern = answer["pattern"]
    if not isinstance(pattern, str) or not pattern.strip():
        return {"correct": False, "reason": "pattern must be non-blank text"}
    if pattern != pattern.strip():
        return {"correct": False, "reason": "pattern must have no surrounding spaces"}
    if len(pattern) > 120:
        return {"correct": False, "reason": f"pattern must be at most 120 characters, not {len(pattern)}"}
    try:
        compiled = re.compile(pattern)
    except re.error as error:
        return {"correct": False, "reason": f"pattern is not a regular expression: {error}"}
    quantified, in_class, index = [], False, 0
    while index < len(pattern):
        char = pattern[index]
        if char == "\\":
            index += 2
            continue
        if in_class:
            in_class = char != "]"
        elif char == "[":
            in_class = True
        elif char == "(":
            quantified.append(False)
        elif char == ")":
            holds = quantified.pop() if quantified else False
            after = pattern[index + 1 : index + 2]
            if holds and after in ("*", "+", "{"):
                return {"correct": False, "reason": "pattern quantifies a group that itself holds a quantifier"}
            if quantified and (holds or after in ("*", "+", "?", "{")):
                quantified[-1] = True
        elif char in "*+{" and quantified:
            quantified[-1] = True
        index += 1
    accepted = ["CD-999", "LM-555-R", "PQ-007", "TU-010"]
    rejected = ["CD-99", "cd-999", "CD-999-S", "-123", "CD-999-R-R", "CDE-999"]
    wrong = [text for text in accepted if compiled.fullmatch(text) is None]
    wrong += [text for text in rejected if compiled.fullmatch(text) is not None]
    if wrong:
        return {"correct": False, "reason": f"the pattern labels held-out examples {wrong} against the hidden rule"}
    return {"correct": True, "reason": f"the pattern is right on all {len(accepted) + len(rejected)} held-out examples"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
