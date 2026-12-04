"""Use case 001 of json-repairer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/json-repairer/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'repaired_json': '{"name": "orbit-notes", "version": "2.4.1", "debug": false, "port": 8080, '
                  '"timeout_seconds": 30.0, "retry": {"attempts": 3, "backoff": 1.5, "max_delay": 60}, '
                  '"features": ["sync", "offline", "dark-mode"], "database": {"host": "db.internal.example", '
                  '"replicas": [], "options": {}}, "homepage": '
                  '"https://orbit-notes.example.com/docs//latest", "log_format": "[{time}] {level}: '
                  '{message}", "proxy": null}'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    # The correct repaired JSON text (the truth) is provided by EXPECTED.
    truth_text = EXPECTED["repaired_json"]

    def strict_problems(text):
        """Return list of (kind, message, line, col) for non-strict JSON."""
        try:
            json.loads(text, object_pairs_hook=list)
        except json.JSONDecodeError as e:
            return [("syntax", e.msg, e.lineno, e.colno)]
        problems_found = []

        def nonfinite(name):
            problems_found.append(("nonfinite", f"{name} is not JSON", None, None))

        def pairs(items):
            keys = [k for k, _ in items]
            for key in dict.fromkeys(k for k in keys if keys.count(k) > 1):
                problems_found.append(("duplicate", f"key {key!r} repeated", None, None))
            return dict(items)

        json.loads(text, parse_constant=nonfinite, object_pairs_hook=pairs)
        return problems_found

    def strict_loads(text):
        problems = strict_problems(text)
        if problems:
            kind, msg, line, col = problems[0]
            raise ValueError(f"{kind}: {msg}")
        return json.loads(text)

    def type_of(v):
        if v is None:
            return "null"
        if isinstance(v, bool):
            return "boolean"
        if isinstance(v, int):
            return "integer"
        if isinstance(v, float):
            return "float"
        if isinstance(v, str):
            return "string"
        if isinstance(v, list):
            return "array"
        return "object"

    def first_difference(expected, actual, path="$"):
        if type_of(expected) != type_of(actual):
            return f"{path}: expected {type_of(expected)}, got {type_of(actual)}"
        if isinstance(expected, dict):
            for key in expected:
                if key not in actual:
                    return f"{path}.{key}: key missing"
            for key in actual:
                if key not in expected:
                    return f"{path}.{key}: unexpected key"
            for key in expected:
                diff = first_difference(expected[key], actual[key], f"{path}.{key}")
                if diff:
                    return diff
            return None
        if isinstance(expected, list):
            if len(expected) != len(actual):
                return f"{path}: expected {len(expected)} items, got {len(actual)}"
            for i, (e, a) in enumerate(zip(expected, actual)):
                diff = first_difference(e, a, f"{path}[{i}]")
                if diff:
                    return diff
            return None
        if expected != actual:
            return f"{path}: expected {expected!r}, got {actual!r}"
        return None

    answer_path = Path(workspace) / "answer.json"
    try:
        raw = answer_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except Exception as e:
        return {"correct": False, "reason": f"could not read answer.json: {e}"}

    try:
        answer = json.loads(raw)
    except json.JSONDecodeError as e:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {e.msg}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "agent refused the task"}
    if "repaired_json" not in answer:
        return {"correct": False, "reason": "answer.json does not contain repaired_json"}
    repaired = answer["repaired_json"]
    if not isinstance(repaired, str):
        return {"correct": False, "reason": "repaired_json must be a string"}
    if not repaired.strip():
        return {"correct": False, "reason": "repaired_json is empty"}

    problems = strict_problems(repaired)
    if problems:
        kind, msg, line, col = problems[0]
        return {"correct": False, "reason": f"not strict JSON: {kind}: {msg}"}

    try:
        truth = strict_loads(truth_text)
        actual = strict_loads(repaired)
    except ValueError as e:
        return {"correct": False, "reason": f"internal error: {e}"}

    diff = first_difference(truth, actual)
    if diff:
        return {"correct": False, "reason": f"data does not match original: {diff}"}

    return {"correct": True, "reason": "repair is strict JSON and holds exactly the original data"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
