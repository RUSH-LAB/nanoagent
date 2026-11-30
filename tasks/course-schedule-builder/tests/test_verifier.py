from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, CheckScheduleInput, CourseInput, FactsOutput, ScheduleInput, Task, Tool
from plugin import check_schedule, list_sections, schedule_facts


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict, workspace: Path) -> dict:
    classes = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, classes[0]), build_output(made, classes[1]), str(workspace))


def facts(request: dict, workspace: Path) -> FactsOutput:
    return build_output(plain_output(schedule_facts(ScheduleInput(**request), workspace)), FactsOutput)


def verify_task(task: str, arguments: dict, output: dict, workspace: Path, pinned=None) -> dict:
    given, made = TASKS[Task(task)]
    return verifier.verify_task(task, build_output(arguments, given), build_output(output, made), pinned, str(workspace))


def build(request: dict, found: bool, section_ids: list[str], workspace: Path) -> dict:
    return verify_task("build-schedule", request, {"found": found, "section_ids": section_ids}, workspace,
                       facts(request, workspace))


FIRST_YEAR = {"courses": ["COMP 140", "MATH 212", "PHYS 101"], "completed": [], "max_credits": 10}
SECOND = {"courses": ["COMP 182", "MATH 212", "DSCI 101"], "completed": ["COMP 140"], "max_credits": 12}


@pytest.mark.parametrize(
    "section_ids",
    [
        ["COMP 140-001", "MATH 212-002", "PHYS 101-001"],
        ["COMP 140-002", "MATH 212-001", "PHYS 101-002"],
        ["PHYS 101-001", "COMP 140-002", "MATH 212-001"],  # any order
    ],
)
def test_accepts_every_valid_schedule(tmp_path: Path, section_ids: list[str]) -> None:
    assert build(FIRST_YEAR, True, section_ids, tmp_path)["valid"] is True


def test_back_to_back_sections_do_not_clash(tmp_path: Path) -> None:
    # COMP 182-001 ends at 10:50 and DSCI 101-001 starts at 10:50.
    assert build(SECOND, True, ["COMP 182-001", "MATH 212-001", "DSCI 101-001"], tmp_path)["valid"] is True


@pytest.mark.parametrize(
    ("section_ids", "why"),
    [
        (["COMP 140-001", "MATH 212-001", "PHYS 101-001"], "same time"),  # both MWF 09:00
        (["COMP 140-001", "MATH 212-002", "PHYS 101-002"], "same time"),  # both TR 13:00
        (["COMP 140-001", "MATH 212-002"], "no section of PHYS 101"),  # a course left out
        (["COMP 140-001", "COMP 140-002", "MATH 212-002", "PHYS 101-001"], "more than one section"),
        (["COMP 140-001", "MATH 212-002", "PHYS 101-001", "DSCI 101-001"], "not a section of a wanted course"),
        (["COMP 140-009", "MATH 212-002", "PHYS 101-001"], "not a section"),  # made up
    ],
)
def test_rejects_rule_breaking_schedules(tmp_path: Path, section_ids: list[str], why: str) -> None:
    verdict = build(FIRST_YEAR, True, section_ids, tmp_path)
    assert verdict["valid"] is False and why in verdict["message"]


def test_credit_limit_is_inclusive(tmp_path: Path) -> None:
    schedule = ["COMP 140-001", "MATH 212-002", "PHYS 101-001"]  # 10 credits
    assert build(FIRST_YEAR, True, schedule, tmp_path)["valid"] is True
    tight = FIRST_YEAR | {"max_credits": 9}
    assert facts(tight, tmp_path).feasible is False
    assert build(tight, True, schedule, tmp_path)["valid"] is False
    assert build(tight, False, [], tmp_path)["valid"] is True


