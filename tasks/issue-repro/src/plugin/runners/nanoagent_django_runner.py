"""Run Django's own test suite (``tests/runtests.py``) for a few labels, recording every test's
outcome in a JSON file.

    python nanoagent_django_runner.py <repo root> <json file> <label>...

Labels are test files or tests inside them, written like pytest node ids relative to the repository
root: ``tests/utils_tests/test_timesince.py`` or
``tests/utils_tests/test_timesince.py::TimesinceTests::test_depth``. They are turned into the dotted
labels ``runtests.py`` takes and run with ``--settings=test_sqlite``, one process, no database
reuse. Outcomes use the same node-id form, from a ``TextTestResult`` subclass: ``passed``,
``failed``, ``error``, ``skipped``, ``xfailed`` (an expected failure) and ``xpassed`` (an
unexpected success), with the exception type of each failure or error under ``crash``; a module
that cannot be imported is a collection error. A failure in a class's or module's set-up or
tear-down (``setUpClass``, ``setUpTestData``, ``setUpModule``, ``tearDownClass``,
``tearDownModule``), which unittest reports once under an id such as ``setUpClass
(module.Class)``, is an ``error`` of every test of that class or module the run was given.
Recording never raises: what it cannot place goes under ``problems``. With
``NANOAGENT_REVERSE=1`` the tests run in reverse order.

Pure standard library besides Django itself, which it imports from the repository.
"""

import inspect
import json
import os
import re
import sys
import unittest

SETTINGS = "test_sqlite"
# unittest's stand-in for a class- or module-level failure: "<method> (<module>.<Class>)" or "<method> (<module>)".
LEVEL = re.compile(r"^(\w+) \(([\w.]+)\)$")
REVERSE = "NANOAGENT_REVERSE"


def label_from_nodeid(nodeid):
    """``tests/a/test_b.py::C::test_d`` -> ``a.test_b.C.test_d``; a label must lie under ``tests/``."""
    path, _, rest = nodeid.partition("::")
    if "::" in nodeid and (not rest or "" in rest.split("::")):
        raise ValueError(f"empty test id part: {nodeid}")
    parts = path.split("/")
    if len(parts) < 2 or parts[0] != "tests" or not parts[-1].endswith(".py"):
        raise ValueError(f"not a test file under tests/: {nodeid}")
    module = ".".join(parts[1:-1] + [parts[-1][: -len(".py")]])
    return ".".join([module, *rest.split("::")]) if rest else module


def nodeid_of(test, repo):
    """The node id of a unittest test: its module's file relative to ``repo``, class and method."""
    module = sys.modules.get(type(test).__module__)
    file = getattr(module, "__file__", None)
    if not file:
        return None
    path = os.path.relpath(os.path.abspath(file), repo).replace(os.sep, "/")
    return f"{path}::{type(test).__qualname__}::{test._testMethodName}"


def flatten(suite):
    """Every test in ``suite``, in order."""
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


