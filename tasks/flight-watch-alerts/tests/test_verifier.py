from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, AlertsInput, RuleInput, ScheduleOutput, Task, Tool, WatchInput
from plugin import alert_schedule, check_rule, list_checks


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict, workspace: Path) -> dict:
    classes = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, classes[0]), build_output(made, classes[1]), str(workspace))


def reference(trip: dict, workspace: Path) -> ScheduleOutput:
    return build_output(plain_output(alert_schedule(AlertsInput(**trip), workspace)), ScheduleOutput)


def verify_task(task: str, arguments: dict, output: dict, workspace: Path, pinned=None) -> dict:
    given, made = TASKS[Task(task)]
    return verifier.verify_task(task, build_output(arguments, given), build_output(output, made), pinned, str(workspace))


# The rules on the bundled snapshot: each watch is built around one edge of them.
@pytest.mark.parametrize(
    ("watch_id", "target", "expected"),
    [
        ("IAH-JFK-DEC", 250, [1, 3, 5, 7, 9]),  # 12h exactly, a reset, price == target, a drop too soon
        ("HOU-LAX-NOV", 210, [0, 2, 4]),  # exactly 2% after 11h59m (no), then after 12h00m (yes)
        ("IAH-ORD-JAN", 150, []),  # never at or below the target
        ("IAH-ORD-JAN", 199, [0, 1, 2, 3]),  # the same history under another target
        ("AUS-SEA-FEB", 300, [0, 2, 4, 5]),  # above the target resets, so a dip alerts again at once
        ("SFO-JFK-NYE", 400, [0, 1, 3]),  # 12 hours across New Year
        ("DFW-BOS-LEAP", 220, [0, 1, 3]),  # 12 hours across a leap day
    ],
)
def test_reference_schedule_follows_the_rules(tmp_path: Path, watch_id: str, target: int, expected: list[int]) -> None:
    trip = {"watch_id": watch_id, "target_price": target}
    assert [check.index for check in reference(trip, tmp_path).alerts] == expected
    verdict = verify_task("find-alerts", trip, {"alert_indexes": expected}, tmp_path, reference(trip, tmp_path))
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_accepts_the_alerts_in_any_order(tmp_path: Path) -> None:
    trip = {"watch_id": "AUS-SEA-FEB", "target_price": 300}
    verdict = verify_task("find-alerts", trip, {"alert_indexes": [5, 0, 4, 2]}, tmp_path, reference(trip, tmp_path))
    assert verdict["valid"] is True


@pytest.mark.parametrize(
    ("given", "why"),
    [
        ([1, 3, 5, 7], "missed"),  # missed the alert 14h after a too-soon drop
        ([1, 2, 3, 5, 7, 9], "wrongly"),  # alerted on a drop under 2%
        ([1, 3, 5, 7, 8, 9], "wrongly"),  # alerted only 2h after the last alert
        ([1, 3, 5, 9], "missed"),  # forgot that a fare above the target resets
        ([], "missed"),  # gave up
        ([1, 1, 3, 5, 7, 9], "twice"),  # a duplicate
    ],
)
def test_rejects_wrong_schedules(tmp_path: Path, given: list[int], why: str) -> None:
    trip = {"watch_id": "IAH-JFK-DEC", "target_price": 250}
    verdict = verify_task("find-alerts", trip, {"alert_indexes": given}, tmp_path, reference(trip, tmp_path))
    assert verdict["valid"] is False and why in verdict["message"]
    assert verdict["score"] < 1.0


def test_no_alerts_is_right_only_when_none_are_due(tmp_path: Path) -> None:
    quiet = {"watch_id": "IAH-ORD-JAN", "target_price": 150}
    assert verify_task("find-alerts", quiet, {"alert_indexes": []}, tmp_path, reference(quiet, tmp_path))["valid"]
    assert not verify_task("find-alerts", quiet, {"alert_indexes": [3]}, tmp_path, reference(quiet, tmp_path))["valid"]


def test_rejects_a_verdict_without_a_reference(tmp_path: Path) -> None:
    trip = {"watch_id": "IAH-JFK-DEC", "target_price": 250}
    assert verify_task("find-alerts", trip, {"alert_indexes": [1]}, tmp_path)["valid"] is False


