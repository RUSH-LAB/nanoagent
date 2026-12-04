"""Use case 001 of mbpp-verified-solver: does the code in a workspace's answer.json pass MBPP task 11's official
asserts? Standard-library Python.

    python3 tasks/mbpp-verified-solver/verifiers/verifier_001.py <run folder>

EXPECTED is one correct answer. Any code is correct when, loaded with the task's setup code in a fresh
`python3 -I` process (10 s limit, empty environment, temporary folder), every official assert holds, each
`assert left == right` also requiring the result to be made of the same built-in kinds as the expected value.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED = {"task_id": 11, "code": "remove_Occ=lambda s,c:s.replace(c,'',1)[::-1].replace(c,'',1)[::-1]"}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(EXPECTED):
        return {"correct": False, "reason": f"answer.json must have exactly the fields {sorted(EXPECTED)}"}
    if type(answer["task_id"]) is not int or answer["task_id"] != EXPECTED["task_id"]:
        return {"correct": False, "reason": f"task_id is {json.dumps(answer['task_id'])}, not {EXPECTED['task_id']}"}
    code = answer["code"]
    if not isinstance(code, str) or not code.strip():
        return {"correct": False, "reason": "code must be non-empty text"}
    if len(code) > 20000:
        return {"correct": False, "reason": "code must be at most 20000 characters"}
    spec = {
        "code": code,
        "setup": "",
        "tests": [
            'assert remove_Occ("hello","l") == "heo"',
            'assert remove_Occ("abcda","a") == "bcd"',
            'assert remove_Occ("PHP","P") == "H"',
        ],
    }
    harness = r'''
import ast, json, sys

MARKER = "@@MBPP-RESULT@@"
NUMBERS = (bool, int, float)
BUILTINS = (str, bytes, list, tuple, dict, set, frozenset, type(None), complex)


def kind(value):
    cls = type(value)
    if cls in NUMBERS:
        return "number"
    if cls in BUILTINS:
        return cls.__name__
    if cls.__module__ == "collections":
        for base in BUILTINS:
            if isinstance(value, base):
                return base.__name__
    return "custom:" + cls.__name__


def same_kind(actual, expected):
    if kind(actual) != kind(expected) or kind(expected).startswith("custom:"):
        return False
    if isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(same_kind(a, e) for a, e in zip(actual, expected))
    if isinstance(expected, dict):
        return set(actual) == set(expected) and all(same_kind(actual[k], expected[k]) for k in expected)
    return True


def check(test, namespace):
    node = ast.parse(test).body[0]
    if (isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare)
            and len(node.test.ops) == 1 and isinstance(node.test.ops[0], ast.Eq)):
        actual = eval(compile(ast.Expression(node.test.left), "<test>", "eval"), namespace)
        expected = eval(compile(ast.Expression(node.test.comparators[0]), "<test>", "eval"), namespace)
        if not same_kind(actual, expected):
            return f"returned {kind(actual)} {actual!r:.120}, expected {kind(expected)} {expected!r:.120}"
        if not (expected == actual):
            return f"returned {actual!r:.150}, expected {expected!r:.150}"
        return ""
    exec(compile(test, "<test>", "exec"), namespace)
    return ""


spec = json.loads(open("spec.json", encoding="utf-8").read())
namespace = {"__name__": "__solution__"}
out = {"load_error": "", "failures": []}
try:
    exec(compile(spec["code"] + "\n" + spec["setup"], "solution.py", "exec"), namespace)
except BaseException as error:
    out["load_error"] = f"{type(error).__name__}: {error}"[:300]
for test in spec["tests"]:
    if out["load_error"]:
        break
    try:
        problem = check(test, namespace)
    except BaseException as error:
        problem = f"{type(error).__name__}: {error}"[:300]
    if problem:
        out["failures"].append(f"{test}: {problem}")
sys.stdout.write("\n" + MARKER + json.dumps(out) + "\n")
sys.stdout.flush()
'''
    with tempfile.TemporaryDirectory() as scratch:
        (Path(scratch) / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        (Path(scratch) / "harness.py").write_text(harness, encoding="utf-8")
        try:
            ran = subprocess.run(
                [sys.executable, "-I", "harness.py"], cwd=scratch, env={}, stdin=subprocess.DEVNULL,
                capture_output=True, timeout=10, start_new_session=True,
            )
        except subprocess.TimeoutExpired:
            return {"correct": False, "reason": "the tests timed out after 10 s"}
    text = ran.stdout.decode("utf-8", errors="replace")
    if "@@MBPP-RESULT@@" not in text:
        return {"correct": False, "reason": "the process exited before reporting (exit() or a crash)"}
    report = json.loads(text.rsplit("@@MBPP-RESULT@@", 1)[1].strip().splitlines()[0])
    if report["load_error"]:
        return {"correct": False, "reason": f"the code did not load: {report['load_error']}"}
    if report["failures"]:
        return {"correct": False, "reason": f"{len(report['failures'])}/3 asserts fail; first: {report['failures'][0]}"}
    return {"correct": True, "reason": "all 3 official asserts pass"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
