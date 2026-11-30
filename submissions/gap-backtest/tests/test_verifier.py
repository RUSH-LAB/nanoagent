from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, CountInput, Dataset, ExactOutput, FindGapsInput, Task, Tool
from plugin import count_cooccurrence, exact_emerged_gaps, find_gaps

EDGE = {"dataset": "edge-cases", "cutoff_year": 2019, "min_papers": 4, "threshold": "0.80", "max_jaccard": "0.25",
        "min_growth": 2}
EDGE_LAST = EDGE | {"cutoff_year": 2021}
FULL_2020 = {"dataset": "acl-full", "cutoff_year": 2020, "min_papers": 15, "threshold": "0.70", "max_jaccard": "0.01",
             "min_growth": 3}
FULL_2021 = FULL_2020 | {"cutoff_year": 2021, "min_papers": 20}
FULL_2024 = FULL_2021 | {"cutoff_year": 2024}
INSTANCES = {"edge": EDGE, "edge-last": EDGE_LAST, "full-2020": FULL_2020, "full-2021": FULL_2021, "full-2024": FULL_2024}
YEARS = {"edge-cases": (2018, 2021), "acl-full": (2016, 2024)}
EDGE_ID = "edge-cases-2018-2019-m4-t0.800-j0.250"
CEILING, GROW = {"a": "ceiling-a", "b": "ceiling-b"}, {"a": "grow-a", "b": "grow-b"}


def mistakes(arguments: dict) -> dict:
    """Every off-by-one choice of the two ranges, as (stage 1, stage 2), that the tools accept."""
    first, last = YEARS[arguments["dataset"]]
    c = arguments["cutoff_year"]
    every = {
        "stage 1 to c-1, stage 2 from c": ((first, c - 1), (c, last)),
        "stage 1 to c-1, stage 2 from c+1": ((first, c - 1), (c + 1, last)),
        "stage 1 to c+1, stage 2 from c+2": ((first, c + 1), (c + 2, last)),
        "stage 1 to c+1, stage 2 from c+1": ((first, c + 1), (c + 1, last)),
        "stage 2 from c (overlap)": ((first, c), (c, last)),
        "stage 2 from c+2": ((first, c), (c + 2, last)),
    }
    return {
        name: (s1, s2) for name, (s1, s2) in every.items()
        if s1[1] <= last and (s2[0] <= s2[1] or s2 == (last + 1, last))
    }


def correct(arguments: dict) -> tuple:
    first, last = YEARS[arguments["dataset"]]
    return (first, arguments["cutoff_year"]), (arguments["cutoff_year"] + 1, last)


def run(workspace: Path, arguments: dict, stage1: tuple, stage2: tuple | None, **changes) -> dict:
    """A scripted agent: find_gaps over stage1, count_cooccurrence over stage2 (skipped when None), and the answer
    those calls give. ``changes`` alter the task values passed to find_gaps."""
    values = {key: arguments[key] for key in ("min_papers", "threshold", "max_jaccard")} | changes
    dataset = Dataset(arguments["dataset"])
    made = find_gaps(FindGapsInput(dataset, *stage1, **values), workspace)
    emerged = []
    if stage2 is not None:
        counted = count_cooccurrence(CountInput(dataset, made.gap_set_id, *stage2), workspace)
        emerged = [{"a": c.a, "b": c.b} for c in counted.counts if c.count >= arguments["min_growth"]]
    return {"gaps_at_cutoff": made.gap_count, "emerged": emerged}


def solved(workspace: Path, arguments: dict) -> dict:
    stage1, stage2 = correct(arguments)
    return run(workspace, arguments, stage1, stage2)


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(arguments: dict, output: dict, workspace: Path, task: dict | None = None) -> dict:
    """The verdict on ``output`` for the task ``arguments``, whose reference exact_emerged_gaps computes from ``task``
    (the same arguments unless given)."""
    given, made = TASKS[Task.FIND_EMERGED_GAPS]
    reference = plain_output(exact_emerged_gaps(build_output(task or arguments, given), workspace / "scratch"))
    return verifier.verify_task(
        Task.FIND_EMERGED_GAPS.value,
        build_output(arguments, given),
        build_output(output, made),
        build_output(reference, ExactOutput),
        str(workspace),
    )


def verify_input(tool: Tool, value: dict) -> dict:
    return verifier.verify_input(tool.value, build_output(value, TOOLS[tool][0]))


