import copy
import itertools

import pytest
from slimconfig import build_output

import verifier
from contract import AnalysisOutput, ComponentOutput, GraphInput, InspectInput
from plugin import analyze_dependencies, inspect_component


def check(graph, answer, task="plan-installation"):
    return verifier.verify_task(
        task, build_output(graph, GraphInput), build_output(answer, AnalysisOutput), None, "unused"
    )


@pytest.mark.parametrize("task", ["plan-installation", "analyze-dependencies"])
def test_accepts_alternative_order(task, load_fixture):
    answer = {
        "kind": "order",
        "order": ["runtime", "database", "docs", "cache", "worker", "web", "metrics"],
        "cycle": [],
    }
    assert check(load_fixture("dag"), answer, task)["valid"]


@pytest.mark.parametrize("cycle", [["auth", "database", "web", "auth"], ["web", "auth", "database", "web"]])
def test_accepts_cycle_rotations(cycle, load_fixture):
    assert check(load_fixture("cyclic"), {"kind": "cycle", "order": [], "cycle": cycle})["valid"]


@pytest.mark.parametrize(
    "order",
    [
        [],
        ["runtime", "cache", "database", "web", "worker", "metrics"],
        ["docs", "runtime", "cache", "database", "web", "worker", "metrics", "docs"],
        ["docs", "runtime", "cache", "database", "web", "worker", "worker"],
        ["docs", "runtime", "cache", "database", "web", "worker", "ghost"],
        ["docs", "runtime", "cache", "database", "web", "worker", "Metrics"],
        ["docs", "runtime", "cache", "web", "database", "worker", "metrics"],
        ["metrics", "worker", "web", "database", "cache", "runtime", "docs"],
    ],
)
def test_rejects_incorrect_orders(order, load_fixture):
    assert not check(load_fixture("dag"), {"kind": "order", "order": order, "cycle": []})["valid"]


@pytest.mark.parametrize(
    "cycle",
    [
        [],
        ["auth"],
        ["auth", "database", "web"],
        ["auth", "web", "database", "auth"],
        ["worker", "metrics", "worker"],
        ["auth", "auth"],
        ["ghost", "ghost"],
        ["auth", "database", "web", "auth", "database", "web", "auth"],
        ["Auth", "database", "web", "Auth"],
    ],
)
def test_rejects_incorrect_cycles(cycle, load_fixture):
    assert not check(load_fixture("cyclic"), {"kind": "cycle", "order": [], "cycle": cycle})["valid"]


def test_no_fake_cycle_in_dag_and_no_order_in_cyclic_graph(load_fixture):
    assert not check(load_fixture("dag"), {"kind": "cycle", "order": [], "cycle": ["web", "database", "web"]})["valid"]
    graph = load_fixture("cyclic")
    assert not check(graph, {"kind": "order", "order": graph["components"], "cycle": []})["valid"]


@pytest.mark.parametrize("kind", ["order", "cycle"])
def test_rejects_contradictory_fields(kind, load_fixture):
    answer = load_fixture("dag-expected" if kind == "order" else "cyclic-expected")
    answer["cycle" if kind == "order" else "order"] = ["docs"]
    assert not check(load_fixture("dag" if kind == "order" else "cyclic"), answer)["valid"]


def test_any_cycle_in_disconnected_graph_is_enough():
    graph = {
        "components": ["A", "B", "C", "D", "isolated"],
        "dependencies": [
            {"prerequisite": a, "dependent": b} for a, b in [("A", "B"), ("B", "A"), ("C", "D"), ("D", "C")]
        ],
    }
    for cycle in [["A", "B", "A"], ["C", "D", "C"]]:
        assert check(graph, {"kind": "cycle", "order": [], "cycle": cycle})["valid"]


def test_empty_singleton_and_exact_identifier_rules():
    cases = [[], ["only"], ["A", "a", "build tools", "λ", "é", "e\u0301"]]
    for names in cases:
        assert check({"components": names, "dependencies": []}, {"kind": "order", "order": names[::-1], "cycle": []})[
            "valid"
        ]
    assert not check({"components": ["A"], "dependencies": []}, {"kind": "cycle", "order": [], "cycle": ["A", "A"]})[
        "valid"
    ]
    assert not check({"components": [], "dependencies": []}, {"kind": "cycle", "order": [], "cycle": []})["valid"]


