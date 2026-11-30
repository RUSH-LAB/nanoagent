from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from plugin.common import RUNNERS_DIR

sys.path.insert(0, str(RUNNERS_DIR))
import nanoagent_django_runner as django_runner

TINY = Path(__file__).parent / "fixtures" / "tiny_project"


def test_pytest_plugin_records_every_outcome(tmp_path: Path) -> None:
    record = tmp_path / "out.json"
    env = {**os.environ, "NANOAGENT_PYTEST_JSON": str(record), "PYTHONPATH": str(RUNNERS_DIR), "PYTHONDONTWRITEBYTECODE": "1"}
    command = [sys.executable, "-m", "pytest", "-p", "nanoagent_pytest_json", "-p", "no:cacheprovider", "--continue-on-collection-errors", "-q", "tests"]
    completed = subprocess.run(command, cwd=TINY, env=env, capture_output=True, text=True, timeout=120, check=False)
    assert record.is_file(), completed.stdout + completed.stderr
    found = json.loads(record.read_text())
    assert found["outcomes"] == {
        "tests/test_sample.py::test_pass": "passed",
        "tests/test_sample.py::test_fail": "failed",
        "tests/test_sample.py::test_error": "error",
        "tests/test_sample.py::test_skip": "skipped",
        "tests/test_sample.py::test_xfail": "xfailed",
        "tests/test_sample.py::test_xpass": "xpassed",
        "tests/test_sample.py::test_param[1]": "passed",
        "tests/test_sample.py::test_param[2]": "failed",
        "tests/test_sample.py::TestGroup::test_method": "passed",
    }
    assert found["collection_errors"] == ["tests/test_broken.py"]
    assert found["exit_status"] != 0
    assert found["crash"] == {
        "tests/test_sample.py::test_fail": "AssertionError",
        "tests/test_sample.py::test_error": "RuntimeError",
        "tests/test_sample.py::test_param[2]": "AssertionError",
    }


def test_pytest_plugin_reverses_the_order_on_request(tmp_path: Path) -> None:
    orders = []
    for reverse in ("0", "1"):
        env = {**os.environ, "NANOAGENT_PYTEST_JSON": str(tmp_path / "out.json"), "PYTHONPATH": str(RUNNERS_DIR), "PYTHONDONTWRITEBYTECODE": "1", "NANOAGENT_REVERSE": reverse}
        command = [sys.executable, "-m", "pytest", "-p", "nanoagent_pytest_json", "-p", "no:cacheprovider", "-v", "tests/test_sample.py"]
        completed = subprocess.run(command, cwd=TINY, env=env, capture_output=True, text=True, timeout=120, check=False)
        orders.append([line.split(" ", 1)[0] for line in completed.stdout.splitlines() if line.startswith("tests/test_sample.py::")])
    assert len(orders[0]) == 9 and orders[1] == list(reversed(orders[0]))