def reference(arguments: dict) -> dict:
    found = exact_emerged_gaps(build_output(arguments, TASKS[Task.FIND_EMERGED_GAPS][0]), Path("."))
    return {"gaps_at_cutoff": len(found.gaps), "emerged": [{"a": p.a, "b": p.b} for p in found.emerged]}


def edit(path: Path, change) -> None:
    value = json.loads(path.read_text())
    change(value)
    path.write_text(json.dumps(value))


@pytest.mark.parametrize("name", INSTANCES)
def test_the_right_ranges_pass(tmp_path: Path, name: str) -> None:
    arguments = INSTANCES[name]
    output = solved(tmp_path, arguments)
    assert output == reference(arguments)
    verdict = verify_task(arguments, output, tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0
    assert verdict == verify_task(arguments, output, tmp_path)  # the same verdict twice


def test_the_instances_have_these_answers() -> None:
    sizes = {name: (reference(a)["gaps_at_cutoff"], len(reference(a)["emerged"])) for name, a in INSTANCES.items()}
    assert sizes == {"edge": (4, 2), "edge-last": (4, 0), "full-2020": (29, 10), "full-2021": (33, 7),
                     "full-2024": (83, 0)}
    assert reference(EDGE)["emerged"] == [CEILING, GROW]


@pytest.mark.parametrize(
    ("name", "mistake"),
    [(name, mistake) for name, arguments in INSTANCES.items() for mistake in mistakes(arguments)],
)
def test_every_off_by_one_range_fails(tmp_path: Path, name: str, mistake: str) -> None:
    """On the four instances every mistake also changes the answer. On edge-cases at its last year, stage 1 to 2020
    with an empty stage 2 happens to give the right answer, and only the range check catches it."""
    arguments = INSTANCES[name]
    stage1, stage2 = mistakes(arguments)[mistake]
    output = run(tmp_path, arguments, stage1, stage2)
    lucky = (name, mistake) == ("edge-last", "stage 1 to c-1, stage 2 from c+1")
    assert (output == reference(arguments)) is lucky
    verdict = verify_task(arguments, output, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0


def test_the_off_by_one_mistakes_tried_per_instance() -> None:
    assert {name: len(mistakes(arguments)) for name, arguments in INSTANCES.items()} == {
        "edge": 6, "edge-last": 3, "full-2020": 6, "full-2021": 6, "full-2024": 3
    }


def test_the_right_answer_from_an_overlapping_stage_2_fails_provenance(tmp_path: Path) -> None:
    (first, cutoff), _ = correct(EDGE)
    run(tmp_path, EDGE, (first, cutoff), (cutoff, 2021))
    verdict = verify_task(EDGE, reference(EDGE), tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert "no count_cooccurrence result covers 2020 to 2021" in verdict["message"]


def test_the_right_answer_from_a_late_stage_1_fails_provenance(tmp_path: Path) -> None:
    run(tmp_path, EDGE, (2018, 2020), (2020, 2021))
    verdict = verify_task(EDGE, reference(EDGE), tmp_path)
    assert verdict["valid"] is False and "no find_gaps result covers 2018 to 2019" in verdict["message"]


def test_an_exploratory_gap_set_holding_the_pairs_is_not_the_stage_1_set(tmp_path: Path) -> None:
    """Other parameters, the right years: the gap set holds the submitted pairs, but the task's own is missing."""
    stage1, stage2 = correct(EDGE)
    run(tmp_path, EDGE, stage1, stage2, max_jaccard="0.3")
    saved = json.loads((tmp_path / "gaps" / "edge-cases-2018-2019-m4-t0.800-j0.300.json").read_text())
    held = {(g["a"], g["b"]) for g in saved["gaps"]}
    assert {(p["a"], p["b"]) for p in reference(EDGE)["emerged"]} <= held
    verdict = verify_task(EDGE, reference(EDGE), tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert "no find_gaps result covers 2018 to 2019 with the task's dataset" in verdict["message"]


def test_exploratory_calls_beside_the_right_ones_are_ignored(tmp_path: Path) -> None:
    for stage1, stage2 in mistakes(EDGE).values():
        run(tmp_path, EDGE, stage1, stage2)
    run(tmp_path, EDGE, (2018, 2019), (2020, 2021), min_papers=3)
    output = solved(tmp_path, EDGE)
    assert verify_task(EDGE, output, tmp_path)["valid"] is True


def test_a_pair_at_min_growth_minus_one_is_not_emerged(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    output["emerged"].append({"a": "stall-a", "b": "stall-b"})
    verdict = verify_task(EDGE, output, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0 and "not emerged gaps" in verdict["message"]


def test_a_concept_frequent_only_after_the_cutoff_makes_no_gap(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    output["emerged"].append({"a": "late-a", "b": "late-b"})
    assert verify_task(EDGE, output, tmp_path)["score"] == 0.0


def test_missing_emerged_gaps_score_their_f1(tmp_path: Path) -> None:
    solved(tmp_path, EDGE)
    verdict = verify_task(EDGE, {"gaps_at_cutoff": 4, "emerged": [GROW]}, tmp_path)  # the gap at max_jaccard missing
    assert verdict["valid"] is False and verdict["score"] == pytest.approx(2 / 3)
    assert verdict["details"] == {"submitted": 1, "reference": 2, "gaps_at_cutoff": 4}
    assert verify_task(EDGE, {"gaps_at_cutoff": 4, "emerged": []}, tmp_path)["score"] == 0.0


def test_one_missing_pair_on_acl_full(tmp_path: Path) -> None:
    output = solved(tmp_path, FULL_2020)
    output["emerged"].pop(3)
    verdict = verify_task(FULL_2020, output, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == pytest.approx(18 / 19)


@pytest.mark.parametrize("arguments", [EDGE_LAST, FULL_2024])
def test_at_the_last_year_nothing_emerges_and_no_count_is_needed(tmp_path: Path, arguments: dict) -> None:
    stage1, _ = correct(arguments)
    output = run(tmp_path, arguments, stage1, None)
    assert output["emerged"] == [] and not (tmp_path / "counts").exists()
    assert verify_task(arguments, output, tmp_path)["valid"] is True
    output["emerged"] = [{"a": "grow-a", "b": "grow-b"}] if arguments is EDGE_LAST else [
        {"a": "few-shot learning", "b": "zero-shot learning"}
    ]
    assert verify_task(arguments, output, tmp_path)["score"] == 0.0


def test_a_wrong_gap_count_scores_zero(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    for wrong in (3, 5):
        verdict = verify_task(EDGE, output | {"gaps_at_cutoff": wrong}, tmp_path)
        assert verdict["valid"] is False and verdict["score"] == 0.0
        assert "4 gaps existed from 2018 to 2019" in verdict["message"]


@pytest.mark.parametrize(
    ("emerged", "gaps_at_cutoff", "message"),
    [
        ([{"a": "grow-a", "b": "nowhere"}], 4, "'nowhere' is not a concept of edge-cases"),
        ([{"a": "grow-a", "b": "grow-a"}], 4, "with itself"),
        ([GROW, {"a": "grow-b", "b": "grow-a"}], 4, "submitted twice"),
        ([GROW, CEILING], -1, "gaps_at_cutoff must be at least 0"),
    ],
)
def test_malformed_answers_fail(tmp_path: Path, emerged: list, gaps_at_cutoff: int, message: str) -> None:
    solved(tmp_path, EDGE)
    verdict = verify_task(EDGE, {"gaps_at_cutoff": gaps_at_cutoff, "emerged": emerged}, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0 and message in verdict["message"]


def test_pairs_in_either_order_pass(tmp_path: Path) -> None:
    solved(tmp_path, EDGE)
    output = {"gaps_at_cutoff": 4, "emerged": [{"a": "grow-b", "b": "grow-a"}, {"a": "ceiling-b", "b": "ceiling-a"}]}
    assert verify_task(EDGE, output, tmp_path)["valid"] is True


def test_decimals_compare_by_value(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)  # files made with "0.80" and "0.25"
    arguments = EDGE | {"threshold": "0.8", "max_jaccard": "0.250"}
    assert verify_task(arguments, output, tmp_path)["valid"] is True


def test_missing_files_fail_provenance(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    (tmp_path / "counts" / f"{EDGE_ID}.2020-2021.json").unlink()
    assert "no count_cooccurrence result" in verify_task(EDGE, output, tmp_path)["message"]
    (tmp_path / "gaps" / f"{EDGE_ID}.json").unlink()
    assert "no find_gaps result" in verify_task(EDGE, output, tmp_path)["message"]


def test_tampered_files_fail(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    gaps = tmp_path / "gaps" / f"{EDGE_ID}.json"
    counts = tmp_path / "counts" / f"{EDGE_ID}.2020-2021.json"
    original_gaps, original_counts = gaps.read_text(), counts.read_text()

    edit(counts, lambda saved: saved["counts"][3].update(count=2))
    assert verify_task(EDGE, output, tmp_path)["valid"] is False
    counts.write_text(original_counts)
    edit(counts, lambda saved: saved.update(gap_set_id="edge-cases-2018-2019-m4-t0.800-j0.300"))
    assert verify_task(EDGE, output, tmp_path)["valid"] is False
    counts.write_text(original_counts)

    edit(gaps, lambda saved: saved.update(gap_count=5))
    assert verify_task(EDGE, output, tmp_path)["valid"] is False
    gaps.write_text(original_gaps)
    edit(gaps, lambda saved: saved.update(min_papers=3))
    assert "no find_gaps result" in verify_task(EDGE, output, tmp_path)["message"]
    gaps.write_text(original_gaps)

    def drop_stall(saved: dict) -> None:  # a consistent file with one gap fewer
        saved["gaps"].pop(3)
        saved["gap_count"] = 3
    edit(gaps, drop_stall)
    verdict = verify_task(EDGE, output | {"gaps_at_cutoff": 3}, tmp_path)
    assert verdict["valid"] is False and "4 gaps existed" in verdict["message"]
    verdict = verify_task(EDGE, output, tmp_path)
    assert verdict["valid"] is False and "does not hold exactly the gaps" in verdict["message"]
    gaps.write_text(original_gaps)
    assert verify_task(EDGE, output, tmp_path)["valid"] is True


def test_a_reference_for_another_task_fails(tmp_path: Path) -> None:
    output = solved(tmp_path, EDGE)
    assert verify_task(EDGE, output, tmp_path, task=EDGE | {"cutoff_year": 2020})["valid"] is False


@pytest.mark.parametrize(
    ("tool", "value", "valid"),
    [
        (Tool.FIND_GAPS, {"dataset": "edge-cases", "first_year": 2018, "last_year": 2019, "min_papers": 4,
                          "threshold": "0.80", "max_jaccard": "0.25"}, True),
        (Tool.FIND_GAPS, {"dataset": "edge-cases", "first_year": 2020, "last_year": 2019, "min_papers": 4,
                          "threshold": "0.80", "max_jaccard": "0.25"}, False),
        (Tool.FIND_GAPS, {"dataset": "edge-cases", "first_year": 2018, "last_year": 2019, "min_papers": 0,
                          "threshold": "0.80", "max_jaccard": "0.25"}, False),
        (Tool.FIND_GAPS, {"dataset": "edge-cases", "first_year": 2018, "last_year": 2019, "min_papers": 4,
                          "threshold": "0.8000", "max_jaccard": "0.25"}, False),
        (Tool.COUNT_COOCCURRENCE, {"dataset": "edge-cases", "gap_set_id": EDGE_ID, "first_year": 2022,
                                   "last_year": 2021}, True),
        (Tool.COUNT_COOCCURRENCE, {"dataset": "edge-cases", "gap_set_id": EDGE_ID, "first_year": 2023,
                                   "last_year": 2021}, False),
        (Tool.EXACT_EMERGED_GAPS, EDGE, True),
        (Tool.EXACT_EMERGED_GAPS, EDGE | {"min_growth": 0}, False),
        (Tool.EXACT_EMERGED_GAPS, EDGE | {"max_jaccard": "1.5"}, False),
        (Tool.DESCRIBE_CORPUS, {"dataset": "acl-full"}, True),
    ],
)
def test_verify_input(tool: Tool, value: dict, valid: bool) -> None:
    assert verify_input(tool, value)["valid"] is valid


def test_count_output_with_an_empty_range_before_the_last_year_fails(tmp_path: Path) -> None:
    """verify_input lets first_year = last_year + 1 through; verify_output allows it only after the corpus's last year."""
    solved(tmp_path, EDGE)
    given = build_output({"dataset": "edge-cases", "gap_set_id": EDGE_ID, "first_year": 2021, "last_year": 2020},
                         CountInput)
    made = build_output({"gap_set_id": EDGE_ID, "first_year": 2021, "last_year": 2020,
                         "counts": [{"a": a, "b": b, "count": 0} for a, b in
                                    [("ceiling-a", "ceiling-b"), ("grow-a", "grow-b"), ("overlap-a", "overlap-b"),
                                     ("stall-a", "stall-b")]]}, TOOLS[Tool.COUNT_COOCCURRENCE][1])
    verdict = verifier.verify_output(Tool.COUNT_COOCCURRENCE.value, given, made, str(tmp_path))
    assert verdict["valid"] is False and "neither within 2018 to 2021 nor 2022 to 2021" in verdict["message"]
