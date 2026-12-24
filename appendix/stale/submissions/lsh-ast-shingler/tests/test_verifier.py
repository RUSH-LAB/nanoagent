from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, ShingleInput, Task, Tool
from plugin import extract_shingles, reference_shingles

SOURCE = "def add(a, b):\n    return a + b\n"


def make(k, source=SOURCE):
    given = ShingleInput(source=source, k=k)
    return plain_output(extract_shingles(given, Path("."))), plain_output(reference_shingles(given, Path(".")))


def verify_input(tool, value):
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool, arguments, output):
    given, made = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(arguments, given), build_output(output, made), ".")


def verify_task(arguments, output, reference):
    given, made = TASKS[Task.COUNT_AST_SHINGLES]
    return verifier.verify_task(
        "count-ast-shingles",
        build_output(arguments, given),
        build_output(output, made),
        None if reference is None else build_output(reference, made),
        ".",
    )


def test_accepts_the_correct_answer():
    answer, reference = make(3)
    arguments = {"source": SOURCE, "k": 3}
    assert verify_task(arguments, answer, reference)["valid"] is True
    assert verify_output("extract_shingles", arguments, answer)["valid"] is True
    assert verify_output("reference_shingles", arguments, reference)["valid"] is True


def test_accepts_the_boundaries_of_k():
    for k in (1, 50):
        answer, reference = make(k)
        assert verify_task({"source": SOURCE, "k": k}, answer, reference)["valid"] is True


def test_refuses_a_wrong_count():
    answer, reference = make(2)
    answer["shingles"][0]["count"] += 1
    verdict = verify_task({"source": SOURCE, "k": 2}, answer, reference)
    assert verdict["valid"] is False and "do not match" in verdict["message"]


def test_refuses_a_missing_shingle():
    answer, reference = make(2)
    answer["shingles"].pop()
    assert verify_task({"source": SOURCE, "k": 2}, answer, reference)["valid"] is False


def test_refuses_a_shingle_of_the_wrong_length():
    answer, reference = make(2)
    answer["shingles"][0]["nodes"].append("Name")
    assert verify_task({"source": SOURCE, "k": 2}, answer, reference)["valid"] is False


def test_refuses_shingles_for_a_different_k():
    answer, reference = make(3)
    assert verify_task({"source": SOURCE, "k": 2}, answer, reference)["valid"] is False


def test_refuses_shingles_out_of_order():
    answer, reference = make(2)
    answer["shingles"].reverse()
    verdict = verify_task({"source": SOURCE, "k": 2}, answer, reference)
    assert verdict["valid"] is False and "first occurrence" in verdict["message"]


def test_refuses_a_wrong_total_or_distinct():
    answer, reference = make(2)
    assert verify_task({"source": SOURCE, "k": 2}, answer | {"total": 1}, reference)["valid"] is False
    assert verify_task({"source": SOURCE, "k": 2}, answer | {"distinct": 1}, reference)["valid"] is False


def test_refuses_a_node_sequence_that_is_self_consistent_but_wrong():
    answer, reference = make(2, "x = 1")
    wrong, _ = make(2, "x = [1]")
    verdict = verify_task({"source": "x = 1", "k": 2}, wrong, reference)
    assert verdict["valid"] is False and "reference" in verdict["message"]
    assert 0 < verdict["score"] < 1
    assert verify_task({"source": "x = 1", "k": 2}, answer, reference)["valid"] is True


def test_refuses_contexts_unknown_names_and_a_bad_start():
    answer, _ = make(1)
    arguments = {"source": SOURCE, "k": 1}
    assert verify_output("extract_shingles", arguments, answer | {"node_types": ["Module", "Load"]})["valid"] is False
    assert verify_output("extract_shingles", arguments, answer | {"node_types": ["Module", "x y"]})["valid"] is False
    assert verify_output("extract_shingles", arguments, answer | {"node_types": ["Assign"]})["valid"] is False
    assert verify_output("extract_shingles", arguments, answer | {"node_types": []})["valid"] is False


def test_refuses_a_missing_reference():
    answer, _ = make(2)
    assert verify_task({"source": SOURCE, "k": 2}, answer, None)["valid"] is False


def test_checks_what_the_types_cannot_say():
    assert verify_input("extract_shingles", {"source": "x = 1", "k": 3})["valid"] is True
    assert verify_input("extract_shingles", {"source": "x = 1", "k": 0})["valid"] is False
    assert verify_input("extract_shingles", {"source": "x = 1", "k": 51})["valid"] is False
    assert verify_input("reference_shingles", {"source": " ", "k": 2})["valid"] is False


@pytest.mark.parametrize("tool", ["extract_shingles", "reference_shingles"])
def test_both_tools_are_judged_alike(tool):
    answer, _ = make(2)
    assert verify_output(tool, {"source": SOURCE, "k": 2}, answer)["valid"] is True
