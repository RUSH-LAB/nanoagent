"""The result card's checks list, drawn with NanoAgent's served kit under Node from verdicts of the synthetic
instance: every check with its id, each failure with why and, where the verdict has both, what was
expected against what was found, each skipped check with what it waited on."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from test_judge import GOOD, run_case

ROOT = Path(__file__).resolve().parents[1]
KIT = Path.home() / "mochi-dev" / "rushlab" / "nanoagent" / "src" / "nanoagent" / "plugin" / "page" / "kit"
SHIM = Path.home() / "mochi-dev" / "harness" / "page" / "shim.mjs"
DRAW = """
import "./shim.mjs";
import { readFileSync } from "node:fs";
const renderers = (await import("./renderers.js")).default;
const value = JSON.parse(readFileSync("./sample.json", "utf8"));
const verdict = JSON.parse(readFileSync("./verdict.json", "utf8"));
console.log(renderers.ReproductionOutput(value, { task: {}, verdict, send: () => {} }).textContent);
"""


@pytest.mark.skipif(shutil.which("node") is None or not KIT.is_dir() or not SHIM.is_file(), reason="needs node and the lab's page kit")
@pytest.mark.parametrize("content", [GOOD, "\n\ndef test_mul_again():\n    assert True\n"], ids=["gold", "passes on buggy"])
def test_the_checks_list_draws_each_verdict(tmp_path: Path, monkeypatch, content: str) -> None:
    _, _, judged, verdict = run_case(tmp_path / "run", monkeypatch, content)
    output = {"instance": verdict["details"]["instance"], "tests": judged.new_tests, "files": judged.changed_files, "claim": "test_add_sums asserts add(2, 3) == 5; the bug subtracts."}
    page = tmp_path / "page"
    shutil.copytree(KIT, page / "kit")
    for file in ("renderers.js", "renderers.css"):
        shutil.copy(ROOT / "ui" / file, page / file)
    shutil.copy(SHIM, page / "shim.mjs")
    (page / "sample.json").write_text(json.dumps(output), encoding="utf-8")
    (page / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
    (page / "check.mjs").write_text(DRAW, encoding="utf-8")
    done = subprocess.run(["node", "check.mjs"], cwd=page, capture_output=True, text=True, timeout=60, check=False)
    assert done.returncode == 0, done.stderr
    entries = verdict["details"]["constraints"]
    held = sum(entry["ok"] is True for entry in entries)
    words = [f"Checks: {held} of {len(entries)} hold", *(entry["constraint"] for entry in entries), *(entry["id"] for entry in entries)]
    words += [entry["message"] for entry in entries if entry["ok"] is not True]
    for word in words:
        assert word in done.stdout, (word, done.stdout)
    shows_values = any(entry["ok"] is False and None not in (entry["expected"], entry["actual"]) for entry in entries)
    assert ("Expected: " in done.stdout) == shows_values
    assert verdict["valid"] is (content == GOOD)
