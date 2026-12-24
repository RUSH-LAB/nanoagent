"""A real instance end to end, over the network (NANOAGENT_NETWORK=1): the bundled bug report and the
repository archive checked, the pinned CPython and lock installed, the upstream test written as the
gold, judged against the real fix fetched from the dataset, and approved by the verifier; and the
pull request's diff giving the same fix byte for byte."""

from __future__ import annotations

import importlib
import json
from pathlib import Path

import pytest
from slimconfig import build_output

import verifier
from contract import InstanceInput, ReproductionOutput, WriteMode, WriteTestInput
from plugin import catalog, upstream
from plugin.files import write_test
from plugin.judge import judge

plugin_repo = importlib.import_module("plugin.repo")
INSTANCE = "pallets__flask-5014"
GOLD = '\n\ndef test_empty_name_not_allowed(app, client):\n    with pytest.raises(ValueError):\n        flask.Blueprint("", __name__)\n'


@pytest.mark.network
def test_flask_5014_end_to_end(tmp_path: Path, monkeypatch) -> None:
    catalog.reset()
    if INSTANCE not in catalog.catalog()["offered"]:
        pytest.skip(f"{INSTANCE} is not in this build's catalog")
    monkeypatch.setattr(plugin_repo, "SCRATCH_BASE", tmp_path / "scratch")
    monkeypatch.setattr(plugin_repo, "SETUPS", {})
    monkeypatch.setattr(plugin_repo, "FIXES", {})
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    given = build_output({"instance": "https://github.com/pallets/flask/pull/5014"}, InstanceInput)
    reference = plugin_repo.pin_instance(given, workspace)
    started = plugin_repo.start_instance(given, workspace)
    for _ in range(3):
        if started.complete:
            break
        started = plugin_repo.start_instance(given, workspace)
    assert started.complete and started.instance == INSTANCE and "Blueprint" in started.issue
    made = write_test(WriteTestInput(path="tests/test_blueprints.py", mode=WriteMode.APPEND, content=GOLD, run=True), workspace)
    assert made.run.failed == 1 and made.tests == ["tests/test_blueprints.py::test_empty_name_not_allowed"]
    judged = judge(given, workspace)
    assert judged.complete and judged.new_tests == made.tests
    output = build_output({"instance": INSTANCE, "tests": judged.new_tests, "files": judged.changed_files, "claim": "Blueprint('', __name__) must raise ValueError; on the buggy commit it does not."}, ReproductionOutput)
    found = verifier.verify_task("reproduce-issue", given, output, reference, str(workspace))
    assert found["valid"] is True and found["score"] == 1.0, json.dumps(found["details"]["constraints"], indent=1)


@pytest.mark.network
def test_flask_5014_pull_request_gives_the_fix() -> None:
    catalog.reset()
    if INSTANCE not in catalog.catalog()["offered"]:
        pytest.skip(f"{INSTANCE} is not in this build's catalog")
    instance = catalog.load(INSTANCE)
    assert instance.fix_fallback
    fix = upstream.pull_request_fix(instance.repo, instance.pull_number, instance.fix_files, instance.fix_sha256)
    assert upstream.sha256(fix) == instance.fix_sha256
