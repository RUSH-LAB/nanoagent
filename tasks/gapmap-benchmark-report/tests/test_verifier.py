"""The task verdict: gold outputs at every min_runs against an independent oracle and hand-worked answers, each
typical mistake with its exact score, missing rows, every malformed shape, partial credit, the answer key's
own checks, and each tool's call checks."""

from __future__ import annotations

import copy

import pytest
from helpers import DATASETS, TASK, failed, gold, pin_for, reference_for, task_for, unchecked, verdict, with_fields
from oracle import oracle
from slimconfig import build_output, plain_output

import verifier
from contract import BenchmarkInput, BenchmarkOutput, Dataset, DatasetInput, PinOutput, RunsOutput
from plugin import pin_benchmark
from plugin.datasets import load

ORDER = ["answer-key", "task-input", "echo", "form", "sizes", "summary-exact"]


def summary(runs: int, wall=None, peak=None, tokens=None) -> dict:
    return {"runs": runs, "wall_ms": wall, "peak_mb": peak, "tokens": tokens}


NULL = summary(0)
# The edge-cases log worked out by hand (README, "Edge-case coverage"):
# 1000: naive R05, R10, R16: wall [880, 900, 950] -> 900 (R10), peak [330, 340, 350] -> 340 (R16), tokens
#       [5100, 5200, 5300] -> 5200 (R05); lsh R02, R14: wall [1000, 1300] -> 1000, peak [300, 320] -> 300,
#       tokens [4700, 4800] -> 4700; speedup (180000 + 1000) // 2000 = 90.
# 2000: naive R01, R13, R19 (R08 failed): wall [1990, 2010, 2100] -> 2010, peak [690, 700, 720] -> 700, tokens
#       [11900, 12000, 12100] -> 12000; lsh R06, R11, R17: wall [390, 400, 420] -> 400, peak [440, 450, 470]
#       -> 450, tokens [11950, 12000, 12050] -> 12000, a tie; speedup (402000 + 400) // 800 = 503 (502.5).
# 4000: naive R07, R18 both failed; lsh R04, R12, R20: wall [760, 800, 820] -> 800, peak [590, 600, 610] ->
#       600, tokens [22900, 23000, 23100] -> 23000.
# 8000: R03, R09, R15 all failed.
EDGE_ROWS = {
    1: [
        {"corpus_size": 1000, "naive": summary(3, 900, 340, 5200), "lsh": summary(2, 1000, 300, 4700), "speedup_pct": 90, "lsh_wins": False},
        {"corpus_size": 2000, "naive": summary(3, 2010, 700, 12000), "lsh": summary(3, 400, 450, 12000), "speedup_pct": 503, "lsh_wins": False},
        {"corpus_size": 4000, "naive": NULL, "lsh": summary(3, 800, 600, 23000), "speedup_pct": None, "lsh_wins": False},
        {"corpus_size": 8000, "naive": NULL, "lsh": NULL, "speedup_pct": None, "lsh_wins": False},
    ],
    3: [
        {"corpus_size": 1000, "naive": summary(3, 900, 340, 5200), "lsh": summary(2), "speedup_pct": None, "lsh_wins": False},
        {"corpus_size": 2000, "naive": summary(3, 2010, 700, 12000), "lsh": summary(3, 400, 450, 12000), "speedup_pct": 503, "lsh_wins": False},
        {"corpus_size": 4000, "naive": NULL, "lsh": summary(3, 800, 600, 23000), "speedup_pct": None, "lsh_wins": False},
        {"corpus_size": 8000, "naive": NULL, "lsh": NULL, "speedup_pct": None, "lsh_wins": False},
    ],
}
EVERY_TASK = [(dataset, min_runs) for dataset in DATASETS for min_runs in range(1, 11)]
EDGE = task_for("edge-cases", 1)
EDGE_3 = task_for("edge-cases", 3)


@pytest.mark.parametrize(("dataset", "min_runs"), EVERY_TASK)
def test_the_answer_key_agrees_with_the_oracle(dataset: str, min_runs: int) -> None:
    runs = load(Dataset(dataset))
    assert gold(task_for(dataset, min_runs)) == {"dataset": dataset, "min_runs": min_runs, "rows": oracle(runs, min_runs)}


