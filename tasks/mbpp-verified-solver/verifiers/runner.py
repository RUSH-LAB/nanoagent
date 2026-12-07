"""The student's run_tests harness (runner.py): run code against assert tests in a child process, `python -I` with
a 10 s limit in its own session, each `assert left == right` checked by evaluating both sides and requiring the same
built-in kinds as the expected value."""

import json
import os
import signal
import subprocess
import sys
from pathlib import Path

TIMEOUT = 10.0
MARKER = "@@MBPP-RESULT@@"

HARNESS = r'''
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
    # The standard library's own subclasses (Counter, OrderedDict, defaultdict, namedtuple from
    # collections) count as their base; a user's subclass could override __eq__, so it does not.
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


def short(error):
    text = f"{type(error).__name__}: {error}"
    return text[:300]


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


def main():
    spec = json.loads(open("spec.json", encoding="utf-8").read())
    namespace = {"__name__": "__solution__"}
    out = {"load_error": "", "results": []}
    try:
        exec(compile(spec["code"] + "\n" + spec["setup"], "solution.py", "exec"), namespace)
    except BaseException as error:
        out["load_error"] = short(error)
    for test in spec["tests"]:
        if out["load_error"]:
            out["results"].append({"test": test, "passed": False, "error": "the code did not load"})
            continue
        try:
            problem = check(test, namespace)
        except BaseException as error:
            problem = short(error) if str(error) or not isinstance(error, AssertionError) else "AssertionError"
        out["results"].append({"test": test, "passed": not problem, "error": problem})
    sys.stdout.write("\n" + MARKER + json.dumps(out) + "\n")
    sys.stdout.flush()


main()
'''


def _execute(spec: dict, folder: Path) -> tuple[str, list[dict]]:
    """Run the harness in ``folder``; (load_error, results)."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    (folder / "harness.py").write_text(HARNESS, encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONHASHSEED": "0"}
    process = subprocess.Popen(
        [sys.executable, "-I", "harness.py"],
        cwd=folder,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=env,
        start_new_session=True,
    )
    try:
        stdout, _ = process.communicate(timeout=TIMEOUT)
        timed_out = False
    except subprocess.TimeoutExpired:
        timed_out = True
        stdout = b""
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        process.wait()
    if timed_out:
        return f"timed out after {TIMEOUT:g} s", [
            {"test": test, "passed": False, "error": "timed out"} for test in spec["tests"]
        ]
    text = stdout.decode("utf-8", errors="replace")
    if MARKER not in text:
        return "the process exited before reporting (exit() or a crash)", [
            {"test": test, "passed": False, "error": "no result"} for test in spec["tests"]
        ]
    report = json.loads(text.rsplit(MARKER, 1)[1].strip().splitlines()[0])
    if [row["test"] for row in report["results"]] != spec["tests"]:
        raise RuntimeError("the harness reported results for other tests")
    return report["load_error"], report["results"]
