from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output
from test_tools import CATALOG, CYCLE, GREEDY_10, course, plan

import verifier
from contract import TASKS, TOOLS, CatalogInput, PlanInput, ReadyInput, Task, Tool
from plugin import check_catalog, check_plan, ready_courses


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict, workspace: Path) -> dict:
    given_class, made_class = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, given_class), build_output(made, made_class), str(workspace))


def verify_task(task: str, arguments: dict, output: dict, workspace: Path) -> dict:
    given, made = TASKS[Task(task)]
    return verifier.verify_task(task, build_output(arguments, given), build_output(output, made), None, str(workspace))


TEN = {"courses": CATALOG, "max_credits": 10}


def test_approves_the_tools_own_outputs(tmp_path: Path) -> None:
    for request in (TEN, {"courses": CATALOG, "max_credits": 3}, {"courses": CYCLE, "max_credits": 10}):
        made = plain_output(check_catalog(build_output(request, CatalogInput), tmp_path))
        assert verify_task("check-catalog", request, made, tmp_path)["valid"] is True
    for semesters in (GREEDY_10, [["COMP 182", "COMP 140"], [], ["X"]]):
        request = {**TEN, "semesters": plan(semesters)}
        made = plain_output(check_plan(build_output(request, PlanInput), tmp_path))
        assert verify_task("check-plan", request, made, tmp_path)["valid"] is True
    request = {"courses": CATALOG, "done": ["COMP 140", "MATH 101", "MATH 102"]}
    made = plain_output(ready_courses(build_output(request, ReadyInput), tmp_path))
    assert verify_output("ready_courses", request, made, tmp_path)["valid"] is True


def test_refuses_a_wrong_tool_report(tmp_path: Path) -> None:
    request = {"courses": CYCLE, "max_credits": 10}
    # Blaming only the courses on the cycle misses C, which waits on it.
    assert verify_task("check-catalog", request, {"blocker": "cycle", "courses": ["A", "B"]}, tmp_path)["valid"] is False
    request = {**TEN, "semesters": plan([["COMP 140", "COMP 182"]])}
    made = plain_output(check_plan(build_output(request, PlanInput), tmp_path))
    assert verify_task("check-plan", request, {**made, "early": []}, tmp_path)["valid"] is False
    assert verify_task("check-plan", request, {**made, "valid": True}, tmp_path)["valid"] is False


def test_approves_any_valid_plan_no_longer_than_greedy(tmp_path: Path) -> None:
    assert verify_task("plan-semesters", TEN, {"blocker": None, "semesters": plan(GREEDY_10)}, tmp_path)["valid"]
    shuffled = [["MATH 101", "COMP 140"], ["MATH 102", "COMP 182"], ["COMP 382", "STAT 310"], ["COMP 215", "MATH 354"],
                ["COMP 321"]]
    # Five semesters is valid, but four are enough at 10 credits; at 8 credits the greedy plan needs five too.
    assert not verify_task("plan-semesters", TEN, {"blocker": None, "semesters": plan(shuffled)}, tmp_path)["valid"]
    eight = {"courses": CATALOG, "max_credits": 8}
    assert verify_task("plan-semesters", eight, {"blocker": None, "semesters": plan(shuffled)}, tmp_path)["valid"]


@pytest.mark.parametrize(
    ("semesters", "message"),
    [
        ([["COMP 140", "COMP 182"], *GREEDY_10[1:]], "repeated"),
        ([["COMP 140", "MATH 101", "COMP 182"], ["MATH 102"], *GREEDY_10[2:]], "early"),
        ([GREEDY_10[0], ["COMP 182", "MATH 102", "COMP 215"], *GREEDY_10[2:]], "repeated"),
        (GREEDY_10[:3], "missing"),
        ([*GREEDY_10[:2], ["COMP 215", "MATH 354", "STAT 310", "COMP 382"], ["COMP 321"]], "over_cap"),
        ([*GREEDY_10, ["COMP 999"]], "unknown"),
        ([*GREEDY_10[:2], [], *GREEDY_10[2:]], "empty"),
    ],
)
def test_refuses_an_invalid_plan(tmp_path: Path, semesters: list, message: str) -> None:
    verdict = verify_task("plan-semesters", TEN, {"blocker": None, "semesters": plan(semesters)}, tmp_path)
    assert verdict["valid"] is False and message in verdict["message"]


def test_a_blocked_catalog_must_name_its_blocker(tmp_path: Path) -> None:
    cyclic = {"courses": CYCLE, "max_credits": 10}
    assert verify_task("plan-semesters", cyclic, {"blocker": "cycle", "semesters": []}, tmp_path)["valid"] is True
    assert not verify_task("plan-semesters", cyclic, {"blocker": "course_over_cap", "semesters": []}, tmp_path)["valid"]
    assert not verify_task("plan-semesters", cyclic, {"blocker": None, "semesters": plan([["D"]])}, tmp_path)["valid"]
    assert not verify_task("plan-semesters", cyclic, {"blocker": "cycle", "semesters": plan([["D"]])}, tmp_path)["valid"]
    # An unknown prerequisite comes first, even with a cycle too.
    both = {"courses": [*CYCLE, course("E", 3, "Z")], "max_credits": 10}
    assert verify_task("plan-semesters", both, {"blocker": "unknown_prerequisite", "semesters": []}, tmp_path)["valid"]
    assert not verify_task("plan-semesters", both, {"blocker": "cycle", "semesters": []}, tmp_path)["valid"]
    assert not verify_task("plan-semesters", TEN, {"blocker": "cycle", "semesters": []}, tmp_path)["valid"]


def test_checks_what_the_types_cannot_say() -> None:
    assert verify_input("check_catalog", TEN)["valid"] is True
    assert verify_input("check_catalog", {"courses": [], "max_credits": 10})["valid"] is False
    assert verify_input("check_catalog", {"courses": CATALOG, "max_credits": 0})["valid"] is False
    assert verify_input("check_catalog", {"courses": [course(" ", 3)], "max_credits": 10})["valid"] is False
    assert verify_input("check_catalog", {"courses": [course("A", 13)], "max_credits": 30})["valid"] is False
    assert verify_input("ready_courses", {"courses": [course("A", 3, "")], "done": []})["valid"] is False
