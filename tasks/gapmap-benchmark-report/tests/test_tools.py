"""The tools as the agent and the host call them, the bundled logs, the MCP server over stdio, and the plugin's
layout: one rules module shared byte for byte, a verifier of standard-library code, and a manifest that
restates every rule."""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

import anyio
import pytest
from helpers import QUERIES
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import build_output, output_schema, plain_output

from contract import TOOLS, BenchmarkInput, Dataset, DatasetInput, Tool
from plugin import datasets, get_runs, pin_benchmark
from plugin.rules import report

ROOT = Path(__file__).resolve().parents[1]


def test_get_runs_gives_the_log_exactly_as_stored(tmp_path: Path) -> None:
    found = plain_output(get_runs(build_output({"dataset": "edge-cases"}, DatasetInput), tmp_path))
    raw = json.loads((datasets.DATA / "edge-cases" / "runs.json").read_text(encoding="utf-8"))
    assert found == raw


@pytest.mark.parametrize("dataset", list(Dataset))
def test_every_dataset_is_small_and_valid(dataset: Dataset) -> None:
    runs = datasets.load(dataset)
    # The agent lists every group's sorted values and medians in its reasoning, which the hosted model caps
    # at about 2,000 tokens a reply: at most 24 runs and 4 corpus sizes.
    assert 8 <= len(runs) <= 24
    assert 2 <= len({run["corpus_size"] for run in runs}) <= 4
    assert QUERIES[dataset.value] == [1, 3]


def test_corpus_sizes_are_interleaved_in_every_log() -> None:
    for dataset in Dataset:
        sizes = [run["corpus_size"] for run in datasets.load(dataset)]
        assert sizes != sorted(sizes), dataset


def group(runs: list[dict], size: int, method: str, status: str = "ok") -> list[dict]:
    return [run for run in runs if (run["corpus_size"], run["method"], run["status"]) == (size, method, status)]


def test_the_edge_cases_log_has_every_boundary_case() -> None:
    runs = datasets.load(Dataset.EDGE_CASES)
    rows = {row["corpus_size"]: row for row in report(runs, 1)}
    # A failed run that would move a median if it counted (R08 at 2000).
    counted = {row["corpus_size"]: row for row in report([{**run, "status": "ok"} for run in runs], 1)}
    assert [run["run_id"] for run in group(runs, 2000, "naive", "failed")] == ["R08"]
    assert counted[2000]["naive"]["wall_ms"] != rows[2000]["naive"]["wall_ms"]
    # An even group whose lower median is not the average of its middle two (lsh at 1000), and odd groups.
    walls = sorted(run["wall_ms"] for run in group(runs, 1000, "lsh"))
    assert len(walls) == 2 and rows[1000]["lsh"]["wall_ms"] == walls[0] != (walls[0] + walls[1]) / 2
    assert len(group(runs, 1000, "naive")) == 3
    # A size whose runs all failed, and a size where only lsh has ok runs.
    assert rows[8000]["naive"]["runs"] == rows[8000]["lsh"]["runs"] == 0 and group(runs, 8000, "naive", "failed")
    assert rows[4000]["naive"]["runs"] == 0 < rows[4000]["lsh"]["runs"] and group(runs, 4000, "naive", "failed")
    # Exactly 3 and 2 ok runs at one size, so min_runs 3 keeps one and drops the other.
    at_3 = {row["corpus_size"]: row for row in report(runs, 3)}
    assert (rows[1000]["naive"]["runs"], rows[1000]["lsh"]["runs"]) == (3, 2)
    assert at_3[1000]["naive"]["wall_ms"] is not None and at_3[1000]["lsh"]["wall_ms"] is None
    # A tie on one metric with lsh winning the other two (2000), lsh slower (1000), and a .5 speedup (2000).
    naive, lsh = rows[2000]["naive"], rows[2000]["lsh"]
    assert naive["tokens"] == lsh["tokens"] and lsh["wall_ms"] < naive["wall_ms"] and lsh["peak_mb"] < naive["peak_mb"]
    assert rows[2000]["lsh_wins"] is False and rows[1000]["speedup_pct"] < 100
    assert (200 * naive["wall_ms"]) % (2 * lsh["wall_ms"]) == lsh["wall_ms"] and rows[2000]["speedup_pct"] == 503
    # Corpus sizes out of order in the log.
    assert list(dict.fromkeys(run["corpus_size"] for run in runs)) == [2000, 1000, 8000, 4000]
    # A group whose three medians come from three different runs (naive at 1000).
    medians = rows[1000]["naive"]
    naive_1000 = group(runs, 1000, "naive")
    sources = {next(run["run_id"] for run in naive_1000 if run[metric] == medians[metric]) for metric in ("wall_ms", "peak_mb", "tokens")}
    assert sources == {"R05", "R10", "R16"}


