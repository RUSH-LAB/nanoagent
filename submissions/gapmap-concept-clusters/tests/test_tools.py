"""The tools as the agent and the host call them, the bundled graphs, the MCP server over stdio, and the
plugin's layout: one rules module shared byte for byte, a verifier of standard-library code, and a manifest
that restates every rule."""

from __future__ import annotations

import ast
import json
import os
import sys
from pathlib import Path

import anyio
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import build_output, output_schema, plain_output

from contract import TOOLS, ClusterInput, Dataset, DatasetInput, Tool
from plugin import datasets, get_graph, pin_clusters
from plugin.rules import clusters

ROOT = Path(__file__).resolve().parents[1]


def test_get_graph_gives_the_graph_exactly_as_stored(tmp_path: Path) -> None:
    graph = plain_output(get_graph(build_output({"dataset": "edge-cases"}, DatasetInput), tmp_path))
    raw = json.loads((datasets.DATA / "edge-cases" / "graph.json").read_text(encoding="utf-8"))
    assert graph == raw


@pytest.mark.parametrize("dataset", list(Dataset))
def test_every_graph_is_small_and_valid(dataset: Dataset) -> None:
    concepts, edges = datasets.load(dataset)
    # The agent works the clusters out in its reasoning, which the hosted model caps at about 2,000 tokens
    # a reply: a graph stays within 16 concepts and 20 edges.
    assert 8 <= len(concepts) <= 16
    assert 10 <= len(edges) <= 20


def test_the_edge_cases_graph_has_every_boundary_case() -> None:
    concepts, edges = datasets.load(Dataset.EDGE_CASES)
    ends = {end for edge in edges for end in (edge["a"], edge["b"])}
    scores = {(edge["a"], edge["b"]): edge["score"] for edge in edges}
    assert "ontology" in concepts and "ontology" not in ends, "a concept with no edge at all"
    assert [edge for edge in edges if "tokenization" in (edge["a"], edge["b"])] == [{"a": "tokenization", "b": "tokenization", "score": 100}]
    assert scores[("transformer", "seq2seq")] == 85 and scores[("bert", "transformer")] == 84, "at and just below 85"
    assert scores[("fasttext", "glove")] == 70 and scores[("elmo", "fasttext")] == 69, "at and just below 70"
    assert scores[("bert", "roberta")] < 85 <= scores[("roberta", "bert")], "a pair both ways, one listing kept"
    assert scores[("gpt 35", "gpt 4o")] < 85 <= min(scores[("gpt 35", "gpt 4")], scores[("gpt 4", "gpt 4o")]), "a chain"
    assert scores[("gpt 4o", "llama 7b")] == 0, "an edge kept only at threshold 0"
    assert scores[("llama 7b", "llama 13b")] == 100, "an edge kept even at threshold 100"
    assert concepts.index("llama 13b") < concepts.index("llama 7b") and concepts.index("gpt 35") < concepts.index("gpt 4"), "string order"
    first = next(edge for edge in edges if "attention" in (edge["a"], edge["b"]) or "seq2seq" in (edge["a"], edge["b"]))
    assert first["a"] == "seq2seq" and clusters(concepts, edges, 85)[0]["name"] == "attention"


def write_graph(folder: Path, graph: dict) -> None:
    folder.mkdir(parents=True)
    (folder / "graph.json").write_text(json.dumps(graph), encoding="utf-8")


@pytest.mark.parametrize(
    ("graph", "error", "words"),
    [
        ({"concepts": ["a", "b"], "edges": [{"a": "a", "b": "c", "score": 50}]}, ValueError, "'c', which is not a concept"),
        ({"concepts": ["a", "b"], "edges": [{"a": "a", "b": "b", "score": 101}]}, ValueError, "not 101"),
        ({"concepts": ["a", "b"], "edges": [{"a": "a", "b": "b", "score": 50.5}]}, ValueError, "not 50.5"),
        ({"concepts": ["a", "Gpt-4"], "edges": []}, ValueError, "outside [a-z0-9 ]"),
        ({"concepts": ["a", "a"], "edges": []}, ValueError, "listed more than once"),
        ({"concepts": ["b", "a"], "edges": []}, ValueError, "not sorted ascending"),
        ({"concepts": ["a", "b"], "edges": [{"a": "b", "b": "a", "score": 1}, {"a": "a", "b": "b", "score": 1}]}, ValueError, "not sorted by"),
        ({"concepts": ["a"], "edges": [{"a": "a", "b": "a"}]}, TypeError, "every edge must be"),
        ({"concepts": ["a"]}, TypeError, "must be {concepts, edges}"),
    ],
)
def test_the_tools_refuse_an_invalid_graph(tmp_path: Path, monkeypatch, graph: dict, error: type, words: str) -> None:
    write_graph(tmp_path / "small", graph)
    monkeypatch.setattr(datasets, "DATA", tmp_path)
    with pytest.raises(error, match=words.replace("[", r"\[").replace("{", r"\{")):
        get_graph(build_output({"dataset": "small"}, DatasetInput), tmp_path)
    with pytest.raises(error):
        pin_clusters(build_output({"dataset": "small", "threshold": 50}, ClusterInput), tmp_path)


def test_pin_clusters_echoes_the_task(tmp_path: Path) -> None:
    pin = pin_clusters(build_output({"dataset": "standard", "threshold": 70}, ClusterInput), tmp_path)
    assert pin.dataset is Dataset.STANDARD and pin.threshold == 70
    assert pin.expected.dataset is Dataset.STANDARD and pin.expected.threshold == 70
    assert sorted(member for cluster in pin.expected.clusters for member in cluster.members) == pin.concepts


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
        graph = await session.call_tool("get_graph", {"dataset": "small"})
        assert not graph.isError and len(graph.structuredContent["concepts"]) == 10
        pin = await session.call_tool("pin_clusters", {"dataset": "edge-cases", "threshold": 100})
        assert not pin.isError and pin.structuredContent["expected"]["clusters"][8] == {"name": "llama 13b", "members": ["llama 13b", "llama 7b"]}
        bad = await session.call_tool("get_graph", {"dataset": "huge"})
        assert bad.isError and "'huge' is not one of" in bad.content[0].text
        out = await session.call_tool("pin_clusters", {"dataset": "small", "threshold": 101})
        assert out.isError and "threshold must be an integer from 0 to 100, not 101" in out.content[0].text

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
    for rule in ("R1.", "R2.", "R3.", "R4.", "R5.", "R6."):
        assert f"      {rule} " in manifest, rule
    for tool in Tool:
        assert f"  {tool.value}:\n    description:" in manifest
    assert "tools: [get_graph]" in manifest and "reference: pin_clusters" in manifest
    assert "hosts: []" in manifest and "write: [workspace]" in manifest and "spec: nanoagent.plugin/v0001" in manifest
    ending = "Do not restate the rules. In your thinking, list only the kept edges, then the clusters. Then immediately call submit with the full output.\n"
    assert manifest.endswith(ending)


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