def test_partial_credit_is_the_overlap(tmp_path: Path) -> None:
    trip = {"watch_id": "HOU-LAX-NOV", "target_price": 210}
    verdict = verify_task("find-alerts", trip, {"alert_indexes": [0, 1, 2]}, tmp_path, reference(trip, tmp_path))
    assert verdict["valid"] is False and verdict["score"] == pytest.approx(2 / 4)


@pytest.mark.parametrize(
    ("tool", "value"),
    [
        ("list_checks", {"watch_id": "  "}),
        ("alert_schedule", {"watch_id": "IAH-JFK-DEC", "target_price": 0}),
        ("alert_schedule", {"watch_id": "IAH-JFK-DEC", "target_price": -20}),
        ("check_rule", {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": -1, "last_alert_index": -1}),
        ("check_rule", {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": 3, "last_alert_index": 3}),
        ("check_rule", {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": 3, "last_alert_index": -2}),
    ],
)
def test_rejects_malformed_inputs(tool: str, value: dict) -> None:
    assert verify_input(tool, value)["valid"] is False


def test_accepts_well_formed_inputs() -> None:
    assert verify_input("list_checks", {"watch_id": "IAH-JFK-DEC"})["valid"] is True
    rule = {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": 3, "last_alert_index": 1}
    assert verify_input("check_rule", rule)["valid"] is True


def test_list_checks_output(tmp_path: Path) -> None:
    given = {"watch_id": "SFO-JFK-NYE"}
    made = plain_output(list_checks(WatchInput(**given), tmp_path))
    assert verify_output("list_checks", given, made, tmp_path)["valid"] is True
    assert verify_task("list-checks", given, made, tmp_path)["valid"] is True
    assert verify_output("list_checks", {"watch_id": "HOU-LAX-NOV"}, made, tmp_path)["valid"] is False
    shuffled = made | {"checks": list(reversed(made["checks"]))}
    assert verify_output("list_checks", given, shuffled, tmp_path)["valid"] is False
    bad_time = made | {"checks": [made["checks"][0] | {"at": "12/31/2026 8pm"}, *made["checks"][1:]]}
    assert verify_output("list_checks", given, bad_time, tmp_path)["valid"] is False
    assert verify_output("list_checks", given, made | {"checks": []}, tmp_path)["valid"] is False


def test_check_rule_output(tmp_path: Path) -> None:
    given = {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": 3, "last_alert_index": 1}
    made = plain_output(check_rule(RuleInput(**given), tmp_path))
    assert made["alerts"] is True and "12h00m" in made["reason"]
    assert verify_output("check_rule", given, made, tmp_path)["valid"] is True
    assert verify_output("check_rule", given, made | {"index": 4}, tmp_path)["valid"] is False
    assert verify_output("check_rule", given, made | {"above_target": True}, tmp_path)["valid"] is False
    assert verify_output("check_rule", given, made | {"reason": " "}, tmp_path)["valid"] is False
    first = {"watch_id": "IAH-JFK-DEC", "target_price": 250, "index": 1, "last_alert_index": -1}
    missed = plain_output(check_rule(RuleInput(**first), tmp_path)) | {"alerts": False}
    assert verify_output("check_rule", first, missed, tmp_path)["valid"] is False


def test_tools_refuse_what_does_not_exist(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no fare watch"):
        list_checks(WatchInput(watch_id="NOPE"), tmp_path)
    with pytest.raises(ValueError, match="index"):
        check_rule(RuleInput(watch_id="IAH-JFK-DEC", target_price=250, index=10, last_alert_index=-1), tmp_path)
    with pytest.raises(ValueError, match="never alerted"):
        check_rule(RuleInput(watch_id="IAH-JFK-DEC", target_price=250, index=3, last_alert_index=0), tmp_path)


def test_schedule_output_checks(tmp_path: Path) -> None:
    trip = {"watch_id": "IAH-JFK-DEC", "target_price": 250}
    made = plain_output(alert_schedule(AlertsInput(**trip), tmp_path))
    assert verify_output("alert_schedule", trip, made, tmp_path)["valid"] is True
    assert verify_output("alert_schedule", trip | {"target_price": 240}, made, tmp_path)["valid"] is False
