"""Result labels, contradiction warnings, and formalization review through the kit interface."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import ArgumentInput
from plugin.logic import evaluate_argument

ROOT = Path(__file__).resolve().parents[1]
KIT = """
export const h = (tag, attrs = {}, ...children) => ({tag, attrs, children});
export const statusPill = (text) => h("span", {text});
export const disclosure = (options, ...children) => h("details", {}, options.summary, children);
export const dataTable = ({columns, rows}) => ({element: h("table", {}, rows.map(row => columns.map(column => row[column.key])))});
"""
DRAW = """
import {readFileSync} from "node:fs";
import renderers from "./renderers.mjs";
const sample = JSON.parse(readFileSync("sample.json", "utf8"));
const verdict = JSON.parse(readFileSync("verdict.json", "utf8"));
function text(node) {
  if (node == null || node === false) return "";
  if (Array.isArray(node)) return node.map(text).join(" ");
  if (typeof node !== "object") return String(node);
  return (node.attrs?.text ?? "") + " " + text(node.children);
}
console.log(text(renderers.ArgumentOutput(sample, {verdict})));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="renderer smoke test needs Node")
@pytest.mark.parametrize(
    "name,valid,words",
    [
        ("modus-ponens", True, "The conclusion follows"),
        ("affirming-consequent", True, "The conclusion does not follow"),
        ("contradiction", True, "Inconsistent premises"),
        ("constant-false", True, "empty interpretation is the counterexample"),
        ("modus-ponens", False, "Verification failed"),
    ],
)
def test_result_card(name, valid, words, tmp_path):
    given = build_output(json.loads((ROOT / "tests/cases" / f"{name}.input.json").read_text()), ArgumentInput)
    made = evaluate_argument(given, tmp_path)
    source = (ROOT / "ui/renderers.js").read_text().replace("./kit/components.js", "./components.mjs")
    for filename, content in [
        ("renderers.mjs", source),
        ("components.mjs", KIT),
        ("draw.mjs", DRAW),
        ("sample.json", json.dumps(plain_output(made))),
        ("verdict.json", json.dumps({"valid": valid, "message": "valid" if valid else "bad proof"})),
    ]:
        (tmp_path / filename).write_text(content)
    result = subprocess.run(["node", "draw.mjs"], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert words in result.stdout
    if valid:
        assert "Check the interpreted argument" in result.stdout
        assert "does not establish that the premises are factually true" in result.stdout
    else:
        assert "The conclusion follows" not in result.stdout
