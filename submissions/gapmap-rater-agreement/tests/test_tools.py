"""The tools as the agent and the host call them, the bundled tables, the MCP server over stdio, and the
plugin's layout: one rules module shared byte for byte, a verifier of standard-library code, and a manifest
that restates every rule."""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

import anyio
import pytest
from helpers import KAPPA_NEGATIVE, KAPPA_NULL, KAPPA_ONE, QUERIES
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import build_output, output_schema, plain_output

from contract import TOOLS, AgreementInput, Dataset, DatasetInput, Tool
from plugin import datasets, get_ratings, pin_agreement
from plugin.rules import agreement, counts

ROOT = Path(__file__).resolve().parents[1]


def test_get_ratings_gives_the_table_exactly_as_stored(tmp_path: Path) -> None:
    found = plain_output(get_ratings(build_output({"dataset": "edge-cases"}, DatasetInput), tmp_path))
    raw = json.loads((datasets.DATA / "edge-cases" / "ratings.json").read_text(encoding="utf-8"))
    assert found == raw


def missing(gaps: list[dict], raters: list[str]) -> int:
    return sum(rater not in gap["ratings"] for gap in gaps for rater in raters)


@pytest.mark.parametrize("dataset", list(Dataset))
def test_every_dataset_is_small_and_valid(dataset: Dataset) -> None:
    labels, raters, gaps = datasets.load(dataset)
    # The agent lists every complete gap's vote counts, the sums and every majority in its reasoning, which
    # the hosted model caps at about 2,000 tokens a reply: at most 10 gaps, 4 raters and 3 labels.
    assert 4 <= len(gaps) <= 10
    assert 2 <= len(raters) <= 4
    assert 2 <= len(labels) <= 3
    assert QUERIES[dataset.value][0] == raters


def test_small_has_no_missing_rating_and_standard_one_or_two() -> None:
    small, standard = datasets.load(Dataset.SMALL), datasets.load(Dataset.STANDARD)
    assert (len(small[0]), len(small[1]), len(small[2])) == (2, 3, 6) and missing(small[2], small[1]) == 0
    assert (len(standard[0]), len(standard[1]), len(standard[2])) == (3, 4, 10) and 1 <= missing(standard[2], standard[1]) <= 2


def test_the_edge_cases_table_has_every_boundary_case() -> None:
    labels, raters, gaps = datasets.load(Dataset.EDGE_CASES)
    by_id = {gap["gap_id"]: gap for gap in gaps}
    every, pair = QUERIES["edge-cases"]
    found = {gap["gap_id"]: gap for gap in agreement(labels, gaps, every)["gaps"]}
    complete = [gap["gap_id"] for gap in gaps if set(every) <= set(gap["ratings"])]
    # A gap with a missing rating, kept out of kappa but given a majority (G09: 2 to 1).
    assert "G09" not in complete and found["G09"]["majority"] == "not_novel" and counts(by_id["G09"], labels, every) == [1, 0, 2]
    # Incomplete gaps whose present ratings agree: a majority, but not unanimous.
    for gap_id in ("G05", "G08", "G10"):
        assert gap_id not in complete and found[gap_id]["majority"] and not found[gap_id]["unanimous"]
    # A 1-1-1 tie (G06) and a 1-1 tie among the present ratings (G07).
    assert counts(by_id["G06"], labels, every) == [1, 1, 1] and found["G06"]["majority"] is None
    assert sorted(counts(by_id["G07"], labels, every)) == [0, 1, 1] and found["G07"]["majority"] is None
    assert sorted(counts(by_id["G07"], labels, ["R1", "R3", "R4"])) == [0, 1, 1], "1-1 with one rating missing"
    # Unanimous gaps, and a label no complete gap uses although an incomplete one does.
    assert [gap_id for gap_id, gap in found.items() if gap["unanimous"]] == ["G01", "G03"]
    everyone = agreement(labels, gaps, every)
    assert everyone["label_totals"][1] == {"label": "partly_novel", "votes": 0} and "partly_novel" in by_id["G06"]["ratings"].values()
    # A kappa whose raw fraction needs reducing: -24/168 -> -1/7, and 14/98 -> 1/7 for the subset.
    assert everyone["kappa"] == {"numerator": -1, "denominator": 7}
    # The 2-rater subset changes which gaps are complete, and leaves G08 with no selected rating.
    subset = agreement(labels, gaps, pair)
    assert len(pair) == 2 and subset["complete_gaps"] == 7 > everyone["complete_gaps"] == 4
    assert counts(by_id["G08"], labels, pair) == [0, 0, 0] and subset["gaps"][7]["majority"] is None
    # The test-only selections: kappa null on one label, exactly 1 with two labels, and negative.
    null, one, negative = (agreement(labels, gaps, chosen) for chosen in (KAPPA_NULL, KAPPA_ONE, KAPPA_NEGATIVE))
    assert null["kappa"] is None and null["complete_gaps"] > 0 and [total["votes"] > 0 for total in null["label_totals"]] == [True, False, False]
    assert one["kappa"] == {"numerator": 1, "denominator": 1} and sum(total["votes"] > 0 for total in one["label_totals"]) == 2
    assert negative["kappa"]["numerator"] < 0
    assert raters == ["R1", "R2", "R3", "R4"]