class Recording:
    """What the result records: outcomes by node id, and modules that failed to load."""

    def __init__(self, repo):
        self.repo = repo
        self.outcomes = {}
        self.crash = {}
        self.collection_errors = []
        self.problems = []
        self.scheduled = []  # the tests the run was given: a class- or module-level failure is theirs

    def watch(self, suite):
        self.scheduled = list(flatten(suite))

    def record(self, test, outcome, err=None):
        try:
            self._record(test, outcome, err)
        except Exception as error:  # noqa: BLE001 - recording one result never stops the run or loses the others
            self.problems.append(f"{describe(test)}: {type(error).__name__}: {error}")

    def _record(self, test, outcome, err):
        if type(test).__name__ in ("_FailedTest", "ModuleImportFailure", "LoadTestsFailure"):
            self.collection_errors.append(test.id())
            return
        if not hasattr(test, "_testMethodName"):
            self._record_level(test, outcome, err)
            return
        nodeid = nodeid_of(test, self.repo)
        if nodeid is not None:
            self._set(nodeid, outcome, err)

    def _set(self, nodeid, outcome, err):
        # A failing subtest (or a failing tear-down) marks its test as failed, whatever else passed.
        if outcome == "passed" and self.outcomes.get(nodeid) in ("failed", "error"):
            return
        if outcome == "error" and self.outcomes.get(nodeid) == "failed":
            return
        self.outcomes[nodeid] = outcome
        if outcome in ("failed", "error") and err is not None and nodeid not in self.crash:
            self.crash[nodeid] = getattr(err[0], "__name__", "")

    def _record_level(self, holder, outcome, err):
        """A class- or module-level set-up or tear-down result: every scheduled test of that scope gets it."""
        match = LEVEL.match(describe(holder))
        if not match:
            self.problems.append(f"{describe(holder)}: {outcome} outside any test")
            return
        method, parent = match.groups()
        members = [test for test in self.scheduled if hasattr(test, "_testMethodName") and parent in (f"{type(test).__module__}.{type(test).__qualname__}", type(test).__module__)]
        if not members:
            self.problems.append(f"{method} ({parent}): {outcome}, but no test of it was scheduled")
            return
        for test in members:
            nodeid = nodeid_of(test, self.repo)
            if nodeid is not None:
                self._set(nodeid, "error" if outcome == "failed" else outcome, err)


def describe(test):
    try:
        return str(test.id())
    except Exception:  # noqa: BLE001
        return repr(test)


def result_class(recording):
    class Result(unittest.TextTestResult):
        def addSuccess(self, test):
            super().addSuccess(test)
            recording.record(test, "passed")

        def addFailure(self, test, err):
            super().addFailure(test, err)
            recording.record(test, "failed", err)

        def addError(self, test, err):
            super().addError(test, err)
            recording.record(test, "error", err)

        def addSkip(self, test, reason):
            super().addSkip(test, reason)
            recording.record(test, "skipped")

        def addExpectedFailure(self, test, err):
            super().addExpectedFailure(test, err)
            recording.record(test, "xfailed")

        def addUnexpectedSuccess(self, test):
            super().addUnexpectedSuccess(test)
            recording.record(test, "xpassed")

        def addSubTest(self, test, subtest, err):
            super().addSubTest(test, subtest, err)
            if err is not None:
                failed = issubclass(err[0], test.failureException)
                recording.record(test, "failed" if failed else "error", err)

    return Result


def main(argv):
    repo, out, nodeids = os.path.abspath(argv[0]), argv[1], argv[2:]
    labels = [label_from_nodeid(nodeid) for nodeid in nodeids]
    tests_dir = os.path.join(repo, "tests")
    sys.path.insert(0, tests_dir)
    os.chdir(tests_dir)
    os.environ["DJANGO_SETTINGS_MODULE"] = SETTINGS
    recording = Recording(repo)
    exit_status = 1
    try:
        import runtests
        from django.test.runner import DiscoverRunner

        class Runner(DiscoverRunner):
            def get_resultclass(self):
                return result_class(recording)

            def run_suite(self, suite, **kwargs):
                recording.watch(suite)
                return super().run_suite(suite, **kwargs)

        runtests.get_runner = lambda settings: Runner
        wanted = {
            "verbosity": 1, "interactive": False, "failfast": False, "keepdb": False, "reverse": os.environ.get(REVERSE) == "1",
            "test_labels": labels, "debug_sql": False, "parallel": 1, "tags": None, "exclude_tags": None,
            "test_name_patterns": None, "start_at": None, "start_after": None, "pdb": False,
            "buffer": False, "timing": False, "shuffle": False, "durations": None,
        }  # fmt: skip
        accepted = inspect.signature(runtests.django_tests).parameters
        failures = runtests.django_tests(**{name: value for name, value in wanted.items() if name in accepted})
        exit_status = 1 if failures else 0
    finally:
        with open(out, "w", encoding="utf-8") as stream:
            json.dump(
                {
                    "outcomes": recording.outcomes,
                    "crash": recording.crash,
                    "collection_errors": recording.collection_errors,
                    "problems": recording.problems,
                    "exit_status": exit_status,
                },
                stream,
                indent=1,
                sort_keys=True,
            )
    return exit_status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
