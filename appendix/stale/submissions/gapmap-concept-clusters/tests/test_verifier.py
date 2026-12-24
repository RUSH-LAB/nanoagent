"""The cluster-concepts verdict: the exact output holds every constraint on every dataset at every tested
threshold; each kind of wrong, missing or malformed output fails with its own constraint, score and message;
the boundary cases come out as the rules say; plus the per-call checks."""

from __future__ import annotations

import copy
import json

import pytest
from helpers import (
    DATASETS,
    THRESHOLDS,
    WORKSPACE,
    failed,
    gold,
    groups_of,
    pin_for,
    regrouped,
    task_for,
    unchecked,
    verdict,
    with_groups,
)
from oracle import oracle
from slimconfig import build_output, plain_output

import verifier
from contract import ClusterInput, ClusterOutput, Dataset, DatasetInput, GraphOutput, PinOutput
from plugin import pin_clusters
from verifier.task import ORDER

# The edge-cases graph's answer at each tested threshold, worked out by hand from the rules.
EDGE_CASES = {
    0: [
        ["attention", "bert", "roberta", "seq2seq", "transformer"],
        ["elmo", "fasttext", "glove", "word2vec"],
        ["gpt 35", "gpt 4", "gpt 4o", "llama 13b", "llama 7b"],
        ["ontology"],
        ["tokenization"],
    ],
    70: [
        ["attention", "bert", "roberta", "seq2seq", "transformer"],
        ["elmo"],
        ["fasttext", "glove", "word2vec"],
        ["gpt 35", "gpt 4", "gpt 4o"],
        ["llama 13b", "llama 7b"],
        ["ontology"],
        ["tokenization"],
    ],
    85: [
        ["attention", "seq2seq", "transformer"],
        ["bert", "roberta"],
        ["elmo"],
        ["fasttext"],
        ["glove"],
        ["gpt 35", "gpt 4", "gpt 4o"],
        ["llama 13b", "llama 7b"],
        ["ontology"],
        ["tokenization"],
        ["word2vec"],
    ],
    100: [
        ["attention"],
        ["bert"],
        ["elmo"],
        ["fasttext"],
        ["glove"],
        ["gpt 35"],
        ["gpt 4"],
        ["gpt 4o"],
        ["llama 13b", "llama 7b"],
        ["ontology"],
        ["roberta"],
        ["seq2seq"],
        ["tokenization"],
        ["transformer"],
        ["word2vec"],
    ],
}
EVERY_TASK = [(dataset, threshold) for dataset in DATASETS for threshold in THRESHOLDS]
EDGE = task_for("edge-cases", 85)


def wrong(task: dict, groups: list[list[str]]) -> dict:
    """The verdict on the gold output with ``groups`` regrouped: well formed, so only clusters-exact fails."""
    found = verdict(task, regrouped(gold(task), groups))
    assert failed(found) == ["clusters-exact"] and unchecked(found) == [], found["message"]
    assert 0 <= found["score"] < 1 and not found["valid"]
    return found


def malformed(task: dict, output: dict, constraint: str) -> dict:
    found = verdict(task, output)
    assert constraint in failed(found) and found["score"] == 0.0 and not found["valid"], found["message"]
    return found


# Correct.


@pytest.mark.parametrize(("dataset", "threshold"), EVERY_TASK)
def test_the_exact_output_holds_every_constraint(dataset: str, threshold: int) -> None:
    task = task_for(dataset, threshold)
    found = verdict(task, gold(task))
    assert found["valid"] and found["score"] == 1.0, found["message"]
    assert found["message"].startswith(f"All {len(ORDER)} checks hold")
    assert [entry["ok"] for entry in found["details"]["constraints"]] == [True] * len(ORDER)
    assert found["details"]["matched"] == found["details"]["concepts"] and found["details"]["mismatches"] == []
    assert len(json.dumps(found)) < 8000, "the verdict lands in the chat's context: keep it small"


@pytest.mark.parametrize(("dataset", "threshold"), EVERY_TASK)
def test_the_answer_key_agrees_with_an_independent_oracle(dataset: str, threshold: int) -> None:
    pin = plain_output(pin_for(task_for(dataset, threshold)))
    assert pin["expected"]["clusters"] == oracle(pin["concepts"], pin["edges"], threshold)