@pytest.mark.parametrize("min_runs", [1, 3])
def test_the_edge_cases_answers_match_the_hand_worked_ones(min_runs: int) -> None:
    assert gold(task_for("edge-cases", min_runs))["rows"] == EDGE_ROWS[min_runs]
    assert oracle(load(Dataset.EDGE_CASES), min_runs) == EDGE_ROWS[min_runs]


@pytest.mark.parametrize(("dataset", "min_runs"), EVERY_TASK)
def test_the_gold_output_is_valid(dataset: str, min_runs: int) -> None:
    task = task_for(dataset, min_runs)
    found = verdict(task, gold(task))
    assert found["valid"] is True and found["score"] == 1.0
    assert [entry["id"] for entry in found["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in found["details"]["constraints"])
    rows = len(found["details"]["constraints"][4]["expected"])
    assert found["details"]["matched_fields"] == found["details"]["total_fields"] == 10 * rows
    assert found["details"]["mismatches"] == []
    assert found["message"].startswith("All 6 checks hold:")


def scored(task: dict, changes: dict) -> dict:
    found = verdict(task, with_fields(gold(task), changes))
    assert failed(found) == ["summary-exact"] and found["valid"] is False
    return found


# Typical mistakes on the edge-cases log, each a complete well-formed output.
FAILED_COUNTED = {  # R07, R18, R03, R09, R15 and R08 counted as ok
    (2000, "naive.runs"): 4, (2000, "naive.wall_ms"): 1990, (2000, "naive.tokens"): 11900, (2000, "speedup_pct"): 498,
    (4000, "naive.runs"): 2, (4000, "naive.wall_ms"): 30000, (4000, "naive.peak_mb"): 2048, (4000, "naive.tokens"): 23500,
    (4000, "speedup_pct"): 3750, (4000, "lsh_wins"): True,
    (8000, "naive.runs"): 2, (8000, "naive.wall_ms"): 64000, (8000, "naive.peak_mb"): 4096, (8000, "naive.tokens"): 50000,
    (8000, "lsh.runs"): 1, (8000, "lsh.wall_ms"): 9000, (8000, "lsh.peak_mb"): 1500, (8000, "lsh.tokens"): 47000,
    (8000, "speedup_pct"): 711, (8000, "lsh_wins"): True,
}
AVERAGED = {  # lsh at 1000 has 2 runs: the average of the middle two is (1000 + 1300) / 2, and so on
    (1000, "lsh.wall_ms"): 1150, (1000, "lsh.peak_mb"): 310, (1000, "lsh.tokens"): 4750, (1000, "speedup_pct"): 78,
}
WHOLE_ROW = {  # each group's medians all read from the run with the median wall_ms (R10, R02, R01, R06, R04)
    (1000, "naive.peak_mb"): 330, (1000, "naive.tokens"): 5300, (1000, "lsh.peak_mb"): 320, (1000, "lsh.tokens"): 4800,
    (2000, "naive.tokens"): 12100, (2000, "lsh.peak_mb"): 470, (2000, "lsh.tokens"): 11950, (2000, "lsh_wins"): True,
    (4000, "lsh.peak_mb"): 610, (4000, "lsh.tokens"): 22900,
}


@pytest.mark.parametrize(
    ("task", "changes", "matched"),
    [
        (EDGE, FAILED_COUNTED, 20),
        (EDGE, AVERAGED, 36),
        (EDGE, WHOLE_ROW, 30),
        (EDGE, {(2000, "speedup_pct"): 502}, 39),  # rounded down
        (EDGE, {(2000, "lsh_wins"): True}, 39),  # true on the token tie
        (EDGE_3, {(1000, "lsh.wall_ms"): 1000, (1000, "lsh.peak_mb"): 300, (1000, "lsh.tokens"): 4700, (1000, "speedup_pct"): 90}, 36),
        (EDGE_3, {(1000, "lsh.wall_ms"): 1000, (1000, "lsh.peak_mb"): 300, (1000, "lsh.tokens"): 4700}, 37),
    ],
    ids=["failed-run-counted", "average-median", "whole-row-median", "rounded-down", "wins-on-tie", "insufficient-reported", "insufficient-medians-only"],
)
def test_each_typical_mistake_scores_its_share_of_fields(task: dict, changes: dict, matched: int) -> None:
    found = scored(task, changes)
    assert len(changes) == 40 - matched
    assert found["score"] == matched / 40
    assert (found["details"]["matched_fields"], found["details"]["total_fields"]) == (matched, 40)
    assert {(item["corpus_size"], item["field"]): item["submitted"] for item in found["details"]["mismatches"]} == changes


def test_the_failed_run_mistake_is_detectable_at_min_runs_3_too() -> None:
    runs = [{**run, "status": "ok"} for run in load(Dataset.EDGE_CASES)]
    output = {"dataset": "edge-cases", "min_runs": 3, "rows": oracle(runs, 3)}
    found = verdict(EDGE_3, output)
    assert failed(found) == ["summary-exact"] and found["score"] < 1


def test_the_message_names_wrong_fields_with_expected_and_submitted_values() -> None:
    found = scored(EDGE, {(2000, "speedup_pct"): 502})
    assert found["message"] == "summary-exact: 1 of 40 fields are wrong: size 2000: speedup_pct expected 503, submitted 502"
    found = scored(EDGE, {(4000, "lsh.peak_mb"): None, (4000, "lsh.wall_ms"): None, (4000, "lsh.tokens"): None, (4000, "lsh_wins"): False, (2000, "lsh_wins"): True})
    assert "size 4000: lsh.wall_ms expected 800, submitted null" in found["message"]
    assert "size 2000: lsh_wins expected false, submitted true" in found["message"]


def test_the_message_names_at_most_5_wrong_fields() -> None:
    found = scored(EDGE, FAILED_COUNTED)
    assert found["message"].count("expected") == 5 and found["message"].endswith("; and 15 more")
    assert len(found["details"]["mismatches"]) == 20


def test_partial_credit_on_3_rows_is_counted_in_thirtieths() -> None:
    task = task_for("standard", 1)
    rows = gold(task)["rows"]
    assert len(rows) == 3
    size = rows[1]["corpus_size"]
    found = scored(task, {(size, "lsh.peak_mb"): rows[1]["lsh"]["peak_mb"] + 14})
    assert found["score"] == 29 / 30
    expected = rows[1]["lsh"]["peak_mb"]
    assert found["message"].endswith(f"size {size}: lsh.peak_mb expected {expected}, submitted {expected + 14}")


def test_a_null_never_matches_a_value_and_a_value_never_matches_a_null() -> None:
    # An insufficient group's runs alone are graded: reporting its nulls as 0 is 3 wrong fields.
    found = scored(EDGE_3, {(1000, "lsh.wall_ms"): 0, (1000, "lsh.peak_mb"): 0, (1000, "lsh.tokens"): 0})
    assert found["score"] == 37 / 40


@pytest.mark.parametrize(("size", "words"), [(8000, "missing 8000"), (1000, "missing 1000")])
def test_a_missing_row_fails_sizes_and_scores_0(size: int, words: str) -> None:
    output = gold(EDGE)
    output["rows"] = [row for row in output["rows"] if row["corpus_size"] != size]
    found = verdict(EDGE, output)
    assert failed(found) == ["sizes"] and unchecked(found) == ["summary-exact"]
    assert found["score"] == 0.0 and found["message"] == f"sizes: {words}"


def test_an_empty_table_misses_every_size() -> None:
    output = gold(EDGE)
    output["rows"] = []
    assert verdict(EDGE, output)["message"] == "sizes: missing 1000, 2000, 4000, 8000"


def malformed(output: dict, *expected_failed: str) -> dict:
    found = verdict(EDGE, output)
    assert failed(found) == list(expected_failed) and unchecked(found) == ["summary-exact"]
    assert found["valid"] is False and found["score"] == 0.0
    return found


def test_unsorted_rows_fail_form() -> None:
    output = gold(EDGE)
    output["rows"][0], output["rows"][1] = output["rows"][1], output["rows"][0]
    assert malformed(output, "form")["message"] == "form: rows are not sorted by corpus_size: 2000 comes before 1000"


def test_a_duplicate_size_fails_form() -> None:
    output = gold(EDGE)
    output["rows"].insert(1, copy.deepcopy(output["rows"][0]))
    assert malformed(output, "form")["message"] == "form: size 1000 has 2 rows"


def test_an_unknown_size_fails_form_and_sizes() -> None:
    output = gold(EDGE)
    output["rows"].insert(2, {**copy.deepcopy(output["rows"][1]), "corpus_size": 3000})
    found = malformed(output, "form", "sizes")
    assert found["message"] == "form: size 3000 is not a corpus size in the log (+1 more)"
    assert found["details"]["constraints"][4]["message"] == "extra 3000"


@pytest.mark.parametrize(
    ("changes", "words"),
    [
        ({(1000, "lsh.wall_ms"): -5}, "size 1000: lsh.wall_ms is -5, not a non-negative int or null"),
        ({(1000, "naive.runs"): -1}, "size 1000: naive.runs is -1, not a non-negative int"),
        ({(2000, "speedup_pct"): -503}, "size 2000: speedup_pct is -503, not a non-negative int or null"),
        ({(2000, "naive.peak_mb"): None}, "size 2000: naive's metrics are partly null: peak_mb null, the rest not"),
        ({(4000, "speedup_pct"): 100}, "size 4000: speedup_pct is 100, but naive's metrics are null"),
        ({(8000, "lsh_wins"): True}, "size 8000: lsh_wins is true, but naive's metrics are null"),
        ({(1000, "corpus_size"): -1000}, "size -1000: corpus_size is -1000, not a non-negative int"),
    ],
)
def test_a_malformed_row_fails_form(changes: dict, words: str) -> None:
    found = verdict(EDGE, with_fields(gold(EDGE), changes))
    assert "form" in failed(found) and found["score"] == 0.0
    assert words in found["details"]["constraints"][3]["actual"]


def test_a_bool_where_an_int_belongs_is_refused_when_built_and_by_form() -> None:
    for field in ("naive.runs", "lsh.wall_ms", "speedup_pct"):
        with pytest.raises(ValueError, match="is not a int: True"):
            build_output(with_fields(gold(EDGE), {(2000, field): True}), BenchmarkOutput)
    # The sandbox never builds one, but the verifier refuses one constructed by hand all the same.
    output = build_output(gold(EDGE), BenchmarkOutput)
    output.rows[1].naive.runs = True
    output.rows[1].speedup_pct = False
    found = verifier.verify_task(TASK, build_output(EDGE, BenchmarkInput), output, reference_for(EDGE), ".")
    assert failed(found) == ["form"] and found["score"] == 0.0
    assert found["message"] == (
        "form: size 2000: naive.runs is True, not a non-negative int; size 2000: speedup_pct is False, not a non-negative int or null"
    )


@pytest.mark.parametrize(("echo", "words"), [({"dataset": "small"}, "dataset 'small'"), ({"min_runs": 3}, "min_runs 3")])
def test_a_wrong_echo_fails(echo: dict, words: str) -> None:
    found = verdict(EDGE, {**gold(EDGE), **echo})
    assert failed(found) == ["echo"] and found["score"] == 0.0
    assert found["message"] == f"echo: The output says {words}: copy dataset and min_runs from the task"


@pytest.mark.parametrize("min_runs", [0, 11, -1])
def test_min_runs_out_of_range_fails_the_task_and_the_answer_key(min_runs: int) -> None:
    task = task_for("edge-cases", min_runs)
    with pytest.raises(ValueError, match="min_runs must be an int from 1 to 10"):
        pin_for(task)
    found = verdict(task, {**gold(EDGE), "min_runs": min_runs}, reference=reference_for(EDGE))
    assert failed(found) == ["answer-key", "task-input"] and found["score"] == 0.0
    assert found["details"]["constraints"][1]["message"] == f"min_runs must be an int from 1 to 10, not {min_runs}"


def test_a_bool_min_runs_is_refused_when_built_and_by_the_verifier() -> None:
    with pytest.raises(ValueError, match="is not a int: True"):
        build_output({"dataset": "edge-cases", "min_runs": True}, BenchmarkInput)
    given = BenchmarkInput(dataset=Dataset.EDGE_CASES, min_runs=True)
    assert verifier.verify_input("pin_benchmark", given)["valid"] is False
    output = build_output(gold(EDGE), BenchmarkOutput)
    found = verifier.verify_task(TASK, given, output, reference_for(EDGE), ".")
    assert "task-input" in failed(found) and found["score"] == 0.0
    assert found["details"]["constraints"][1]["message"] == "min_runs must be an int from 1 to 10, not True"


def test_no_answer_key_fails_and_leaves_the_data_checks_unchecked() -> None:
    found = verdict(EDGE, gold(EDGE), reference=None)
    assert failed(found) == ["answer-key"] and unchecked(found) == ["form", "sizes", "summary-exact"]
    assert found["message"] == "answer-key: No answer key: pin_benchmark never pinned the log"


def tampered(change) -> dict:
    pin = plain_output(pin_for(EDGE))
    change(pin)
    return build_output(pin, PinOutput)


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda pin: pin["expected"]["rows"][1].update(speedup_pct=502), "disagrees with the rules applied to its own runs"),
        (lambda pin: pin["runs"][0].update(status="ok", wall_ms=-1), "malformed: run R01's wall_ms is not positive: -1"),
        (lambda pin: pin["runs"].reverse(), "malformed: run ids are not sorted ascending"),
        (lambda pin: pin["runs"][0].update(method="exhaustive"), "malformed: run R01's method 'exhaustive'"),
        (lambda pin: pin["expected"].update(min_runs=3), "echoes another dataset or min_runs"),
        (lambda pin: pin.update(min_runs=3), "is for dataset edge-cases with min_runs 3, not dataset edge-cases with min_runs 1"),
        (lambda pin: pin.update(runs=[]), "malformed: the log has no runs"),
    ],
)
def test_a_tampered_answer_key_fails(change, words: str) -> None:
    found = verdict(EDGE, gold(EDGE), reference=tampered(change))
    assert failed(found)[0] == "answer-key" and found["score"] == 0.0
    assert words in found["details"]["constraints"][0]["message"]