def test_django_labels_come_from_node_ids() -> None:
    assert django_runner.label_from_nodeid("tests/utils_tests/test_timesince.py") == "utils_tests.test_timesince"
    assert django_runner.label_from_nodeid("tests/apps/tests.py::AppsTests::test_clear_cache") == "apps.tests.AppsTests.test_clear_cache"
    for bad in ("utils_tests/test_x.py", "tests/x.txt", "tests/test_x.py::"):
        try:
            django_runner.label_from_nodeid(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_django_result_records_unittest_outcomes(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "__init__.py").write_text("")
    (tmp_path / "pkg" / "test_things.py").write_text(
        "import unittest\n\n\nclass Things(unittest.TestCase):\n"
        "    def test_ok(self):\n        self.assertTrue(True)\n"
        "    def test_bad(self):\n        self.assertEqual(1, 2)\n"
        "    def test_err(self):\n        raise RuntimeError('x')\n"
        "    @unittest.skip('no')\n    def test_skip(self):\n        pass\n"
        "    @unittest.expectedFailure\n    def test_xfail(self):\n        self.assertTrue(False)\n"
        "    @unittest.expectedFailure\n    def test_xpass(self):\n        self.assertTrue(True)\n"
        "    def test_sub(self):\n        for value in (1, 2):\n            with self.subTest(value=value):\n                self.assertEqual(value, 1)\n"
    )
    sys.path.insert(0, str(tmp_path))
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName("pkg.test_things")
        recording = django_runner.Recording(str(tmp_path))
        with open(os.devnull, "w") as quiet:
            unittest.TextTestRunner(stream=quiet, resultclass=django_runner.result_class(recording)).run(suite)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop("pkg.test_things", None)
        sys.modules.pop("pkg", None)
    prefix = "pkg/test_things.py::Things::"
    assert recording.outcomes == {
        prefix + "test_ok": "passed",
        prefix + "test_bad": "failed",
        prefix + "test_err": "error",
        prefix + "test_skip": "skipped",
        prefix + "test_xfail": "xfailed",
        prefix + "test_xpass": "xpassed",
        prefix + "test_sub": "failed",
    }
    assert recording.collection_errors == []
    assert recording.crash == {prefix + "test_bad": "AssertionError", prefix + "test_err": "RuntimeError", prefix + "test_sub": "AssertionError"}


def run_module(tmp_path: Path, name: str, source: str):
    """Run one module's tests through the runner's result, as the Django runner does (watching the suite)."""
    (tmp_path / "pkg").mkdir(exist_ok=True)
    (tmp_path / "pkg" / "__init__.py").write_text("")
    (tmp_path / "pkg" / f"{name}.py").write_text(source)
    sys.path.insert(0, str(tmp_path))
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName(f"pkg.{name}")
        recording = django_runner.Recording(str(tmp_path))
        recording.watch(suite)
        with open(os.devnull, "w") as quiet:
            unittest.TextTestRunner(stream=quiet, resultclass=django_runner.result_class(recording)).run(suite)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(f"pkg.{name}", None)
        sys.modules.pop("pkg", None)
    return recording


def test_django_result_records_class_level_failures(tmp_path: Path) -> None:
    recording = run_module(
        tmp_path,
        "test_levels",
        "import unittest\n\n\nclass Broken(unittest.TestCase):\n"
        "    @classmethod\n    def setUpClass(cls):\n        raise ValueError('set-up data')\n"
        "    def test_one(self):\n        pass\n    def test_two(self):\n        pass\n\n\n"
        "class Later(unittest.TestCase):\n    def test_after(self):\n        pass\n\n\n"
        "class Torn(unittest.TestCase):\n    @classmethod\n    def tearDownClass(cls):\n        raise KeyError('gone')\n"
        "    def test_ran(self):\n        pass\n",
    )
    prefix = "pkg/test_levels.py::"
    assert recording.outcomes == {
        prefix + "Broken::test_one": "error",
        prefix + "Broken::test_two": "error",
        prefix + "Later::test_after": "passed",  # the run goes on after a class fails to set up
        prefix + "Torn::test_ran": "error",
    }
    assert recording.crash == {prefix + "Broken::test_one": "ValueError", prefix + "Broken::test_two": "ValueError", prefix + "Torn::test_ran": "KeyError"}
    assert recording.problems == []


def test_django_result_records_module_level_failures(tmp_path: Path) -> None:
    recording = run_module(
        tmp_path,
        "test_module_level",
        "import unittest\n\n\ndef setUpModule():\n    raise RuntimeError('module set-up')\n\n\n"
        "class Things(unittest.TestCase):\n    def test_a(self):\n        pass\n",
    )
    assert recording.outcomes == {"pkg/test_module_level.py::Things::test_a": "error"}
    assert recording.crash == {"pkg/test_module_level.py::Things::test_a": "RuntimeError"}


def test_django_recording_never_raises() -> None:
    recording = django_runner.Recording("/nowhere")
    holder = unittest.suite._ErrorHolder("setUpClass (pkg.missing.Gone)")
    recording.record(holder, "error", (ValueError, ValueError("x"), None))
    recording.record(object(), "passed")
    assert recording.outcomes == {} and len(recording.problems) == 2
