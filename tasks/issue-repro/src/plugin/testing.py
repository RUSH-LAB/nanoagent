"""Running tests in an instance's environment: the runners record every outcome (and each failure's
exception type) in JSON, and ``run_tests`` is the agent's view of one run on the buggy checkout."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from contract import RunSummary, RunTestsInput, RunTestsOutput
from plugin.catalog import Instance
from plugin.common import LINE_WIDTH, clean_env, confine, run, scrub, venv_python
from plugin.repo import Layout, current, restore_protected

MAX_TARGETS = 20
MAX_TAIL = 60
RUN_TIMEOUT = 120.0
BUDGET = 140.0
JSON_ENV = "NANOAGENT_PYTEST_JSON"
REVERSE_ENV = "NANOAGENT_REVERSE"
TARGET = re.compile(r"^[^\s:\-][^\s:]*\.py(?:::[^:\n]+)*$")


@dataclass
class Outcomes:
    """One run's results: an outcome and a crash type per test id, the modules that failed to load, and the run itself."""

    outcomes: dict[str, str] = field(default_factory=dict)
    crash: dict[str, str] = field(default_factory=dict)
    collection_errors: list[str] = field(default_factory=list)
    recorded: bool = False
    exit_code: int = 0
    output: str = ""
    seconds: float = 0.0
    timed_out: bool = False


def uncollected(tests: list[str], run: dict) -> list[str]:
    """The tests a finished run has no outcome for, in modules that loaded: the runner does not collect
    them, so they are not tests there (a module-level def test_* under Django's runner, a test method
    in a class pytest does not collect). ``run`` is a run record: outcomes, collection_errors, recorded, timed_out."""
    if not run.get("recorded") or run.get("timed_out"):
        return []
    outcomes = run.get("outcomes", {})
    errors = [str(item) for item in run.get("collection_errors", [])]

    def module_broken(test: str) -> bool:
        path = test.split("::", 1)[0]
        dotted = path[len("tests/") : -len(".py")].replace("/", ".") if path.startswith("tests/") and path.endswith(".py") else ""
        return any(item == path or item.startswith(path + "::") or (dotted and (item == dotted or item.endswith("." + dotted))) for item in errors)

    return [test for test in tests if not any(nodeid == test or nodeid.startswith(test + "[") for nodeid in outcomes) and not module_broken(test)]


def runner_name(instance: Instance) -> str:
    return "Django's test runner (it runs unittest TestCase methods)" if instance.framework == "django" else "pytest"


def check_target(target: str, repo: Path) -> str:
    """A test file or a test in it, ``path[::part...]``, existing and inside the repository."""
    if not TARGET.fullmatch(target):
        raise ValueError(f"not a test file or test id: {target!r}")
    path = target.split("::", 1)[0]
    if not confine(repo, path).is_file():
        raise FileNotFoundError(f"no such test file: {path!r}")
    return target


def run_suite(
    instance: Instance,
    layout: Layout,
    targets: list[str],
    *,
    timeout: float,
    tail: int | None,
    label: str,
    seed: int = 0,
    reverse: bool = False,
) -> Outcomes:
    """Run ``targets`` with the instance's framework in its environment and collect the outcomes."""
    repo = layout.repo
    venv = layout.venv
    python = venv_python(venv)
    layout.runs.mkdir(parents=True, exist_ok=True)
    record = layout.runs / f"{label}.json"
    record.unlink(missing_ok=True)
    env = clean_env(layout.home, path_dirs=[venv / "bin"], seed=seed)
    env[JSON_ENV] = str(record)
    env["PYTHONPATH"] = str(venv)  # the runners copied there at set-up
    if reverse:
        env[REVERSE_ENV] = "1"
    if instance.framework == "django":
        command = [python, venv / "nanoagent_django_runner.py", repo, record, *targets]
    else:
        command = [
            python, "-m", "pytest", "-p", "nanoagent_pytest_json", "-p", "no:cacheprovider", f"--rootdir={repo}",
            "--continue-on-collection-errors", "-q", "-rfE", *instance.env.pytest_args, *targets,
        ]  # fmt: skip
    result = run(command, cwd=repo, env=env, timeout=timeout, tail=tail, width=LINE_WIDTH)
    found = Outcomes(exit_code=result.exit_code, output=result.output, seconds=result.seconds, timed_out=result.timed_out)
    if record.is_file():
        try:
            data = json.loads(record.read_text(encoding="utf-8"))
            found.outcomes = {str(key): str(value) for key, value in data.get("outcomes", {}).items()}
            found.crash = {str(key): str(value) for key, value in data.get("crash", {}).items()}
            found.collection_errors = [str(item) for item in data.get("collection_errors", [])]
            found.recorded = True
        except (OSError, ValueError):
            found.recorded = False
        record.unlink(missing_ok=True)
    return found