def write_dataset(folder: Path, data: dict) -> None:
    folder.mkdir(parents=True)
    (folder / "ratings.json").write_text(json.dumps(data), encoding="utf-8")


def table(**changes) -> dict:
    return {"labels": ["yes", "no"], "raters": ["R1", "R2"], "gaps": [{"gap_id": "G1", "pair": ["a", "b"], "ratings": {"R1": "yes"}}], **changes}


def rated(gap_id: str = "G1", **ratings) -> dict:
    return {"gap_id": gap_id, "pair": ["a", "b"], "ratings": ratings}


@pytest.mark.parametrize(
    ("data", "error", "words"),
    [
        (table(labels=[]), ValueError, "a table needs at least 2 labels, not 0"),
        (table(labels=["yes", "yes"]), ValueError, "label 'yes' is listed more than once"),
        (table(raters=["R2", "R1"]), ValueError, "raters are not sorted ascending"),
        (table(raters=["R1", "R1"]), ValueError, "rater 'R1' is listed more than once"),
        (table(gaps=[rated(R3="yes")]), ValueError, "gap G1 is rated by 'R3', who is not a rater of the table"),
        (table(gaps=[rated(R1="maybe")]), ValueError, "gap G1's rating by R1 is 'maybe', which is not a label of the table"),
        (table(gaps=[rated("G2"), rated("G1")]), ValueError, "gap ids are not sorted ascending"),
        (table(gaps=[rated("G1"), rated("G1")]), ValueError, "gap id 'G1' is listed more than once"),
        (table(gaps=[{"gap_id": "G1", "ratings": {}}]), TypeError, "every gap must be"),
        ({"labels": ["yes", "no"], "raters": ["R1"]}, TypeError, "must be {labels, raters, gaps}"),
        (table(raters="R1"), TypeError, "labels, raters and gaps must be lists"),
    ],
)
def test_the_tools_refuse_invalid_data(tmp_path: Path, monkeypatch, data: dict, error: type, words: str) -> None:
    write_dataset(tmp_path / "small", data)
    monkeypatch.setattr(datasets, "DATA", tmp_path)
    with pytest.raises(error, match=re.escape(words)):
        get_ratings(build_output({"dataset": "small"}, DatasetInput), tmp_path)
    with pytest.raises(error):
        pin_agreement(build_output({"dataset": "small", "raters": ["R1", "R2"]}, AgreementInput), tmp_path)


def test_pin_agreement_echoes_the_task(tmp_path: Path) -> None:
    pin = pin_agreement(build_output({"dataset": "standard", "raters": ["R1", "R3"]}, AgreementInput), tmp_path)
    assert (pin.dataset, pin.raters, pin.expected.dataset, pin.expected.raters) == (Dataset.STANDARD, ["R1", "R3"], Dataset.STANDARD, ["R1", "R3"])
    assert pin.table_raters == ["R1", "R2", "R3", "R4"] and len(pin.gaps) == 10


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
        ratings = await session.call_tool("get_ratings", {"dataset": "small"})
        assert not ratings.isError and len(ratings.structuredContent["gaps"]) == 6
        pin = await session.call_tool("pin_agreement", {"dataset": "edge-cases", "raters": ["R2", "R3"]})
        assert not pin.isError and pin.structuredContent["expected"]["kappa"] is None
        pin = await session.call_tool("pin_agreement", {"dataset": "edge-cases", "raters": ["R2", "R4"]})
        assert pin.structuredContent["expected"]["kappa"] == {"numerator": 1, "denominator": 7}
        bad = await session.call_tool("get_ratings", {"dataset": "huge"})
        assert bad.isError and "'huge' is not one of" in bad.content[0].text
        one = await session.call_tool("pin_agreement", {"dataset": "small", "raters": ["R1"]})
        assert one.isError and "at least 2 raters" in one.content[0].text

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
    for rule in ("G1.", "G2.", "G3.", "G4.", "G5.", "G6."):
        assert f"      {rule} " in manifest, rule
    for tool in Tool:
        assert f"  {tool.value}:\n    description:" in manifest
    assert "tools: [get_ratings]" in manifest and "reference: pin_agreement" in manifest
    assert "hosts: []" in manifest and "write: [workspace]" in manifest and "spec: nanoagent.plugin/v0001" in manifest
    assert "kappa = (M * (S - M) - (n - 1) * T) / ((n - 1) * (M * M - T))" in manifest
    assert "kappa is null if M * M = T" in manifest
    ending = (
        "Do not restate the rules. In your thinking, list only each complete gap's vote counts, then S, label_totals, "
        "T, M and the reduced kappa, then each gap's majority. Then immediately call submit with the full output.\n"
    )
    assert manifest.endswith(ending)


def test_the_readme_and_product_say_the_ratings_are_synthetic() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# GapMap Rater Agreement\n")
    for heading in ("## Tools", "## Layout", "## Develop and run", "## Suggested queries", "## Edge-case coverage", "## Limitations"):
        assert f"\n{heading}\n" in readme, heading
    for dataset, picks in QUERIES.items():
        for raters in picks:
            assert f"| `{dataset}` | {', '.join(raters)} |" in readme, (dataset, raters)
    assert "synthetic" in readme and "synthetic" in (ROOT / "product" / "product.yaml").read_text(encoding="utf-8")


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