@pytest.mark.parametrize("dataset", DATASETS)
def test_the_rules_and_the_oracle_agree_at_every_threshold(dataset: str) -> None:
    from plugin.datasets import load
    from plugin.rules import clusters

    concepts, edges = load(Dataset(dataset))
    for threshold in range(101):
        assert clusters(concepts, edges, threshold) == oracle(concepts, edges, threshold), threshold


@pytest.mark.parametrize("threshold", THRESHOLDS)
def test_the_edge_cases_answer_is_the_hand_worked_one(threshold: int) -> None:
    output = gold(task_for("edge-cases", threshold))
    assert groups_of(output) == EDGE_CASES[threshold]
    assert [cluster["name"] for cluster in output["clusters"]] == [members[0] for members in EDGE_CASES[threshold]]


@pytest.mark.parametrize("dataset", DATASETS)
def test_each_tested_threshold_gives_a_different_answer(dataset: str) -> None:
    answers = [groups_of(gold(task_for(dataset, threshold))) for threshold in THRESHOLDS]
    assert all(answers[index] != answers[index + 1] for index in range(len(answers) - 1))


# Incorrect: valid structure, wrong clusters; the score is the share of concepts in the right cluster.


def test_an_edge_exactly_at_the_threshold_treated_as_excluded() -> None:
    found = wrong(EDGE, [["attention", "seq2seq"], ["transformer"]])  # transformer - seq2seq scores 85
    assert found["score"] == pytest.approx(13 / 16)
    assert found["message"] == (
        "clusters-exact: 3 of 16 concepts are in the wrong cluster: "
        "attention: expected [attention, seq2seq, transformer], submitted [attention, seq2seq] + [transformer]"
    )
    found = wrong(task_for("edge-cases", 70), [["fasttext"], ["glove", "word2vec"]])  # fasttext - glove scores 70
    assert found["score"] == pytest.approx(13 / 16)


def test_an_edge_just_below_the_threshold_treated_as_included() -> None:
    found = wrong(EDGE, [["attention", "bert", "roberta", "seq2seq", "transformer"]])  # bert - transformer scores 84
    assert found["score"] == pytest.approx(11 / 16)
    assert found["details"]["mismatches"] == [
        {"name": "attention", "expected": ["attention", "seq2seq", "transformer"], "submitted": [["attention", "bert", "roberta", "seq2seq", "transformer"]]},
        {"name": "bert", "expected": ["bert", "roberta"], "submitted": [["attention", "bert", "roberta", "seq2seq", "transformer"]]},
    ]
    found = wrong(task_for("edge-cases", 70), [["elmo", "fasttext", "glove", "word2vec"]])  # elmo - fasttext scores 69
    assert found["score"] == pytest.approx(12 / 16)


def test_a_missed_transitive_merge() -> None:
    # gpt 35 - gpt 4 and gpt 4 - gpt 4o are kept; gpt 35 - gpt 4o (40) is not, yet all three are one cluster.
    found = wrong(EDGE, [["gpt 35", "gpt 4"], ["gpt 4o"]])
    assert found["score"] == pytest.approx(13 / 16)
    assert "gpt 35: expected [gpt 35, gpt 4, gpt 4o], submitted [gpt 35, gpt 4] + [gpt 4o]" in found["message"]


def test_a_self_loop_treated_as_merging_something() -> None:
    found = wrong(EDGE, [["attention", "seq2seq", "tokenization", "transformer"]])
    assert found["score"] == pytest.approx(12 / 16)
    assert [item["name"] for item in found["details"]["mismatches"]] == ["attention", "tokenization"]


def test_a_reversed_duplicate_pair_mishandled() -> None:
    # bert - roberta 60 is dropped at 85, but roberta - bert 90 is kept: the pair is linked.
    found = wrong(EDGE, [["bert"], ["roberta"]])
    assert found["score"] == pytest.approx(14 / 16)
    assert "bert: expected [bert, roberta], submitted [bert] + [roberta]" in found["message"]


