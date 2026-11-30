from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import GraphInput, GraphOutput, LookupInput, LookupOutput, SaveInput, SaveOutput
from plugin.graph import lookup_companies, pin_graph, save_graph

SLUGS = ["doordash", "instacart", "benchling", "amplitude", "segment"]


def key(slugs: list[str], workspace: Path) -> GraphOutput:
    return build_output(plain_output(pin_graph(build_output({"companies": slugs}, GraphInput), workspace)), GraphOutput)


def saved(graph: dict, workspace: Path) -> dict:
    """Saves the graph the way the agent does, through save_graph, and returns the submission."""
    given = build_output({"nodes": graph["nodes"], "edges": graph["edges"]}, SaveInput)
    out = build_output(plain_output(save_graph(given, workspace)), SaveOutput)
    assert verifier.verify_output("save_graph", given, out, str(workspace))["valid"] is True
    return {**graph, "path": out.path}


def check(submission: dict, workspace: Path, slugs: list[str] = SLUGS) -> dict:
    given = build_output({"companies": slugs}, GraphInput)
    return verifier.verify_task("build-graph", given, build_output(submission, GraphOutput), key(slugs, workspace), str(workspace))


def failing(verdict: dict) -> list[str]:
    return [entry["id"] for entry in verdict["details"]["constraints"] if not entry["ok"]]


def gold(workspace: Path, slugs: list[str] = SLUGS) -> dict:
    return plain_output(key(slugs, workspace))


def test_the_answer_key_follows_the_rules(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    edges = {(e["source"], e["relation"], e["target"]) for e in graph["edges"]}
    assert ("company:doordash", "COMPETES_WITH", "company:instacart") in edges  # both Food and Beverage
    assert ("company:amplitude", "COMPETES_WITH", "company:segment") in edges  # both Analytics
    assert not any(e[1] == "COMPETES_WITH" and "benchling" in e[0] + e[2] for e in edges)  # one tag only
    assert {"id": "batch:summer-2012", "kind": "Batch", "name": "Summer 2012"} in graph["nodes"]  # instacart and benchling share it
    assert sum(1 for n in graph["nodes"] if n["id"] == "location:san-francisco-ca-usa") == 1
    assert len(graph["nodes"]) == 5 + 4 + 1 + 4 and len(graph["edges"]) == 5 + 5 + 9 + 2


def test_approves_the_correct_graph(tmp_path: Path) -> None:
    verdict = check(saved(gold(tmp_path), tmp_path), tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_lookup_gives_rule_following_ids(tmp_path: Path) -> None:
    given = build_output({"companies": ["airbnb"]}, LookupInput)
    out = build_output(plain_output(lookup_companies(given, tmp_path)), LookupOutput)
    assert out.companies[0].industry_ids == ["industry:consumer", "industry:travel-leisure-and-tourism"]
    assert verifier.verify_output("lookup_companies", given, out, str(tmp_path))["valid"] is True
    forged = build_output({"companies": [{**plain_output(out.companies[0]), "batch_id": "batch:w09"}]}, LookupOutput)
    assert verifier.verify_output("lookup_companies", given, forged, str(tmp_path))["valid"] is False


def test_rejects_a_missing_competitor_edge(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    graph["edges"] = [e for e in graph["edges"] if e["relation"] != "COMPETES_WITH"]
    verdict = check(saved(graph, tmp_path), tmp_path)
    assert failing(verdict) == ["no-missing-edges"] and "2 edges missing" in verdict["message"]


def test_rejects_a_reversed_or_invented_edge(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    graph["edges"] = [
        {**e, "source": e["target"], "target": e["source"]} if e["relation"] == "COMPETES_WITH" else e for e in graph["edges"]
    ]
    assert set(failing(check(saved(graph, tmp_path), tmp_path))) == {"no-missing-edges", "no-extra-edges"}
    graph = gold(tmp_path)
    graph["edges"].append({"source": "company:doordash", "relation": "COMPETES_WITH", "target": "company:benchling"})
    assert failing(check(saved(graph, tmp_path), tmp_path)) == ["no-extra-edges"]


def test_rejects_missing_extra_and_mislabelled_nodes(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    graph["nodes"].append({"id": "industry:ai", "kind": "Industry", "name": "AI"})
    assert failing(check(saved(graph, tmp_path), tmp_path)) == ["no-extra-nodes"]
    graph = gold(tmp_path)
    graph["nodes"] = [{**n, "name": "S12"} if n["id"] == "batch:summer-2012" else n for n in graph["nodes"]]
    assert failing(check(saved(graph, tmp_path), tmp_path)) == ["nodes-exact"]
    graph = gold(tmp_path)
    graph["nodes"] = [n for n in graph["nodes"] if n["kind"] != "Location"]
    graph["edges"] = [e for e in graph["edges"] if e["relation"] != "LOCATED_IN"]
    assert set(failing(check(saved(graph, tmp_path), tmp_path))) == {"no-missing-nodes", "no-missing-edges"}


def test_rejects_duplicates_and_dangling_edges_that_bypassed_save_graph(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    submission = saved(graph, tmp_path)
    doubled = {**submission, "nodes": submission["nodes"] + submission["nodes"][:1]}
    assert "no-duplicates" in failing(check(doubled, tmp_path))
    dangling = {**submission, "nodes": [n for n in submission["nodes"] if n["id"] != "company:segment"]}
    assert "no-dangling-edges" in failing(check(dangling, tmp_path))
    with pytest.raises(ValueError, match="names no node"):
        save_graph(build_output({"nodes": dangling["nodes"], "edges": dangling["edges"]}, SaveInput), tmp_path)


def test_rejects_an_unsaved_or_different_file(tmp_path: Path) -> None:
    graph = gold(tmp_path)
    assert failing(check({**graph, "path": "graphs/graph.json"}, tmp_path)) == ["saved-file"]  # never saved
    submission = saved(graph, tmp_path)
    file = tmp_path / "graphs" / "graph.json"
    stored = json.loads(file.read_text())
    stored["edges"] = stored["edges"][:-1]
    file.write_text(json.dumps(stored))
    assert failing(check(submission, tmp_path)) == ["saved-file"]
    file.write_text("{not json")
    assert failing(check(submission, tmp_path)) == ["saved-file"]
    assert failing(check({**submission, "path": "../graph.json"}, tmp_path)) == ["saved-file"]


def test_boundary_a_single_company(tmp_path: Path) -> None:
    graph = gold(tmp_path, ["codecademy"])
    assert len(graph["nodes"]) == 4 and len(graph["edges"]) == 3
    assert check(saved(graph, tmp_path), tmp_path, ["codecademy"])["valid"] is True


def test_refuses_bad_company_lists(tmp_path: Path) -> None:
    for slugs in ([], ["doordash", "doordash"], ["x"] * 16):
        assert verifier.verify_input("lookup_companies", build_output({"companies": slugs}, LookupInput))["valid"] is False
    with pytest.raises(ValueError, match="no company with slug"):
        lookup_companies(build_output({"companies": ["openai"]}, LookupInput), tmp_path)
    assert verifier.verify_task("build-graph", build_output({"companies": SLUGS}, GraphInput),
                                key(SLUGS, tmp_path), None, str(tmp_path))["valid"] is False