@pytest.mark.parametrize(
    "graph",
    [
        {"components": ["A", "A"], "dependencies": []},
        {"components": [""], "dependencies": []},
        {"components": ["   "], "dependencies": []},
        {"components": [" A"], "dependencies": []},
        {"components": ["A\t"], "dependencies": []},
        {"components": ["A"], "dependencies": [{"prerequisite": "unknown", "dependent": "A"}]},
        {"components": ["A"], "dependencies": [{"prerequisite": "A", "dependent": "unknown"}]},
        {"components": [], "dependencies": [{"prerequisite": "A", "dependent": "A"}]},
        {"components": ["A"], "dependencies": [{"prerequisite": "A", "dependent": "A"}] * 2},
    ],
)
def test_invalid_graph_rejected_by_runtime_and_verifier(graph, tmp_path):
    value = build_output(graph, GraphInput)
    assert not verifier.verify_input("analyze_dependencies", value)["valid"]
    assert not verifier.verify_task(
        "plan-installation", value, AnalysisOutput(kind=None, order=[], cycle=[]), None, "unused"
    )["valid"]
    with pytest.raises(ValueError):
        analyze_dependencies(value, tmp_path)
    inspected = InspectInput(graph=value, component="A")
    assert not verifier.verify_input("inspect_component", inspected)["valid"]
    with pytest.raises(ValueError):
        inspect_component(inspected, tmp_path)


@pytest.mark.parametrize(
    "graph",
    [
        None,
        {},
        {"components": [], "dependencies": [], "extra": True},
        {"components": "A", "dependencies": []},
        {"components": [1], "dependencies": []},
        {"components": [True], "dependencies": []},
        {"components": [None], "dependencies": []},
        {"components": [], "dependencies": None},
        {"components": ["A"], "dependencies": [{}]},
        {"components": ["A"], "dependencies": [{"prerequisite": "A", "dependent": 2}]},
        {"components": ["A"], "dependencies": [{"prerequisite": "A", "dependent": "A", "optional": True}]},
    ],
)
def test_contract_rejects_malformed_graph(graph):
    with pytest.raises(ValueError):
        build_output(graph, GraphInput)


@pytest.mark.parametrize(
    "answer",
    [
        None,
        {},
        {"kind": "order", "order": []},
        {"kind": "unknown", "order": [], "cycle": []},
        {"kind": True, "order": [], "cycle": []},
        {"kind": "order", "order": None, "cycle": []},
        {"kind": "order", "order": [1], "cycle": []},
        {"kind": "order", "order": [], "cycle": [], "ok": True},
        {"kind": "cycle", "order": [], "cycle": [None]},
    ],
)
def test_contract_rejects_missing_and_malformed_output(answer):
    with pytest.raises(ValueError):
        build_output(answer, AnalysisOutput)


def test_missing_values_and_unknown_entrypoints(load_fixture):
    graph = build_output(load_fixture("dag"), GraphInput)
    for tool in ["analyze_dependencies", "inspect_component", "unknown"]:
        assert not verifier.verify_input(tool, None)["valid"]
    assert not verifier.verify_output("analyze_dependencies", graph, None, "unused")["valid"]
    assert not verifier.verify_task("plan-installation", graph, None, None, "unused")["valid"]
    assert not verifier.verify_task("plan-installation", None, None, None, "unused")["valid"]
    assert not verifier.verify_task("unknown", graph, None, None, "unused")["valid"]


@pytest.mark.parametrize("field", ["component", "prerequisites", "dependents"])
def test_rejects_changed_neighbor_output(field, load_fixture, tmp_path):
    given = build_output({"graph": load_fixture("dag"), "component": "web"}, InspectInput)
    raw = {"component": "web", "prerequisites": ["cache", "database"], "dependents": ["metrics"]}
    raw[field] = "worker" if field == "component" else []
    assert not verifier.verify_output("inspect_component", given, build_output(raw, ComponentOutput), tmp_path)["valid"]


def test_rejects_unknown_inspected_component(load_fixture, tmp_path):
    value = build_output({"graph": load_fixture("dag"), "component": "unknown"}, InspectInput)
    assert not verifier.verify_input("inspect_component", value)["valid"]
    with pytest.raises(ValueError):
        inspect_component(value, tmp_path)


def test_tool_and_task_both_reject_changed_answer(load_fixture):
    graph = build_output(load_fixture("dag"), GraphInput)
    raw = copy.deepcopy(load_fixture("dag-expected"))
    raw["order"].pop(0)
    answer = build_output(raw, AnalysisOutput)
    assert not verifier.verify_output("analyze_dependencies", graph, answer, "unused")["valid"]
    assert not verifier.verify_task("analyze-dependencies", graph, answer, None, "unused")["valid"]


def test_exhaustive_certificate_acceptance_on_three_vertices():
    """Check every permutation and simple directed cycle for each of 512 graphs."""
    names = ["A", "B", "C"]
    possible = list(itertools.product(names, repeat=2))
    for mask in range(1 << len(possible)):
        edges = {edge for bit, edge in enumerate(possible) if mask & (1 << bit)}
        graph = {"components": names, "dependencies": [{"prerequisite": a, "dependent": b} for a, b in sorted(edges)]}
        for order in itertools.permutations(names):
            expected = all(order.index(a) < order.index(b) for a, b in edges)
            assert check(graph, {"kind": "order", "order": list(order), "cycle": []})["valid"] == expected
        for size in range(1, 4):
            for path in itertools.permutations(names, size):
                cycle = [*path, path[0]]
                expected = all(edge in edges for edge in itertools.pairwise(cycle))
                assert check(graph, {"kind": "cycle", "order": [], "cycle": cycle})["valid"] == expected