def test_the_wrong_cluster_name() -> None:
    output = gold(EDGE)
    llama = next(cluster for cluster in output["clusters"] if cluster["name"] == "llama 13b")
    llama["name"] = "llama 7b"  # the edge lists llama 7b first, and 7 < 13 numerically
    found = malformed(EDGE, output, "form")
    assert failed(found) == ["form"]
    assert found["message"] == "form: cluster 'llama 7b' is not named by its first member, 'llama 13b'"


# Missing.


def test_a_dropped_singleton() -> None:
    output = with_groups(gold(EDGE), [members for members in EDGE_CASES[85] if members != ["ontology"]])
    found = malformed(EDGE, output, "partition")
    assert failed(found) == ["partition"] and unchecked(found) == ["clusters-exact"]
    assert found["message"] == "partition: concept 'ontology' is in no cluster"


def test_a_dropped_member() -> None:
    output = with_groups(gold(EDGE), [["bert"] if members == ["bert", "roberta"] else members for members in EDGE_CASES[85]])
    found = malformed(EDGE, output, "partition")
    assert found["message"] == "partition: concept 'roberta' is in no cluster"


def test_an_empty_clusters_list() -> None:
    found = malformed(EDGE, with_groups(gold(EDGE), []), "partition")
    assert failed(found) == ["partition"]
    assert found["message"].startswith("partition: concept 'attention' is in no cluster; concept 'bert' is in no cluster")
    assert found["message"].endswith("; and 11 more")
    assert "matched" not in found["details"], "clusters-exact is not checked"


# Malformed.


def test_unsorted_members() -> None:
    groups = [["attention", "transformer", "seq2seq"] if members[0] == "attention" else members for members in EDGE_CASES[85]]
    found = malformed(EDGE, with_groups(gold(EDGE), groups), "form")
    assert failed(found) == ["form"], "the member set is right, so clusters-exact holds"
    assert found["message"] == "form: cluster 'attention': the members are not sorted ascending"


def test_unsorted_clusters() -> None:
    groups = copy.deepcopy(EDGE_CASES[85])
    groups[0], groups[1] = groups[1], groups[0]
    found = malformed(EDGE, with_groups(gold(EDGE), groups), "form")
    assert found["message"] == "form: the clusters are not sorted by name: 'bert' comes before 'attention'"


def test_a_concept_in_two_clusters() -> None:
    groups = [["attention", "bert", "seq2seq", "transformer"] if members[0] == "attention" else members for members in EDGE_CASES[85]]
    found = malformed(EDGE, with_groups(gold(EDGE), groups), "partition")
    assert failed(found) == ["partition"]
    assert found["message"] == "partition: concept 'bert' is in 2 clusters: 'attention', 'bert'"


def test_an_unknown_concept() -> None:
    groups = [["gpt 35", "gpt 4", "gpt 4o", "gpt 5"] if members[0] == "gpt 35" else members for members in EDGE_CASES[85]]
    found = malformed(EDGE, with_groups(gold(EDGE), groups), "form")
    assert found["message"].startswith("form: cluster 'gpt 35' has 'gpt 5', which is not a concept")


def test_an_empty_members_list() -> None:
    output = gold(EDGE)
    output["clusters"].append({"name": "zzz", "members": []})
    found = malformed(EDGE, output, "form")
    assert failed(found) == ["form"]
    assert found["message"] == "form: cluster 'zzz' has no members"


def test_a_name_that_is_not_the_first_member() -> None:
    output = gold(EDGE)
    output["clusters"][0]["name"] = "seq2seq"  # the first concept its edges list, not its smallest
    found = malformed(EDGE, output, "form")
    assert found["message"].startswith("form: cluster 'seq2seq' is not named by its first member, 'attention'")
    assert "the clusters are not sorted by name: 'seq2seq' comes before 'bert'" in found["details"]["constraints"][3]["actual"]


@pytest.mark.parametrize(("field", "value", "said"), [("dataset", "small", "dataset 'small'"), ("threshold", 70, "threshold 70")])
def test_a_wrong_echo(field: str, value, said: str) -> None:
    output = gold(EDGE)
    output[field] = value
    found = malformed(EDGE, output, "echo")
    assert failed(found) == ["echo"]
    assert found["message"] == f"echo: The output says {said}: copy dataset and threshold from the task"


