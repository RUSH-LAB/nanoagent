"""A case's tests, read from the person's test file, and the check of the module a run saves: every assert of the
test file must hold for it, run by the student's harness (runner.py)."""

import re
import tempfile
from pathlib import Path

from runner import _execute

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def asserts(case, name):
    """The test file's assert lines, in order."""
    lines = (FILES / case / name).read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip().startswith("assert ")]


def module(case, name):
    """The module the test file imports from: `from text_tools import ...` gives text_tools.py."""
    found = re.search(r"^from (\w+) import", (FILES / case / name).read_text(encoding="utf-8"), re.M)
    return f"{found[1]}.py"


def run_tests(code, tests):
    with tempfile.TemporaryDirectory() as folder:
        return _execute({"setup": "", "code": code, "tests": tests}, Path(folder))


def check_module(run, expected, tests):
    (name, _), = expected.items()
    path = Path(run) / "workspace" / name
    if not path.is_file():
        return {"correct": False, "reason": f"{name} was not saved"}
    code = path.read_text(encoding="utf-8")
    load_error, results = run_tests(code, tests)
    failed = [result for result in results if not result["passed"]]
    if load_error or failed:
        why = load_error or f"{failed[0]['test']} fails: {failed[0]['error']}"
        return {"correct": False, "reason": f"{name}: {why}; the code tested:\n{code}"}
    return {"correct": True, "reason": f"{name} passes all {len(tests)} tests"}