def shown_command(instance: Instance, targets: list[str]) -> str:
    if instance.framework == "django":
        labels = []
        for target in targets:
            path, _, rest = target.partition("::")
            module = path[len("tests/") : -len(".py")].replace("/", ".")
            labels.append(".".join([module, *rest.split("::")]) if rest else module)
        return "python tests/runtests.py --settings=test_sqlite " + " ".join(labels)
    return "python -m pytest -p no:cacheprovider " + " ".join([*instance.env.pytest_args, *targets])


def summarize(instance: Instance, layout: Layout, targets: list[str], found: Outcomes, restored: list[str] | None = None) -> RunSummary:
    """The agent's view of a run: counts, the failing tests and the end of the output, without local paths."""
    counts = {"passed": 0, "failed": 0, "error": 0, "skipped": 0}
    failing = []
    for nodeid, outcome in sorted(found.outcomes.items()):
        if outcome == "passed":
            counts["passed"] += 1
        elif outcome in ("xfailed", "skipped"):
            counts["skipped"] += 1
        elif outcome in ("failed", "xpassed"):
            counts["failed"] += 1
            failing.append(nodeid)
        elif outcome == "error":
            counts["error"] += 1
            failing.append(nodeid)
    failing += [f"collection error: {item}" for item in found.collection_errors]
    tail = scrub(found.output, (str(layout.repo), "repo"), (str(layout.scratch), "<scratch>"), (str(layout.base), "<scratch>"), (str(layout.root), "<root>"))
    if not found.recorded:
        tail = (tail + "\n[no test outcomes were recorded: the run did not reach the end]").strip()
    return RunSummary(
        command=shown_command(instance, targets),
        exit_code=found.exit_code,
        passed=counts["passed"],
        failed=counts["failed"],
        errors=counts["error"] + len(found.collection_errors),
        skipped=counts["skipped"],
        failed_tests=failing[:20],
        tail=tail,
        seconds=found.seconds,
        restored=list(restored or []),
    )


def run_tests(given: RunTestsInput, workspace: Path) -> RunTestsOutput:
    started = time.perf_counter()
    instance, layout, _ = current(workspace)
    if not 1 <= len(given.tests) <= MAX_TARGETS:
        raise ValueError(f"tests must name 1 to {MAX_TARGETS} test files or tests")
    if not 1 <= given.max_lines <= MAX_TAIL:
        raise ValueError(f"max_lines must be 1 to {MAX_TAIL}")
    targets = [check_target(target.strip(), layout.repo) for target in given.tests]
    timeout = max(10.0, min(RUN_TIMEOUT, BUDGET - (time.perf_counter() - started)))
    found = run_suite(instance, layout, targets, timeout=timeout, tail=given.max_lines, label="run")
    # A test may not change the code: what the run changed outside the test folders goes back now.
    summary = summarize(instance, layout, targets, found, restore_protected(layout.repo, instance.test_dirs))
    return RunTestsOutput(**{name: getattr(summary, name) for name in RunTestsOutput.__dataclass_fields__})