def test_a_threshold_given_as_a_bool() -> None:
    with pytest.raises(ValueError, match="is not a int"):
        build_output(task_for("edge-cases", True), ClusterInput)
    with pytest.raises(ValueError, match="is not a int"):
        build_output({**gold(task_for("edge-cases", 100)), "threshold": True}, ClusterOutput)
    # A bool that reaches the verifier anyway, though Python counts it an int: True == 1.
    task = ClusterInput(dataset=Dataset.EDGE_CASES, threshold=True)
    reference = build_output(plain_output(pin_for(task_for("edge-cases", 1))), PinOutput)
    found = verifier.verify_task("cluster-concepts", task, build_output(gold(task_for("edge-cases", 1)), ClusterOutput), reference, ".")
    assert "task-input" in failed(found) and found["score"] == 0.0
    assert "threshold must be an integer from 0 to 100, not True" in found["message"]
    assert not verifier.verify_input("pin_clusters", task)["valid"]
    with pytest.raises(ValueError, match="not True"):
        pin_clusters(task, WORKSPACE)


@pytest.mark.parametrize("threshold", [101, -1])
def test_a_threshold_out_of_range(threshold: int) -> None:
    task = task_for("edge-cases", threshold)
    with pytest.raises(ValueError, match=f"threshold must be an integer from 0 to 100, not {threshold}"):
        pin_for(task)
    output = {**gold(task_for("edge-cases", 100)), "threshold": threshold}
    found = verdict(task, output, reference=None)
    assert failed(found) == ["answer-key", "task-input"] and found["score"] == 0.0
    assert found["details"]["constraints"][1]["message"] == f"threshold must be an integer from 0 to 100, not {threshold}"
    assert not verifier.verify_input("pin_clusters", build_output(task, ClusterInput))["valid"]


# Partial credit: exact fractions of concepts in the right cluster.


def test_two_clusters_wrongly_merged() -> None:
    found = wrong(EDGE, [["gpt 35", "gpt 4", "gpt 4o", "llama 13b", "llama 7b"]])
    assert found["score"] == pytest.approx(11 / 16)
    assert found["details"]["matched"] == 11 and found["details"]["concepts"] == 16


def test_one_cluster_wrongly_split() -> None:
    found = wrong(task_for("edge-cases", 0), [["attention", "seq2seq", "transformer"], ["bert", "roberta"]])
    assert found["score"] == pytest.approx(11 / 16)
    found = wrong(EDGE, [["attention"], ["seq2seq", "transformer"]])
    assert found["score"] == pytest.approx(13 / 16)
    assert found["details"]["mismatches"] == [
        {"name": "attention", "expected": ["attention", "seq2seq", "transformer"], "submitted": [["attention"], ["seq2seq", "transformer"]]}
    ]


def test_the_message_names_at_most_5_wrong_clusters() -> None:
    found = wrong(EDGE, [sorted(member for members in EDGE_CASES[85] for member in members)])
    assert found["score"] == 0.0 and found["details"]["matched"] == 0
    assert found["message"].count("expected [") == 5 and found["message"].endswith("; and 5 more")
    assert len(found["details"]["mismatches"]) == 10


def test_a_correct_answer_for_another_threshold_scores_partially() -> None:
    task = task_for("edge-cases", 70)
    found = verdict(task, {**gold(EDGE), "threshold": 70})
    assert failed(found) == ["clusters-exact"]
    # At 70, attention takes in bert and roberta (5 concepts) and fasttext takes in glove and word2vec (3).
    assert found["score"] == pytest.approx(8 / 16)


# The answer key.


def test_no_answer_key_fails_and_leaves_the_rest_unchecked() -> None:
    found = verdict(EDGE, gold(EDGE), reference=None)
    assert failed(found) == ["answer-key"] and unchecked(found) == ["form", "partition", "clusters-exact"]
    assert found["score"] == 0.0
    assert found["message"] == "answer-key: No answer key: pin_clusters never pinned the graph"


