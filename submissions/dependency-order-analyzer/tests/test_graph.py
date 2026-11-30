import copy
import itertools
import random

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import GraphInput, InspectInput
from plugin import analyze_dependencies, inspect_component


@pytest.mark.parametrize("name", ["dag", "cyclic", "self-loop", "empty"])
def test_handwritten_fixtures(name, load_fixture, tmp_path):
    given = build_output(load_fixture(name), GraphInput)
    made = analyze_dependencies(given, tmp_path)
    assert plain_output(made) == load_fixture(f"{name}-expected")
    assert verifier.verify_output("analyze_dependencies", given, made, tmp_path)["valid"]
    assert not list(tmp_path.iterdir())


def test_runtime_does_not_depend_on_input_list_order(load_fixture, tmp_path):
    for name in ["dag", "cyclic", "self-loop"]:
        graph = load_fixture(name)
        expected = load_fixture(f"{name}-expected")
        for seed in range(10):
            random.Random(seed).shuffle(graph["components"])
            random.Random(seed + 10).shuffle(graph["dependencies"])
            assert plain_output(analyze_dependencies(build_output(graph, GraphInput), tmp_path)) == expected


def test_all_directed_graphs_on_three_vertices(tmp_path):
    """Independent brute-force existence oracle, including all self-loops: 512 graphs."""
    names = ["A", "B", "C"]
    possible_edges = list(itertools.product(names, repeat=2))
    for mask in range(1 << len(possible_edges)):
        edges = {edge for bit, edge in enumerate(possible_edges) if mask & (1 << bit)}
        graph = build_output(
            {
                "components": names,
                "dependencies": [{"prerequisite": a, "dependent": b} for a, b in sorted(edges)],
            },
            GraphInput,
        )
        possible_orders = [
            order for order in itertools.permutations(names) if all(order.index(a) < order.index(b) for a, b in edges)
        ]
        made = analyze_dependencies(graph, tmp_path)
        raw = plain_output(made)
        assert (raw["kind"] == "order") == bool(possible_orders), (edges, raw)
        if possible_orders:
            assert tuple(raw["order"]) in possible_orders
        else:
            cycle = raw["cycle"]
            assert cycle[0] == cycle[-1] and len(cycle) > 1
            assert len(set(cycle[:-1])) == len(cycle) - 1
            assert all(edge in edges for edge in itertools.pairwise(cycle))
        assert verifier.verify_task("plan-installation", graph, made, None, tmp_path)["valid"]


@pytest.mark.parametrize("cyclic", [False, True])
def test_deep_graph_has_no_recursion_limit(cyclic, tmp_path):
    names = [f"n{i:04d}" for i in range(3000)]
    pairs = list(itertools.pairwise(names))
    if cyclic:
        pairs.append((names[-1], names[0]))
    graph = build_output(
        {"components": names, "dependencies": [{"prerequisite": a, "dependent": b} for a, b in pairs]},
        GraphInput,
    )
    made = analyze_dependencies(graph, tmp_path)
    assert plain_output(made)["kind"] == ("cycle" if cyclic else "order")
    assert verifier.verify_task("plan-installation", graph, made, None, tmp_path)["valid"]


def test_seeded_larger_graphs(tmp_path):
    for seed in range(30):
        rng = random.Random(seed)
        names = [f"node{i}" for i in range(40)]
        rng.shuffle(names)
        edges = {(names[i], names[j]) for i in range(40) for j in range(i + 1, 40) if rng.random() < 0.12}
        if seed % 2:
            edges.update([(names[0], names[1]), (names[1], names[2]), (names[2], names[0])])
        graph = build_output(
            {"components": names, "dependencies": [{"prerequisite": a, "dependent": b} for a, b in sorted(edges)]},
            GraphInput,
        )
        made = analyze_dependencies(graph, tmp_path)
        assert plain_output(made)["kind"] == ("cycle" if seed % 2 else "order")
        assert verifier.verify_task("plan-installation", graph, made, None, tmp_path)["valid"]


def test_inspection_lists_direct_neighbors_only(load_fixture, tmp_path):
    value = build_output({"graph": load_fixture("dag"), "component": "web"}, InspectInput)
    output = inspect_component(value, tmp_path)
    assert plain_output(output) == {
        "component": "web",
        "prerequisites": ["cache", "database"],
        "dependents": ["metrics"],
    }
    assert verifier.verify_output("inspect_component", value, output, tmp_path)["valid"]


def test_inspection_handles_isolated_and_self_loop(load_fixture, tmp_path):
    for fixture, component, neighbors in [("dag", "docs", []), ("self-loop", "runtime", ["runtime"])]:
        value = build_output({"graph": load_fixture(fixture), "component": component}, InspectInput)
        made = inspect_component(value, tmp_path)
        assert made.prerequisites == neighbors
        assert verifier.verify_output("inspect_component", value, made, tmp_path)["valid"]


def test_functions_preserve_original_input(load_fixture, tmp_path):
    raw = load_fixture("dag")
    before = copy.deepcopy(raw)
    given = build_output(raw, GraphInput)
    analyze_dependencies(given, tmp_path)
    inspect_component(InspectInput(graph=given, component="database"), tmp_path)
    assert raw == before and plain_output(given) == before


def test_branch_without_cycle_before_actual_cycle(tmp_path):
    raw = {
        "components": ["A", "B", "C", "D", "E", "F"],
        "dependencies": [
            {"prerequisite": a, "dependent": b}
            for a, b in [("A", "B"), ("A", "C"), ("C", "A"), ("D", "E"), ("E", "F"), ("F", "D")]
        ],
    }
    # DFS visits blocked downstream leaf B before the actual A -> C -> A cycle.
    made = analyze_dependencies(build_output(raw, GraphInput), tmp_path)
    assert made.cycle == ["A", "C", "A"]