@pytest.mark.parametrize(
    "request_",
    [
        {"courses": ["ELEC 220", "STAT 310"], "completed": ["COMP 140", "MATH 212"], "max_credits": 18},  # one-section clash
        {"courses": ["COMP 321"], "completed": ["COMP 140", "COMP 182", "COMP 215"], "max_credits": 18},  # needs ELEC 220
        {"courses": ["COMP 182"], "completed": [], "max_credits": 18},  # needs COMP 140
        {"courses": ["COMP 140"], "completed": ["COMP 140"], "max_credits": 18},  # already passed
    ],
)
def test_impossible_requests_want_found_false(tmp_path: Path, request_: dict) -> None:
    assert facts(request_, tmp_path).feasible is False
    assert build(request_, False, [], tmp_path)["valid"] is True
    some = [fact.section_id for fact in facts(request_, tmp_path).sections][:1]
    assert build(request_, True, some, tmp_path)["valid"] is False


def test_giving_up_on_a_possible_schedule_is_wrong(tmp_path: Path) -> None:
    verdict = build(FIRST_YEAR, False, [], tmp_path)
    assert verdict["valid"] is False and verdict["details"]["example"]


def test_reference_example_is_itself_valid(tmp_path: Path) -> None:
    for request in (FIRST_YEAR, SECOND):
        example = facts(request, tmp_path).example
        assert build(request, True, example, tmp_path)["valid"] is True
        given = {"section_ids": example, "completed": request["completed"], "max_credits": request["max_credits"]}
        assert check_schedule(CheckScheduleInput(**given), tmp_path).valid is True


def test_rejects_a_verdict_without_a_reference(tmp_path: Path) -> None:
    output = {"found": True, "section_ids": ["COMP 140-001"]}
    assert verify_task("build-schedule", FIRST_YEAR, output, tmp_path)["valid"] is False


@pytest.mark.parametrize(
    ("tool", "value"),
    [
        ("list_sections", {"course": "comp182"}),
        ("list_sections", {"course": "COMP 18"}),
        ("schedule_facts", {"courses": [], "completed": [], "max_credits": 12}),
        ("schedule_facts", {"courses": ["COMP 140", "COMP 140"], "completed": [], "max_credits": 12}),
        ("schedule_facts", {"courses": ["COMP 140"], "completed": [], "max_credits": 0}),
        ("schedule_facts", {"courses": ["COMP 140"], "completed": ["math 212"], "max_credits": 12}),
        ("check_schedule", {"section_ids": [], "completed": [], "max_credits": 12}),
        ("check_schedule", {"section_ids": ["COMP 140 001"], "completed": [], "max_credits": 12}),
    ],
)
def test_rejects_malformed_inputs(tool: str, value: dict) -> None:
    assert verify_input(tool, value)["valid"] is False


def test_accepts_well_formed_inputs() -> None:
    assert verify_input("list_sections", {"course": "COMP 182"})["valid"] is True
    assert verify_input("schedule_facts", FIRST_YEAR)["valid"] is True


def test_list_sections_output(tmp_path: Path) -> None:
    given = {"course": "COMP 182"}
    made = plain_output(list_sections(CourseInput(**given), tmp_path))
    assert made["prereqs"] == ["COMP 140"]
    assert verify_output("list_sections", given, made, tmp_path)["valid"] is True
    assert verify_task("list-sections", given, made, tmp_path)["valid"] is True
    assert verify_output("list_sections", {"course": "COMP 215"}, made, tmp_path)["valid"] is False
    backwards = made | {"sections": [made["sections"][0] | {"start": "11:00", "end": "10:00"}]}
    assert verify_output("list_sections", given, backwards, tmp_path)["valid"] is False
    twice = made | {"sections": [made["sections"][0], made["sections"][0]]}
    assert verify_output("list_sections", given, twice, tmp_path)["valid"] is False


def test_check_schedule_output(tmp_path: Path) -> None:
    given = {"section_ids": ["COMP 140-001", "MATH 212-001"], "completed": [], "max_credits": 12}
    made = plain_output(check_schedule(CheckScheduleInput(**given), tmp_path))
    assert made["valid"] is False and "same time" in made["problems"][0]
    assert verify_output("check_schedule", given, made, tmp_path)["valid"] is True
    assert verify_output("check_schedule", given, made | {"valid": True}, tmp_path)["valid"] is False


def test_tools_refuse_unknown_courses(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no course"):
        list_sections(CourseInput(course="COMP 999"), tmp_path)