def test_an_answer_key_for_another_threshold_fails() -> None:
    reference = build_output(plain_output(pin_for(task_for("edge-cases", 70))), PinOutput)
    found = verdict(EDGE, gold(EDGE), reference=reference)
    assert failed(found) == ["answer-key"]
    assert "answer key is for dataset edge-cases at threshold 70, not edge-cases at 85" in found["message"]


def test_a_tampered_expected_output_fails_the_answer_key() -> None:
    pin = plain_output(pin_for(EDGE))
    pin["expected"]["clusters"] = gold(task_for("edge-cases", 70))["clusters"]
    found = verdict(EDGE, gold(EDGE), reference=build_output(pin, PinOutput))
    assert failed(found) == ["answer-key"]
    assert "disagrees with the rules applied to its own graph" in found["message"]


def test_a_malformed_pinned_graph_fails_the_answer_key() -> None:
    pin = plain_output(pin_for(EDGE))
    pin["edges"][0]["score"] = 101
    found = verdict(EDGE, gold(EDGE), reference=build_output(pin, PinOutput))
    assert failed(found) == ["answer-key"]
    assert found["message"] == "answer-key: The pinned graph is malformed: edge 'bert' - 'roberta': score must be an integer from 0 to 100, not 101"


def test_the_score_is_recomputed_from_the_pinned_graph_not_its_expected_output() -> None:
    # A pin whose graph and expected output both changed, consistently: the verdict follows that graph.
    pin = plain_output(pin_for(EDGE))
    pin["edges"] = [edge for edge in pin["edges"] if edge["b"] != "gpt 4o"]
    pin["expected"]["clusters"] = oracle(pin["concepts"], pin["edges"], 85)
    found = verdict(EDGE, gold(EDGE), reference=build_output(pin, PinOutput))
    assert failed(found) == ["clusters-exact"] and found["score"] == pytest.approx(13 / 16)


# Per call: verify_input and verify_output.


def test_verify_input_checks_the_task_input_and_the_get_graph_input() -> None:
    assert verifier.verify_input("pin_clusters", build_output(EDGE, ClusterInput))["valid"]
    assert verifier.verify_input("pin_clusters", build_output(task_for("small", 0), ClusterInput))["valid"]
    assert verifier.verify_input("pin_clusters", build_output(task_for("small", 100), ClusterInput))["valid"]
    assert verifier.verify_input("get_graph", build_output({"dataset": "standard"}, DatasetInput))["valid"]


@pytest.mark.parametrize("dataset", DATASETS)
def test_verify_output_accepts_each_tool_output(dataset: str) -> None:
    pin = pin_for(task_for(dataset, 85))
    graph = build_output({"concepts": plain_output(pin)["concepts"], "edges": plain_output(pin)["edges"]}, GraphOutput)
    assert verifier.verify_output("get_graph", DatasetInput(dataset=Dataset(dataset)), graph, ".")["valid"]
    built = build_output(plain_output(pin), PinOutput)
    assert verifier.verify_output("pin_clusters", build_output(task_for(dataset, 85), ClusterInput), built, ".")["valid"]


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda graph: graph["concepts"].reverse(), "not sorted ascending"),
        (lambda graph: graph["concepts"].append("Zebra"), "outside [a-z0-9 ]"),
        (lambda graph: graph["concepts"].insert(0, "attention"), "listed more than once"),
        (lambda graph: graph["edges"].append({"a": "zzz", "b": "attention", "score": 50}), "'zzz', which is not a concept"),
        (lambda graph: graph["edges"].reverse(), "not sorted by (a, b, score)"),
        (lambda graph: graph["edges"][0].update(score=-5), "not -5"),
        (lambda graph: graph.update(concepts=[], edges=[]), "at least one concept"),
    ],
)
def test_verify_output_refuses_a_malformed_graph(change, words: str) -> None:
    graph = {key: value for key, value in plain_output(pin_for(EDGE)).items() if key in ("concepts", "edges")}
    change(graph)
    found = verifier.verify_output("get_graph", DatasetInput(dataset=Dataset.EDGE_CASES), build_output(graph, GraphOutput), ".")
    assert not found["valid"] and words in found["message"]