def write_dataset(folder: Path, data: dict) -> None:
    folder.mkdir(parents=True)
    (folder / "runs.json").write_text(json.dumps(data), encoding="utf-8")


def raw(run_id: str = "R1", **changes) -> dict:
    return {"run_id": run_id, "method": "lsh", "corpus_size": 10, "status": "ok", "wall_ms": 1, "peak_mb": 1, "tokens": 1, **changes}


@pytest.mark.parametrize(
    ("data", "error", "words"),
    [
        ({"runs": [raw(method="fast")]}, ValueError, "method 'fast' is not one of naive, lsh"),
        ({"runs": [raw(status="oom")]}, ValueError, "status 'oom' is not one of ok, failed"),
        ({"runs": [raw(wall_ms=0)]}, ValueError, "wall_ms is not positive: 0"),
        ({"runs": [raw(corpus_size=-10)]}, ValueError, "corpus_size is not positive: -10"),
        ({"runs": [raw(peak_mb=1.5)]}, ValueError, "peak_mb is not an int: 1.5"),
        ({"runs": [raw(tokens=True)]}, ValueError, "tokens is not an int: True"),
        ({"runs": [raw("R1"), raw("R1")]}, ValueError, "run id 'R1' is listed more than once"),
        ({"runs": [raw("R2"), raw("R1")]}, ValueError, "run ids are not sorted ascending"),
        ({"runs": [{"run_id": "R1", "method": "lsh"}]}, TypeError, "every run must be"),
        ({"runs": {}}, TypeError, "must be {runs: [...]}"),
        ({"logs": []}, TypeError, "must be {runs: [...]}"),
    ],
)
def test_the_tools_refuse_invalid_data(tmp_path: Path, monkeypatch, data: dict, error: type, words: str) -> None:
    write_dataset(tmp_path / "small", data)
    monkeypatch.setattr(datasets, "DATA", tmp_path)
    with pytest.raises(error, match=re.escape(words)):
        get_runs(build_output({"dataset": "small"}, DatasetInput), tmp_path)
    with pytest.raises(error):
        pin_benchmark(build_output({"dataset": "small", "min_runs": 1}, BenchmarkInput), tmp_path)


def test_pin_benchmark_echoes_the_task(tmp_path: Path) -> None:
    pin = pin_benchmark(build_output({"dataset": "standard", "min_runs": 2}, BenchmarkInput), tmp_path)
    assert (pin.dataset, pin.min_runs, pin.expected.dataset, pin.expected.min_runs) == (Dataset.STANDARD, 2, Dataset.STANDARD, 2)
    assert len(pin.runs) == 20


async def talk(workspace, script):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "plugin"],
        cwd=str(ROOT),
        env={**os.environ, "NANOAGENT_WORKSPACE": str(workspace), "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)])},
    )
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        return await script(session)