def test_the_answer_key_recomputes_from_raw_runs_not_its_expected_output() -> None:
    # A pin whose expected output was changed to match a wrong submission does not make it right.
    wrong = with_fields(gold(EDGE), {(2000, "speedup_pct"): 502})
    found = verdict(EDGE, wrong, reference=tampered(lambda pin: pin["expected"]["rows"][1].update(speedup_pct=502)))
    assert failed(found) == ["answer-key"] and found["score"] == 0.0


def test_pin_benchmark_calls_are_checked() -> None:
    given = build_output(EDGE, BenchmarkInput)
    assert verifier.verify_input("pin_benchmark", given)["valid"] is True
    assert verifier.verify_input("pin_benchmark", BenchmarkInput(dataset=Dataset.SMALL, min_runs=0))["valid"] is False
    pin = reference_for(EDGE)
    found = verifier.verify_output("pin_benchmark", given, pin, ".")
    assert found["valid"] is True and found["details"] == {"runs": 20, "rows": 4}
    other = build_output(EDGE_3, BenchmarkInput)
    assert verifier.verify_output("pin_benchmark", other, pin, ".")["valid"] is False


def test_get_runs_calls_are_checked(tmp_path) -> None:
    from plugin import get_runs

    given = build_output({"dataset": "edge-cases"}, DatasetInput)
    assert verifier.verify_input("get_runs", given)["valid"] is True
    output = build_output(plain_output(get_runs(given, tmp_path)), RunsOutput)
    found = verifier.verify_output("get_runs", given, output, ".")
    assert found["valid"] is True and found["details"] == {"runs": 20, "sizes": 4, "failed": 6}
    assert verifier.verify_output("get_runs", given, RunsOutput(runs=[]), ".")["valid"] is False
    output.runs[3].status = "skipped"
    assert "status 'skipped'" in verifier.verify_output("get_runs", given, output, ".")["message"]


def test_the_pin_tool_refuses_an_out_of_range_min_runs_directly(tmp_path) -> None:
    with pytest.raises(ValueError, match="not 11"):
        pin_benchmark(BenchmarkInput(dataset=Dataset.SMALL, min_runs=11), tmp_path)
