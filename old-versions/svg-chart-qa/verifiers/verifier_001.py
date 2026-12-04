"""Use case 001 of svg-chart-qa: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/svg-chart-qa/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'category': None, 'number': 47.0}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path

    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != {"category", "number"}:
        fields = sorted(answer) if isinstance(answer, dict) else type(answer).__name__
        return {"correct": False, "reason": f"answer.json has the fields {fields}, not ['category', 'number']"}
    if answer["category"] is not None:
        return {"correct": False, "reason": "a difference question must have category null"}
    number = answer["number"]
    if isinstance(number, bool) or not isinstance(number, (int, float)) or not math.isfinite(number):
        return {"correct": False, "reason": f"number is {json.dumps(number)}, not a finite number"}
    expected = EXPECTED["number"]
    tolerance = max(0.05 * abs(expected), 0.5)
    if abs(number - expected) > tolerance:
        return {"correct": False, "reason": f"number {number} is more than {tolerance} from {expected}"}
    return {"correct": True, "reason": "the number is within the tolerance"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