def test_the_server_offers_every_tool_and_answers_over_stdio(tmp_path: Path) -> None:
    async def script(session):
        offered = {tool.name: tool for tool in (await session.list_tools()).tools}
        assert set(offered) == {tool.value for tool in Tool}
        for tool, (given, made) in TOOLS.items():
            assert offered[tool.value].inputSchema == output_schema(given)
            assert offered[tool.value].outputSchema == output_schema(made)
        runs = await session.call_tool("get_runs", {"dataset": "small"})
        assert not runs.isError and len(runs.structuredContent["runs"]) == 10
        pin = await session.call_tool("pin_benchmark", {"dataset": "edge-cases", "min_runs": 3})
        rows = pin.structuredContent["expected"]["rows"]
        assert not pin.isError and rows[0]["lsh"] == {"runs": 2, "wall_ms": None, "peak_mb": None, "tokens": None}
        assert rows[1]["speedup_pct"] == 503
        bad = await session.call_tool("get_runs", {"dataset": "huge"})
        assert bad.isError and "'huge' is not one of" in bad.content[0].text
        low = await session.call_tool("pin_benchmark", {"dataset": "small", "min_runs": 0})
        assert low.isError and "min_runs must be an int from 1 to 10" in low.content[0].text

    anyio.run(talk, tmp_path, script)
    assert list(tmp_path.iterdir()) == [], "the tools never write the workspace"


def test_the_verifier_and_the_server_share_one_rules_module() -> None:
    assert (ROOT / "verifier" / "rules.py").read_bytes() == (ROOT / "src" / "plugin" / "rules.py").read_bytes()


def test_the_verifier_imports_only_the_standard_library_and_the_contract() -> None:
    for path in (ROOT / "verifier").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [node.module]
            else:
                continue
            for name in names:
                top = name.split(".")[0]
                assert top == "contract" or top in sys.stdlib_module_names, f"{path.name} imports {name}"


def test_the_manifest_restates_every_rule_and_names_every_tool() -> None:
    manifest = (ROOT / "nanoagent.yaml").read_text(encoding="utf-8")
    for rule in ("B1.", "B2.", "B3.", "B4.", "B5.", "B6."):
        assert f"      {rule} " in manifest, rule
    for tool in Tool:
        assert f"  {tool.value}:\n    description:" in manifest
    assert "tools: [get_runs]" in manifest and "reference: pin_benchmark" in manifest
    assert "hosts: []" in manifest and "write: [workspace]" in manifest and "spec: nanoagent.plugin/v0001" in manifest
    assert "[3, 5, 8, 9] gives 5" in manifest and "(200 * naive + lsh) // (2 * lsh)" in manifest
    ending = (
        "Do not restate the rules. In your thinking, for each corpus size list only each method's sorted ok values "
        "per metric and the resulting medians. Then immediately call submit with the full output.\n"
    )
    assert manifest.endswith(ending)


def test_the_readme_opens_with_the_manifest_name_and_lists_the_queries() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# GapMap Benchmark Report\n")
    for heading in ("## Tools", "## Layout", "## Develop and run", "## Suggested queries", "## Edge-case coverage", "## Limitations"):
        assert f"\n{heading}\n" in readme, heading
    for dataset, values in QUERIES.items():
        for min_runs in values:
            assert f"| `{dataset}` | {min_runs} |" in readme, (dataset, min_runs)


def test_ui_draws_every_output_from_its_schema() -> None:
    assert sorted(path.name for path in (ROOT / "ui").iterdir()) == ["renderers.css", "renderers.js"]
    assert (ROOT / "ui" / "renderers.js").read_text(encoding="utf-8").strip() == "export default {};"
    assert (ROOT / "ui" / "renderers.css").read_text(encoding="utf-8") == ""


def test_every_tool_is_its_own_module_taking_its_input_and_the_workspace() -> None:
    import inspect

    from plugin.__main__ import IMPLEMENTATIONS

    assert set(IMPLEMENTATIONS) == set(Tool)
    for tool, implementation in IMPLEMENTATIONS.items():
        assert implementation.__module__ == f"plugin.{tool.value}"
        parameters = list(inspect.signature(implementation).parameters.values())
        assert [parameter.name for parameter in parameters] == ["given", "workspace"]
        assert parameters[0].annotation == TOOLS[tool][0].__name__ and parameters[1].annotation == "Path"
