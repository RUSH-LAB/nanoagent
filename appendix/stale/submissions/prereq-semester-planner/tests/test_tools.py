from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output

from contract import Blocker, CatalogInput, PlanInput, ReadyInput
from plugin import check_catalog, check_plan, ready_courses


def course(code: str, credits: int, *prereqs: str) -> dict:
    return {"code": code, "credits": credits, "prereqs": list(prereqs)}


CATALOG = [
    course("COMP 140", 4),
    course("COMP 182", 4, "COMP 140"),
    course("COMP 215", 4, "COMP 182"),
    course("MATH 101", 3),
    course("MATH 102", 3, "MATH 101"),
    course("MATH 354", 3, "MATH 102"),
    course("COMP 321", 4, "COMP 215"),
    course("COMP 382", 4, "COMP 182", "MATH 102"),
    course("STAT 310", 3, "MATH 102"),
]
# The greedy plan at 10 credits, which is also the fewest semesters: COMP 140 -> 182 -> 215 -> 321 is four long.
GREEDY_10 = [
    ["COMP 140", "MATH 101"],
    ["COMP 182", "MATH 102"],
    ["COMP 215", "MATH 354", "STAT 310"],
    ["COMP 321", "COMP 382"],
]
CYCLE = [course("A", 3, "B"), course("B", 3, "A"), course("C", 3, "A"), course("D", 3)]


def plan(semesters: list[list[str]]) -> list[dict]:
    return [{"courses": codes} for codes in semesters]


@pytest.mark.parametrize(
    ("courses", "cap", "blocker", "blamed"),
    [
        (CATALOG, 10, None, []),
        ([*CATALOG, course("COMP 412", 4, "COMP 999")], 10, Blocker.UNKNOWN_PREREQUISITE, ["COMP 412"]),
        (CATALOG, 3, Blocker.COURSE_OVER_CAP, ["COMP 140", "COMP 182", "COMP 215", "COMP 321", "COMP 382"]),
        # C is not on the cycle, but waits on it forever; D is free.
        (CYCLE, 10, Blocker.CYCLE, ["A", "B", "C"]),
        ([course("X", 3, "X")], 10, Blocker.CYCLE, ["X"]),
    ],
)
def test_catalog_blockers(tmp_path: Path, courses: list, cap: int, blocker, blamed: list) -> None:
    output = check_catalog(build_output({"courses": courses, "max_credits": cap}, CatalogInput), tmp_path)
    assert (output.blocker, output.courses) == (blocker, blamed)


def test_ready_courses_wait_for_every_prerequisite(tmp_path: Path) -> None:
    ready = ready_courses(build_output({"courses": CATALOG, "done": ["COMP 140", "COMP 182"]}, ReadyInput), tmp_path)
    assert ready.ready == ["COMP 215", "MATH 101"]  # COMP 382 also needs MATH 102


def test_check_plan_accepts_the_greedy_plan_and_reports_problems(tmp_path: Path) -> None:
    good = check_plan(build_output({"courses": CATALOG, "max_credits": 10, "semesters": plan(GREEDY_10)}, PlanInput), tmp_path)
    assert good.valid is True and good.credits == [7, 7, 10, 8]
    messy = [["COMP 140", "COMP 182", "MATH 101"], [], ["MATH 102", "MATH 102", "COMP 999"]]
    bad = check_plan(build_output({"courses": CATALOG, "max_credits": 10, "semesters": plan(messy)}, PlanInput), tmp_path)
    assert bad.valid is False
    assert bad.credits == [11, 0, 6]
    assert (bad.unknown, bad.repeated, bad.over_cap, bad.empty) == (["COMP 999"], ["MATH 102"], [1], [2])
    assert bad.early == ["COMP 182"]
    assert bad.missing == ["COMP 215", "MATH 354", "COMP 321", "COMP 382", "STAT 310"]


def test_refuses_malformed_catalogs(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unique"):
        check_catalog(build_output({"courses": [CATALOG[0], CATALOG[0]], "max_credits": 10}, CatalogInput), tmp_path)
    with pytest.raises(ValueError, match="credits"):
        check_catalog(build_output({"courses": [course("A", 0)], "max_credits": 10}, CatalogInput), tmp_path)
    with pytest.raises(ValueError, match="each once"):
        check_catalog(build_output({"courses": [course("A", 3, "B", "B"), course("B", 3)], "max_credits": 10}, CatalogInput), tmp_path)
    with pytest.raises(ValueError, match="max_credits"):
        check_catalog(build_output({"courses": CATALOG, "max_credits": 31}, CatalogInput), tmp_path)
