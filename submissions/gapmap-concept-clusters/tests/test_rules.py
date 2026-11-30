"""The rules one at a time: which edges are kept (R1 to R3), the clusters they make (R4), their order and names
(R5, R6), and the checks on a graph and a threshold."""

from __future__ import annotations

import pytest

from plugin.rules import clusters, concept_problem, graph_problem, kept, threshold_problem


def edge(a: str, b: str, score: int) -> dict:
    return {"a": a, "b": b, "score": score}


def test_r1_keeps_a_score_equal_to_the_threshold_and_drops_one_below() -> None:
    assert kept([edge("a", "b", 85)], 85) == [("a", "b")]
    assert kept([edge("a", "b", 84)], 85) == []
    assert kept([edge("a", "b", 0)], 0) == [("a", "b")]
    assert kept([edge("a", "b", 99)], 100) == []


def test_r2_ignores_a_self_loop_whatever_its_score() -> None:
    assert kept([edge("a", "a", 100)], 0) == []
    assert clusters(["a", "b"], [edge("a", "a", 100)], 0) == [{"name": "a", "members": ["a"]}, {"name": "b", "members": ["b"]}]


def test_r3_links_a_repeated_pair_if_any_listing_is_kept_in_either_direction() -> None:
    assert kept([edge("a", "b", 60), edge("b", "a", 90)], 85) == [("a", "b")]
    assert kept([edge("a", "b", 60), edge("a", "b", 90)], 85) == [("a", "b")]
    assert kept([edge("a", "b", 60), edge("b", "a", 70)], 85) == []


def test_r4_is_transitive_and_keeps_every_concept_once() -> None:
    edges = [edge("a", "b", 90), edge("b", "c", 90), edge("a", "c", 10)]
    assert clusters(["a", "b", "c", "d"], edges, 85) == [{"name": "a", "members": ["a", "b", "c"]}, {"name": "d", "members": ["d"]}]


def test_r5_and_r6_sort_members_and_clusters_in_python_string_order() -> None:
    concepts = ["gpt 35", "gpt 4", "llama 13b", "llama 7b"]
    found = clusters(concepts, [edge("llama 7b", "llama 13b", 100), edge("gpt 4", "gpt 35", 100)], 50)
    assert found == [{"name": "gpt 35", "members": ["gpt 35", "gpt 4"]}, {"name": "llama 13b", "members": ["llama 13b", "llama 7b"]}]


def test_a_graph_with_no_edges_is_all_singletons() -> None:
    assert clusters(["x", "y"], [], 0) == [{"name": "x", "members": ["x"]}, {"name": "y", "members": ["y"]}]
    assert clusters([], [], 0) == []


@pytest.mark.parametrize(
    ("concept", "words"),
    [("Bert", "outside [a-z0-9 ]"), ("gpt-4", "'-'"), (" bert", "leading"), ("a  b", "double"), ("", "non-empty"), (4, "non-empty")],
)
def test_concept_problem_refuses_an_unnormalized_concept(concept, words: str) -> None:
    assert words in concept_problem(concept)


def test_concept_problem_accepts_a_normalized_concept() -> None:
    assert concept_problem("gpt 4o") is None and concept_problem("word2vec") is None


@pytest.mark.parametrize(("threshold", "ok"), [(0, True), (100, True), (55, True), (-1, False), (101, False), (True, False), (85.0, False), ("85", False)])
def test_threshold_problem_wants_an_int_from_0_to_100(threshold, ok: bool) -> None:
    assert (threshold_problem(threshold) is None) is ok


@pytest.mark.parametrize(
    ("concepts", "edges", "words"),
    [
        (["b", "a"], [], "not sorted ascending"),
        (["a", "a"], [], "listed more than once"),
        (["a", "B"], [], "outside [a-z0-9 ]"),
        (["a", "b"], [edge("a", "c", 50)], "'c', which is not a concept"),
        (["a", "b"], [edge("a", "b", 101)], "not 101"),
        (["a", "b"], [edge("a", "b", True)], "not True"),
        (["a", "b"], [edge("b", "a", 50), edge("a", "b", 50)], "not sorted by (a, b, score)"),
        (["a", "b"], [edge("a", "b", 90), edge("a", "b", 50)], "not sorted by (a, b, score)"),
    ],
)
def test_graph_problem_names_what_is_wrong(concepts: list, edges: list, words: str) -> None:
    assert words in graph_problem(concepts, edges)


def test_graph_problem_allows_self_loops_and_repeated_pairs() -> None:
    assert graph_problem(["a", "b"], [edge("a", "a", 100), edge("a", "b", 50), edge("a", "b", 90), edge("b", "a", 10)]) is None
